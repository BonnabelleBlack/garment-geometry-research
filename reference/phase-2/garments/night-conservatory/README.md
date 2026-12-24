# Night Conservatory

Sol-Low (GPT-6.2-Sol at low reasoning effort) designed this garment on 2026-11-30 in a fresh context from the saved handoff and a brief for an original nocturnal botanical sweatshirt. Sol drew all four sheets and checked the exported strips and native captures. The supervising agent operated Fourthwall, captured the two camera poses and downloaded the six mockups. [Sol handoff](../../SOL.md) · [Four Fourthwall views](previews/fourthwall-garment.jpg)

Original artwork for the Fourthwall Sublicolor 141 sweatshirt with size M selected. Ivory moonflowers, two shades of green foliage and copper stems sit on a midnight-blue ground. The front centers the open flower in a glazed arch. The back makes the crescent the focal point and holds the garden low. The wearer's left sleeve carries the front vine into its own moonflower study. The right sleeve has a separate crescent and flower under a narrow arch. Repeating diamonds and stars cover both cuffs, collars and waistband pieces.

[Four print PNGs](art/) · [Four placement regions](previews/garment-pieces.png) · [Editable source](draw.py) · [Print file and mockup checksums](SHA256SUMS.txt)

## Reproduce

Run these commands from Phase 2 with the existing bundled Python and Pillow listed in the [handoff](../../SOL.md). The renderer rasterizes one panel at a time. Use `--panel back` (or another placement name) to re-export a single sheet.

```powershell
python garments/night-conservatory/draw.py
python scripts/seam-strips.py unwrap --source garments/night-conservatory/art --pattern 'conservatory-{panel}.png' --out garments/night-conservatory/previews/strips
python garments/night-conservatory/check.py
```

The four 5037 × 6600 RGB sheets carry an embedded sRGB profile and 150 DPI metadata. The placement overview masks them to the supplier's approximate piece outlines. The production art itself has a full-bleed background with no guide marks. The incoming handoff had SHA-256 `77fbe39f8ad98ee02df47c617e66a9e17ee7016d6183ca19dbf4b21a01f6e603` before this run's mockup instructions were appended.

The seam centers come from the 2026-11-30 calibration, SHA-256 `99eaec140d687d174f4714c0196c5d8df51d8d20b9f1461808026c4044f28ee9`. At the two center columns of the unwrapped body-side strip the copper center is 127.0 and 127.0 strip pixels, with widths of 33 and 33. At the left armhole it is 110.0 and 110.5, with widths of 39 and 32. Each sample is a single stroke. [141 calibration](../../calibration.json)

[Body-side strip](previews/strips/body-side-unwrapped.png) · [Left armhole strip](previews/strips/left-armhole-unwrapped.png)

## Two checks in Fourthwall’s rotatable view

Fourthwall accepted the four sheets at their default centered 33.58 × 44.00 inch placement and displayed **Good / 150 DPI**. M was the only selected size. We chose black stitching for the midnight ground. [Final size and stitch settings](native/product-settings.png)

| Copper crossing | First center gap | Repeat center gap | Stroke widths in the first view | Camera evidence |
| --- | ---: | ---: | ---: | --- |
| Front to wearer’s left sleeve | 0.85 px | 0.85 px | 6.0 / 5.5 px | [Front](native/front.png) · [Repeat](native/front-repeat.png) |
| Front to back at wearer’s left side | 0.82 px | 0.56 px | 7.4 / 7.3 px | [Low side](native/side.png) · [Repeat](native/side-repeat.png) |

Both stems read as continuous on the first upload and again after reopening the rotatable view. The repeat used the same files and poses after the stitch choice. These values are projected vertical differences in screen pixels with roughly 1–2 px reading uncertainty. The first body-side estimate falls to 0.01 px with a nearer fit and 0.00 px at the nearest direct samples. Sol kept the first uploads. The right sleeve uses the color palette, arch, flower and cuff to coordinate it with the body. Its armhole has no measured crossing. Physical cutting, sewing and size grading remain unverified. [Enlarged camera details](previews/seam-details.png) · [First readings](native/seam-measurements.json) · [Repeat readings](native/seam-repeat.json)

The camera PNGs retain the 1440 × 900 page viewport without scaling. To reproduce the measurements and the two review sheets from the garment folder, run the following commands with the same Python and Pillow.

```powershell
python measure.py native/front.png native/side.png
python measure.py native/front-repeat.png native/side-repeat.png
python present.py
```

## Downloaded Fourthwall mockups

Fourthwall's **Preview** tab generated six 800 × 800 transparent PNGs inside the Design step. We saved each original with **Download mockup**. The front mockup shows a small dark notch in the shoulder vine. In the front three-quarter mockup the sleeve segment resumes farther down at a fold. These poses leave visibility across the shoulder unresolved. They do not distinguish fabric occlusion from a difference in the mockup's artwork mapping. The rotatable front view above is the one with measured seam coordinates. The experiment ended in the unpublished Design step without a listing, purchase or sample order.

| View | Front | Back |
| --- | --- | --- |
| Flat lay | [Front](native/mockup-front-flat.png) | [Back](native/mockup-back-flat.png) |
| Straight on | [Front](native/mockup-front.png) | [Back](native/mockup-back.png) |
| Three-quarter | [Wearer’s left sleeve](native/mockup-wearer-left.png) | [Wearer’s right sleeve](native/mockup-wearer-right.png) |
