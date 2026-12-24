"""Render a shared crossing on paired 2D strips or unwrap arbitrary panel artwork."""
import argparse
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
GROUNDS = {"front": "#16333d", "back": "#573d50", "left_sleeve": "#235953"}
COURSE = "#ff9b36"
WITNESS = "#bcefe1"


def source_point(part, s, n, size, refined=False, trial=False):
    """Map a shared along-seam parameter and a signed normal distance to file pixels."""
    if refined:
        shift_key = "trial_s" if trial else "refinement_s"
        s += part.get(shift_key, 0) + n * part.get("refinement_s_per_normal_px", 0)
    a, b = [[u * (size[0] - 1), v * (size[1] - 1)] for u, v in part["points"]]
    dx, dy = b[0] - a[0], b[1] - a[1]
    scale = part["normal"] * n / math.hypot(dx, dy)
    return a[0] + s * dx - scale * dy, a[1] + s * dy + scale * dx


def draw_crossing(draw, seam, panel, size, offset, refined, trial):
    part = seam["parts"][panel]
    depth = seam["depth_px"]
    for center, width, color in [(seam["target_s"], seam["width_s"], COURSE),
                                 (0.09, 0.063, WITNESS)]:
        corners = []
        for n, sign in [(-depth, -1), (depth, -1), (depth, 1), (-depth, 1)]:
            s = center + offset + sign * width / 2 + seam["slope"] * n
            corners.append(source_point(part, s, n, size, refined, trial))
        draw.polygon(corners, fill=color)


def render(config, out, fault, refined, trial):
    size = tuple(config["canvas_px"])
    for panel, color in GROUNDS.items():
        if fault and not any(s["id"] == fault and s["offset_part"] == panel for s in config["seams"]):
            continue
        if refined and not any("refinement_s" in s["parts"].get(panel, {}) for s in config["seams"]):
            continue
        im = Image.new("RGB", size, color)
        draw = ImageDraw.Draw(im)
        for seam in config["seams"]:
            if panel in seam["parts"]:
                offset = seam["offset_s"] if seam["id"] == fault and panel == seam["offset_part"] else 0
                draw_crossing(draw, seam, panel, size, offset, refined, trial)
        suffix = "-shifted" if fault else ""
        if refined:
            suffix = "-refined" if trial else "-final"
        im.save(out / f"strip-{panel}{suffix}.png", dpi=(config["dpi"],) * 2)
        im.close()


def unwrap(config, source, pattern, out):
    """Read both original images along the two measured segments, one source at a time."""
    half, rows = 82, 230
    for seam in config["seams"]:
        paired = Image.new("RGB", (half * 2, rows))
        for side, panel in enumerate(seam["order"]):
            name = f"strip-{panel}.png"
            if pattern:
                name = pattern.format(panel=panel)
            elif "refinement_s" in seam["parts"][panel]:
                name = f"strip-{panel}-final.png"
            with Image.open(source / name) as original:
                if original.size != tuple(config["canvas_px"]):
                    raise ValueError(f"{panel} file has a different canvas")
                size = original.size
                original.thumbnail((1259, 1650), Image.Resampling.BILINEAR)
                im = original.convert("RGB")
            pixels = im.load()
            for y in range(rows):
                s = y / (rows - 1)
                for i in range(half):
                    n = (side * half + i - half + 0.5) * 4
                    x0, y0 = source_point(seam["parts"][panel], s, n, size, refined=True)
                    x = min(im.width - 1, max(0, round(x0 * (im.width - 1) / (size[0] - 1))))
                    v = min(im.height - 1, max(0, round(y0 * (im.height - 1) / (size[1] - 1))))
                    paired.putpixel((side * half + i, y), pixels[x, v])
            im.close()
        paired.save(out / f'{seam["id"]}-unwrapped.png')


def course_points(config, at, depth):
    """Return editable normalized source paths across each calibrated neighborhood."""
    size = config["canvas_px"]
    result = {}
    for seam in config["seams"]:
        center = seam["target_s"] if at is None else at
        result[seam["id"]] = {}
        for panel, part in seam["parts"].items():
            points = []
            for n in [-depth, -depth / 2, 0, depth / 2, depth]:
                x, y = source_point(part, center + n * seam["slope"], n, size, refined=True)
                points.append([round(x / (size[0] - 1), 5), round(y / (size[1] - 1), 5)])
            result[seam["id"]][panel] = points
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["render", "unwrap", "points"])
    parser.add_argument("--profile", type=Path, default=ROOT / "calibration.json")
    parser.add_argument("--out", type=Path, default=ROOT / "strips")
    parser.add_argument("--source", type=Path, default=ROOT / "strips")
    parser.add_argument("--pattern", help="input filename with {panel}, e.g. soundings-{panel}.png")
    parser.add_argument("--at", type=float, help="position along the short calibrated segment, 0 to 1")
    parser.add_argument("--depth", type=int, default=500, help="source pixels on each side for points")
    variant = parser.add_mutually_exclusive_group()
    variant.add_argument("--fault", choices=["body-side", "left-armhole"])
    variant.add_argument("--trial", action="store_true", help="export the first sleeve refinement")
    variant.add_argument("--refined", action="store_true", help="export the final corrected sleeve")
    args = parser.parse_args()
    config = json.loads(args.profile.read_text(encoding="utf-8"))
    if args.at is not None and not 0 <= args.at <= 1:
        parser.error("--at must stay between 0 and 1")
    if args.depth <= 0 or args.depth > min(s["depth_px"] for s in config["seams"]):
        parser.error("--depth must stay inside the calibrated strip")
    if args.operation == "points":
        print(json.dumps(course_points(config, args.at, args.depth), indent=2))
        return
    args.out.mkdir(parents=True, exist_ok=True)
    if args.operation == "render":
        render(config, args.out, args.fault, args.refined or args.trial, args.trial)
    else:
        unwrap(config, args.source, args.pattern, args.out)


if __name__ == "__main__":
    main()
