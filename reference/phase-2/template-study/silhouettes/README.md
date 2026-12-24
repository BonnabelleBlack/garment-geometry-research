# Approximate transparent artwork-piece silhouettes

This check derives coarse digital placement-region silhouettes from the ten exterior panel PNGs in the official sweatshirt and hoodie guide ZIPs. It includes four sweatshirt panels (front, back, left sleeve, right sleeve) and six hoodie panels (front, back, left sleeve, right sleeve, hood layout, front pocket). Input names, source canvas dimensions, SHA-256 hashes, selected component counts, sample scale, and row-span coverage are recorded in `silhouette-geometry.json`.

Run with the bundled Python runtime that includes Pillow and NumPy:

```powershell
& 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe' .\extract_silhouettes.py
```

## Method

The script reads PNG members directly from the original ZIPs and samples only their alpha masks, using nearest-neighbor resize to a longest side of at most 800 pixels. The editable-area candidates are transparent pixels (`alpha < 128`); opaque white and colored guide marks are excluded. 8-connected regions smaller than 3% of the sampled sheet are rejected, which excludes small typography, dimensions, and tiny marks. One centered upper component on each sweatshirt front/back sheet is retained at a lower 1.5% threshold because it aligns to the top collar artwork in the cached supplier placement preview and native editor board. The overprinted Printful/instruction glyphs are opaque and excluded by the alpha mask; only the component's outer placement silhouette is kept. Remaining regions are labeled by panel position as body, collar, trim/cuff, hood piece, or front pocket. The hood guide yields four separate pieces, explicitly labeled `inside_hood` (top pair in guide) and `outside_hood` (bottom pair). Left/right in those names describes the diagram layout, not garment-wearer side.

The sweatshirt front/back sheets contain a separate collar strip above each torso, one torso, and one lower band. The collar strip's guide has a Printful banner/logo over it, but the transparent piece silhouette is a real printable region: its guide coordinates predict the cached 600 px supplier-placement preview's strip at x=208.8–390.6, y=4.3–32.8 (observed opaque art bounds x=209–391, y=5–34). Mapping to the 419 px native editor board predicts x=146.5–272.0, y=3.0–22.7 (observed dark artwork x=147–273, y=3–23). This roughly 1 px agreement supports retaining the collar mask while excluding the printed logo glyphs. The lower band has a horizontal folding line that splits its alpha mask into two adjacent components; the script merges that pair into one `lower_band_panel`, and the source overview shows the fold. The torso has a neck opening/notch represented in top row spans. The hoodie sheets each have one lower band; sleeves have one cuff component.

For each selected shape, `row_spans_grid_y0_y1_intervals_x0_x1` stores y-ranges with stable x-intervals in the sampled grid; multiple intervals are retained for the centered neck opening on body panels. Interior type and dashed guide marks are discarded by taking the row's outer envelope. The coverage value is the fraction of that row-envelope grid area that was transparent in the source mask, before those interior marks were filled. This is a mask-coverage check, not an independent positional accuracy measurement.

The source grids are 611×800 for the sweatshirt (about 8.24×8.25 source px per sample) and 800×800 for the hoodie (7.5×7.5 source px per sample). Each approximate boundary has up to about one sample-cell of quantization uncertainty per axis (roughly 7.5–8.25 source pixels), plus any ambiguity from anti-aliasing or the alpha threshold. The row spans are approximate pixel-space artwork extents, not dimensioned vector outlines.

## Visual review

`silhouette-overview.png` lightly tints each extracted row-span mask and draws its 4-neighbor raster boundary over the alpha-composited guide. Red marks main body/sleeve shapes, orange marks collars, blue marks lower bands/cuffs, magenta marks the four inside/outside hood pieces, and green marks the pocket. The top/bottom bounds of bands and cuffs are visible; the split hood pieces remain distinct; the front-pocket trapezoid and body neck notches remain visible without outlines crossing the neck gap. Only the ten source PNGs were inspected at this reduced resolution, so the overview is a qualitative validation against the actual guide diagrams.

## Interpretation limits

These boundaries describe **digital placement regions in the vendor guide templates**. The guides' dashed inner limits are placement/safe-area artwork and were excluded; they are not treated as stitch lines. The extracted silhouettes are not physical cut lines, seam allowances, sewing paths, size-graded patterns, or evidence of fit/easing/stretch. Raster alpha provides no vector path semantics, and boundaries may include vendor illustration choices or bleed. Use them as rough panel placement masks for testing artwork-to-artboard assumptions; physical stitch geometry requires separate manufacturer pattern or production evidence.

ZIP source URLs and original archive hashes are in [`../originals/manifest.json`](../originals/manifest.json). This script creates no full-size raster copies and does not call vendor services.
