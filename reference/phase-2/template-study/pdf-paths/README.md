# PDF vector path pilot

This small pilot checks whether Printful's official sweatshirt and hoodie PDFs contain geometry that can be tied to the original panel artwork PNGs. It reads the preserved ZIPs in `../originals/` directly and does not extract or modify their contents.

## Result

The sweatshirt PDF page 1 contains four red file-frame rectangles. Color, bounding box, nearby label text and aspect ratio identify these as **FRONT**, **BACK**, **RIGHT SLEEVE**, and **LEFT SLEEVE**. Each frame has an aspect ratio within 0.00003 of the 5037:6600 pixel canvas. `findings.json` records the page-point bounding boxes and a normalized UV transform for each frame.

Inside the front and wearer-left sleeve frames, the largest red dashed vectors are selected as **Safe Print Area** paths and compared with the matching original panel PNGs. `findings.json` includes the complete normalized UV paths and the comparison metrics. Front: median nearest-red distance 0.54 px, p95 12.75 px, 60.27% within 2 px, 71.92% within 5 px. Wearer-left sleeve: median 3.35 px, p95 14.62 px, 39.52% within 2 px, 58.87% within 5 px.

Those are deliberately uncensored distances: the script samples the flattened path (8 samples per cubic segment) and, for each point, finds the nearest pixel across the **entire corresponding PNG** matching a fixed red-guide mask (`R>180, G<115, B<125, alpha>200`). There is no tuned radius cutoff; dashed gaps remain in the sample set. This allows other red marks to count as a nearest match in sparse areas, so the metrics are diagnostics, not a contour guarantee. The front and sleeve cyan overlays make the geometric agreement visible: [front overlay](front-safe-overlay.png), [wearer-left sleeve overlay](left-sleeve-safe-overlay.png).

This is useful as a repeatable way to recover the safe-print boundary from the vendor diagram in digital canvas coordinates. It is **not** a garment cut/sew line: the vectors are explicitly the red dashed safe-print boundaries. The red frames are just diagram borders. The garment's outer cut outline was not exported because it was not registered against the PNG alpha edge; any outer silhouette on the PDF remains schematic and unverified. Do not use these lines as a seam map or manufacturing alignment evidence.

The hoodie PDF is six US-letter pages. The observed product and panel images are mostly embedded rasters, with sparse remaining vector diagrams/callouts. The pilot found no identifiable vector geometry registered to a 6000×6000 printfile canvas, so the sweatshirt frame/path approach does not transfer to the hoodie PDF based on this evidence.

## Reproduce

Use the bundled Python runtime identified in `../../artwork/art-notes.md`, which already includes `pdfplumber`, `numpy`, and Pillow. From this directory:

```powershell
& 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe' extract_paths.py
```

The script writes `findings.json` and both safe-area overlay images. It selects curves by stroke color, dash pattern and bounds within the page, then maps each point through the measured file frame. The original ZIPs are its only inputs.
