"""Seed a diagnostic stripe from the outer contour and dashed safe area in Printful's #141 PNGs."""
import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
PHASE = HERE.parents[1]
ARCHIVE = HERE.parent / "originals" / "320-sweatshirt.zip"
# These are anatomical choices from the product diagram. The top of the left sleeve
# is traversed from the crown toward the underarm as the front armhole goes downward.
SIDES = {
    ("body-side", "front"): "right",
    ("body-side", "back"): "left",
    ("left-armhole", "front"): "right",
    ("left-armhole", "left_sleeve"): "top",
}
HALF_WINDOW = 75


def prior_anchor(seam, part, size):
    s = seam["target_s"] + part.get("refinement_s", 0)
    return tuple((a + s * (b - a)) * (n - 1)
                 for a, b, n in zip(*part["points"], size))


def fit_at_center(samples):
    if len(samples) < 15:
        raise ValueError("Too few clean guide pixels for this local fit")
    t, locations = np.asarray(samples, dtype=float).T
    slope, center = np.polyfit(t, locations, 1)
    keep = np.abs(locations - (center + t * slope)) < 6
    if keep.sum() < 15 or np.ptp(t[keep]) < HALF_WINDOW:
        raise ValueError("The guide dashes do not span the requested neighborhood")
    slope, center = np.polyfit(t[keep], locations[keep], 1)
    rms = np.sqrt(np.mean((locations[keep] - center - slope * t[keep]) ** 2))
    return {"at_target_px": round(float(center), 3), "slope": round(float(slope), 6),
            "scanlines": int(keep.sum()), "fit_rms_px": round(float(rms), 3)}


def read_bands(image, side, along):
    """Threshold in a narrow margin only. The outer transition enters transparent artwork."""
    width, height = image.size
    mid = round(along)
    lo, hi = mid - HALF_WINDOW, mid + HALF_WINDOW + 1
    if side == "top":
        box = (lo, 0, hi, round(height * .33))
        rays = np.asarray(image.crop(box)).transpose(1, 0, 2)
        normal_start, step = 0, 1
    elif side == "left":
        box = (0, lo, round(width * .31), hi)
        rays = np.asarray(image.crop(box))
        normal_start, step = 0, 1
    else:
        box = (round(width * .69), lo, width, hi)
        rays = np.asarray(image.crop(box))[:, ::-1, :]
        normal_start, step = width - 1, -1

    exterior, safe = [], []
    for i, ray in enumerate(rays):
        t = lo + i - along
        clear = np.flatnonzero(ray[:, 3] < 120)
        if not len(clear):
            continue
        # An isolated antialiased speck is insufficient to count as entering the panel.
        k = int(clear[0])
        if len(ray) < k + 8 or np.count_nonzero(ray[k:k + 8, 3] < 120) < 7:
            continue
        exterior.append((t, normal_start + step * (k - .5)))
        r, g, b, a = ray.astype(np.int16).T
        red = np.flatnonzero((a > 110) & (r - g > 60) & (r - b > 60))
        red = red[red > k]
        if not len(red):
            continue  # A gap in the dashed safe line.
        first_dash = np.split(red, np.flatnonzero(np.diff(red) > 1) + 1)[0]
        if len(first_dash) >= 2:
            safe.append((t, normal_start + step * float(np.mean(first_dash))))
    return fit_at_center(exterior), fit_at_center(safe)


def locate(archive, seam, panel, side, reference, size):
    name = f"allover_print_unisex_sweatshirt_{panel}_template.png"
    raw = archive.read(name)
    along, normal = (reference[0], reference[1]) if side == "top" else (reference[1], reference[0])
    with Image.open(io.BytesIO(raw)) as image:
        if image.size != size or image.mode != "RGBA":
            raise ValueError(f"Unexpected guide frame or channels on {name}")
        outer, safe = read_bands(image, side, along)
    edge, limit = outer["at_target_px"], safe["at_target_px"]
    middle = (edge + limit) / 2
    slope = (outer["slope"] + safe["slope"]) / 2
    xy = [along, middle] if side == "top" else [middle, along]
    dx, dy = (-1, -slope) if side == "top" else (slope, 1)
    length = math.hypot(dx, dy)
    tangent = [dx / length, dy / length]
    return {
        "join": seam, "panel": panel, "edge": side, "png_member": name,
        "png_sha256": hashlib.sha256(raw).hexdigest(), "along_axis": "x" if side == "top" else "y",
        "along_px": round(along, 3), "outer": outer, "safe": safe,
        "band_width_along_ray_px": round(abs(edge - limit), 2),
        "guide_seed_xy_px": [round(v, 3) for v in xy], "guide_unit_tangent": tangent,
        "native_calibrated_construction_xy_px": [round(v, 3) for v in reference],
        "prior_between_boundaries": min(edge, limit) <= normal <= max(edge, limit),
        "prior_fraction_from_safe_toward_outer": round((normal - limit) / (edge - limit), 4),
        "midpoint_distance_to_prior_px": round(abs(middle - normal), 2),
    }


def seed_part(result, size):
    # A 1000-pixel local tangent gives the shared strip a scale in source pixels.
    pts = []
    for offset in (-500, 500):
        pts.append([round((x + offset * d) / (n - 1), 8) for x, d, n in
                    zip(result["guide_seed_xy_px"], result["guide_unit_tangent"], size)])
    return {"points": pts, "normal": -1}


def pdf_safe_crossing(path, size, along_axis, along, edge):
    """Intersect the exported PDF line/cubic segments with the same PNG scanline."""
    axis = 0 if along_axis == "x" else 1
    hits = []
    for segment in path:
        op = segment["op"]
        points = np.asarray(segment["uv"]) * size if segment["uv"] else []
        if op == "m":
            start = current = points[0]
            continue
        if op == "h":
            points = [start]
        if op in ("l", "h"):
            coefficients = np.array([points[0] - current, current])
        elif op == "c":
            a, b, end = points
            coefficients = np.array([end - 3*b + 3*a - current, 3*(current - 2*a + b),
                                     3*(a - current), current])
        else:
            raise ValueError(f"Unexpected PDF path command {op}")
        polynomial = coefficients[:, axis].copy()
        polynomial[-1] -= along
        for t in np.roots(polynomial):
            if abs(t.imag) < 1e-7 and 0 <= t.real <= 1:
                hits.append(float(np.polyval(coefficients[:, 1-axis], t.real)))
        current = points[-1]
    return max(hits) if edge == "right" else min(hits)


def summary_figure(rows, dest):
    image = Image.new("RGB", (940, 386), "#f7f9f6")
    draw = ImageDraw.Draw(image)
    def font(n, bold=False):
        try:
            return ImageFont.truetype("segoeuib.ttf" if bold else "segoeui.ttf", n)
        except OSError:
            return ImageFont.load_default(size=n)
    ink, muted, gold, guide = "#143840", "#476168", "#ad530a", "#087b77"
    draw.text((26, 14), "Where the calibrated stripe sits on each guide", font=font(26, True), fill=ink)
    draw.text((27, 58), "All bars start at the dashed safe line and extend to the outer silhouette. Distances are source-file pixels.", font=font(16), fill=muted)
    draw.text((28, 103), "Placement", font=font(15, True), fill=ink)
    draw.text((215, 103), "Safe line", font=font(15, True), fill=ink)
    draw.text((710, 103), "Midpoint to calibrated stripe", font=font(15, True), fill=ink)
    for i, row in enumerate(rows):
        y = 160 + i * 48
        label = ("Body side" if row["join"] == "body-side" else "Left armhole") + " / " + row["panel"].replace("left_sleeve", "sleeve")
        draw.text((28,y-12), label, font=font(16), fill=ink)
        left = 242
        width = row["band_width_along_ray_px"] * .57
        right = left + width
        middle = left + width / 2
        old = left + width * row["prior_fraction_from_safe_toward_outer"]
        draw.line((left,y,right,y), fill="#a5bec0", width=7)
        draw.line((left,y-8,left,y+8), fill=guide, width=3)
        draw.line((right,y-8,right,y+8), fill=ink, width=3)
        draw.line((middle,y-10,middle,y+10), fill="#2c5791", width=3)
        draw.ellipse((old-6,y-6,old+6,y+6), fill=gold)
        draw.text((713,y-12), f'{row["midpoint_distance_to_prior_px"]:.0f} px', font=font(17,True), fill=ink)
    draw.ellipse((28,351,40,363), fill=gold)
    draw.text((49,344), "Native-calibrated stripe origin", font=font(15), fill=muted)
    draw.line((335,346,335,365), fill="#2c5791", width=3)
    draw.text((346,344), "Guide midpoint", font=font(15), fill=muted)
    draw.text((581,344), "Sweatshirt 320  /  M selected in native preview", font=font(15), fill=muted)
    image.save(dest)


def score_strips(folder):
    metrics = {}
    for path in sorted(folder.glob("*-unwrapped.png")):
        with Image.open(path) as image:
            rgb = np.asarray(image.convert("RGB"), dtype=np.int16)
        r, g, b = rgb.transpose(2, 0, 1)
        amber = (r > 130) & (r - g > 48) & (g - b > 34)
        middle = image.width // 2
        rows = [np.flatnonzero(amber[:, x]) for x in (middle - 1, middle)]
        if any(len(values) < 2 for values in rows):
            raise ValueError(f"Missing amber crossing at the center of {path.name}")
        centers = [float(values.mean()) for values in rows]
        gap = abs(centers[0] - centers[1])
        metrics[path.stem.removesuffix("-unwrapped")] = {
            "center_rows": centers, "amber_width_rows": [len(v) for v in rows],
            "center_gap_rows": round(gap, 2), "gap_fraction_of_narrower_stroke": round(gap / min(map(len, rows)), 3)}
    return metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    prior_file = PHASE / "calibration.json"
    prior = json.loads(prior_file.read_text(encoding="utf-8"))
    size = tuple(prior["canvas_px"])
    rows = []
    seed = {"product": "Printful 320, experimental guide midpoint", "canvas_px": list(size), "dpi": prior["dpi"], "seams": []}
    with zipfile.ZipFile(ARCHIVE) as archive:
        for seam in prior["seams"]:
            parts = {}
            for panel in seam["order"]:
                reference = prior_anchor(seam, seam["parts"][panel], size)
                result = locate(archive, seam["id"], panel, SIDES[seam["id"], panel], reference, size)
                rows.append(result)
                parts[panel] = seed_part(result, size)
            seed["seams"].append({"id": seam["id"], "parts": parts, "order": seam["order"],
                                  "target_s": .5, "width_s": .18, "depth_px": 900, "slope": 0,
                                  "offset_part": seam["offset_part"], "offset_s": .36})
    pdf_file = HERE.parent / "pdf-paths" / "findings.json"
    pdf_curves = json.loads(pdf_file.read_text(encoding="utf-8"))["sweatshirt"]["safe_vectors"]
    for row in rows:
        name = {"front": "front", "left_sleeve": "wearer_left_sleeve"}.get(row["panel"])
        if name in pdf_curves:
            point = pdf_safe_crossing(pdf_curves[name]["normalized_uv_path"], size, row["along_axis"],
                                      row["along_px"], row["edge"])
            row["pdf_safe_crossing_px"] = round(point, 3)
            row["pdf_minus_png_safe_px"] = round(point - row["safe"]["at_target_px"], 3)
    report = {"catalog_product_id": 320, "units": "source PNG pixel centers, upper-left origin",
              "source_archive_sha256": hashlib.sha256(ARCHIVE.read_bytes()).hexdigest(),
              "native_profile_sha256": hashlib.sha256(prior_file.read_bytes()).hexdigest(),
              "pdf_vectors_used_only_for_crosscheck": "../pdf-paths/findings.json",
              "fit_window_each_side_source_px": HALF_WINDOW,
              "design": "Native profile supplies only the along-edge coordinate for the seed. Guide midpoint and tangent set the crossing. The accepted normal coordinate is held for comparison.",
              "rows": rows}
    profile = args.out / "seed-profile.json"
    for path, data in [(profile, seed), (args.out / "band-measurements.json", report)]:
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    summary_figure(rows, args.out / "guide-bands.png")
    diagnostic = args.out / "diagnostic"
    diagnostic.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="printful-strip-seed-") as temp:
        subprocess.run([sys.executable, str(PHASE / "scripts" / "seam-strips.py"), "render",
                        "--profile", str(profile.resolve()), "--out", temp], check=True)
        for panel in ("front", "back", "left_sleeve"):
            shutil.copyfile(Path(temp) / f"strip-{panel}.png", diagnostic / f"guide-mid-{panel}.png")
    strips = args.out / "registered-strips"
    subprocess.run([sys.executable, str(PHASE / "scripts" / "seam-strips.py"), "unwrap",
                    "--profile", str(prior_file), "--source", str(diagnostic.resolve()),
                    "--pattern", "guide-mid-{panel}.png", "--out", str(strips.resolve())], check=True)
    scores = {
        "frame": "164 by 230 local strip image, amber centers at columns 81 and 82. Rows express the calibrated along-edge parameter. These are not native screen pixels.",
        "new_guide_seed": score_strips(strips),
        "previous_calibrated_control": score_strips(PHASE / "previews" / "calibration-strips"),
    }
    (args.out / "registered-check.json").write_text(json.dumps(scores, indent=2) + "\n", encoding="utf-8")
    for row in rows:
        print(row["join"], row["panel"], row["band_width_along_ray_px"], row["midpoint_distance_to_prior_px"])


if __name__ == "__main__":
    main()
