"""Inspect vendor PDF vectors against retained garment PNG templates.

Uses the Creator OS bundled Python runtime (pdfplumber, Pillow, numpy already
available); reads but does not unpack source ZIPs or modify their contents.
"""
from __future__ import annotations

import json
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pdfplumber
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ORIGINALS = HERE.parent / "originals"
OUT = HERE / "findings.json"
SWEAT_ZIP = ORIGINALS / "320-sweatshirt.zip"
HOODIE_ZIP = ORIGINALS / "388-hoodie.zip"
RED = lambda c: isinstance(c, tuple) and len(c) >= 3 and c[0] > .85 and c[1] < .35 and c[2] < .38


def sample_path(path):
    """Flatten pdfplumber m/l/c/h path operations to 8 samples per cubic."""
    points = []
    current = start = None
    for cmd, *args in path:
        if cmd == "m":
            current = tuple(args[0]); start = current; points.append(current)
        elif cmd == "l":
            current = tuple(args[0]); points.append(current)
        elif cmd == "c":
            c1, c2, end = map(tuple, args)
            p0 = current
            for i in range(1, 9):
                t = i / 8
                q = tuple((1-t)**3*p0[j] + 3*(1-t)**2*t*c1[j] + 3*(1-t)*t*t*c2[j] + t**3*end[j] for j in range(2))
                points.append(q)
            current = end
        elif cmd == "h" and start is not None:
            current = start; points.append(start)
    return points


def png_alignment(zipfile, pdf_curve, frame, template_name, preview_name):
    with ZipFile(zipfile) as archive:
        im = Image.open(BytesIO(archive.read(template_name))).convert("RGBA")
    w, h = im.size
    x0, y0, x1, y1 = frame
    pdf_points = sample_path(pdf_curve["path"])
    mapped = [((x-x0)/(x1-x0)*w, (y-y0)/(y1-y0)*h) for x, y in pdf_points]
    arr = np.asarray(im)
    red = (arr[:, :, 0] > 180) & (arr[:, :, 1] < 115) & (arr[:, :, 2] < 125) & (arr[:, :, 3] > 200)
    red_y, red_x = np.nonzero(red)
    distances = []
    for x, y in mapped:
        ix, iy = round(x), round(y)
        # Uncensored nearest red pixel over the entire PNG: includes dash gaps,
        # with no tuned search radius or path-specific color selection.
        distances.append(float(np.hypot(red_x-x, red_y-y).min()) if len(red_x) else None)
    valid = np.array([d for d in distances if d is not None])
    # Save a cropped overlay with the transformed PDF path in cyan over the PNG guide.
    xs, ys = [p[0] for p in mapped], [p[1] for p in mapped]
    crop = (max(0, int(min(xs))-45), max(0, int(min(ys))-45), min(w, int(max(xs))+46), min(h, int(max(ys))+46))
    preview = im.crop(crop)
    draw = ImageDraw.Draw(preview)
    draw.line([(x-crop[0], y-crop[1]) for x, y in mapped], fill=(0, 230, 255, 255), width=9)
    preview = preview.resize((max(1, preview.width//3), max(1, preview.height//3)), Image.Resampling.LANCZOS)
    preview.save(HERE / preview_name)
    indices = sorted(set(round(i*(len(mapped)-1)/4) for i in range(5)))
    return {
        "template": template_name, "template_px": [w, h], "mapped_pdf_path_sample_count": len(mapped),
        "uncensored_nearest_red_pixel_anywhere_in_full_png_px": {"median": round(float(np.median(valid)), 2), "p95": round(float(np.percentile(valid, 95)), 2), "max": round(float(np.max(valid)), 2), "within_2px_fraction": round(float((valid <= 2).mean()), 4), "within_5px_fraction": round(float((valid <= 5).mean()), 4), "sampling_policy": "146 (or path-derived equivalent) flattened path samples; nearest pixel over the complete PNG red-guide mask (R>180,G<115,B<125,alpha>200), no radius cutoff; gaps remain in the sample set"},
        "sample_points_pdf_pt_and_template_px": [
            {"pdf_pt": [round(pdf_points[i][0], 3), round(pdf_points[i][1], 3)], "template_px": [round(mapped[i][0], 2), round(mapped[i][1], 2)]}
            for i in indices
        ],
        "preview": f"{preview_name} (cyan is PDF path transformed by frame; underlying red guide line is the original PNG)",
    }


def sweatshirt_report():
    with ZipFile(SWEAT_ZIP) as z:
        pdf_data = z.read("Sweatshirt_GUIDELINE.pdf")
    with pdfplumber.open(BytesIO(pdf_data)) as pdf:
        page = pdf.pages[0]
        # The four red-stroked frame rectangles are selected by their shared size/aspect and color.
        frames = [r for r in page.rects if RED(r.get("stroking_color")) and 430 < r["width"] < 480 and 590 < r["height"] < 620]
        frames = sorted(frames, key=lambda r: (r["top"], r["x0"]))
        if len(frames) != 4:
            raise RuntimeError(f"Expected four matched red frames, found {len(frames)}")
        labels = []
        for r in frames:
            text = page.crop((r["x0"]-15, r["top"]-45, r["x1"]+15, r["bottom"]+25)).extract_text() or ""
            text = " ".join(text.split())
            labels.append(next((name for name in ("FRONT", "BACK", "LEFT SLEEVE", "RIGHT SLEEVE") if name in text), text))
        frames_json = []
        for r, label in zip(frames, labels):
            frames_json.append({"label": label, "bbox_page_pt_top_origin": [round(r["x0"], 4), round(r["top"], 4), round(r["x1"], 4), round(r["bottom"], 4)], "frame_px_equivalent": [5037, 6600], "mapping": "u=(x-x0)/(x1-x0), v=(y-top)/(bottom-top); then px=u*5037, py=v*6600", "frame_aspect_ratio": round(r["width"] / r["height"], 7), "canvas_aspect_ratio": round(5037/6600, 7)})
        safe_results = {}
        for frame, label, template, preview in (
            (frames[0], "front", "allover_print_unisex_sweatshirt_front_template.png", "front-safe-overlay.png"),
            (frames[3], "wearer_left_sleeve", "allover_print_unisex_sweatshirt_left_sleeve_template.png", "left-sleeve-safe-overlay.png"),
        ):
            candidates = [c for c in page.curves if RED(c.get("stroking_color")) and c.get("dash") and c["x0"] >= frame["x0"] and c["x1"] <= frame["x1"] and c["top"] >= frame["top"] and c["bottom"] <= frame["bottom"] and c["width"] > 250 and c["height"] > 300]
            if not candidates:
                raise RuntimeError(f"Could not isolate red dashed safe-area vector inside {label} frame")
            safe = max(candidates, key=lambda c: c["width"]*c["height"])
            normalized_path = []
            for cmd, *coords in safe["path"]:
                mapped_coords = [[round((x-frame["x0"])/frame["width"], 7), round((y-frame["top"])/frame["height"], 7)] for x, y in coords]
                normalized_path.append({"op": cmd, "uv": mapped_coords})
            fit = png_alignment(SWEAT_ZIP, safe, (frame["x0"], frame["top"], frame["x1"], frame["bottom"]), template, preview)
            safe_results[label] = {"selection": "frame-contained red dashed curve with largest bbox", "bbox_page_pt_top_origin": [round(safe["x0"], 4), round(safe["top"], 4), round(safe["x1"], 4), round(safe["bottom"], 4)], "path_commands": len(safe["path"]), "normalized_uv_path": normalized_path, "registration": fit}
        return {
            "source_pdf": "320-sweatshirt.zip:Sweatshirt_GUIDELINE.pdf", "page": 1,
            "page_size_pt": [page.width, page.height], "frames": frames_json,
            "frame_selection": "red stroke plus aspect ratio matching the 5037:6600 vendor canvas; labels read from adjacent PDF text",
            "safe_vectors": safe_results,
            "path_bbox_is_safe_print_area": True,
        }


def hoodie_report():
    with ZipFile(HOODIE_ZIP) as z:
        data = z.read("AOP_Hoodie_guideline.pdf")
    with pdfplumber.open(BytesIO(data)) as pdf:
        pages = []
        for i, p in enumerate(pdf.pages, 1):
            pages.append({"page": i, "size_pt": [p.width, p.height], "rects": len(p.rects), "curves": len(p.curves), "lines": len(p.lines), "embedded_images": len(p.images), "image_boxes_pt_top_origin": [[round(im["x0"], 2), round(im["top"], 2), round(im["x1"], 2), round(im["bottom"], 2)] for im in p.images]})
        return {"source_pdf": "388-hoodie.zip:AOP_Hoodie_guideline.pdf", "pages": pages, "assessment": "Unlike the sweatshirt PDF page-1 inset, the hoodie PDF is six US-letter pages. Product/panel visuals are mostly embedded raster images; remaining vector paths are sparse diagrams and callouts. No vector geometry was found that registers to the 6000x6000 printfile canvas. The hoodie diagram therefore does not offer the same usable frame-to-file-scale path extraction in this pilot."}


def main():
    report = {
        "generated_at_utc": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(timespec="seconds"),
        "method": "pdfplumber vector objects selected by color and bbox; PDF coordinates normalized through vendor frame to template PNG dimensions; source archives read only",
        "sweatshirt": sweatshirt_report(),
        "hoodie": hoodie_report(),
        "limits": ["PDF paths exported are vendor safe-print boundaries, not sew-line/manufacturing measurements.", "Canvas registration validates digital geometry only.", "Frame red stroke is a page diagram border, not a garment edge.", "No garment cut/outer silhouette is exported: its registration to the original PNG alpha edge was not established, so any PDF silhouette stays schematic and unverified."],
    }
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
