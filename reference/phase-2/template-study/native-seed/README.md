# Guide-seeded stripes on the Sublicolor 141 sweatshirt

On November 30, 2026, the guide-seeded amber stripe met across the body side seam in Fourthwall’s assembled preview with size M selected. The wearer’s left sleeve initially met the chest about **1.9 screen pixels high**. Moving the sleeve stripe 40 pixels toward the front underarm in the source artwork brought the fitted centers to **0.3 screen pixels apart**. The back met the front about **0.7 screen pixels high** in both captures. These final gaps are within the roughly 1–2 pixel reading uncertainty of the native views.

![Native garment views and enlarged before-and-after details](seam-comparison.png)

| Observed crossing | Guide seed | After adjusting the sleeve | Native camera |
| --- | --- | --- | --- |
| Front to wearer’s left sleeve | [Front before](before-front.jpg) | [Front after](after-front.jpg) | Default front, armhole on the viewer’s right |
| Front to back on wearer’s left | [Side before](before-side.jpg) | [Side after](after-side.jpg) | Tilted upward to see between the sleeve and waistband |

## How to repeat the check

1. Open Fourthwall’s **All-Over Print Recycled Unisex Sweatshirt / Sublicolor 141**, template `pro_320` (Printful catalog 320, white M variant 9732). Start a separate Design session and select M alone. The source sheets are **5037 × 6600 pixels** from the archived July 2024 supplier package. The seed profile uses the same crossing heights as the earlier calibration and derives its new positions across each edge from the manufacturer guide. [Size selection from this run](size-m.jpg) · [Guide, revision and derivation](../README.md) · [Seed coordinates](../raster-bands/seed-profile.json)
2. Add the guide-seeded PNGs to **Front**, **Back** and **Left sleeve** at their default centered transform. Each read **33.58 × 44.00, Good / 150 DPI**. Leave the other sleeve blank for this diagnostic. Select Front and Layers, set editor zoom to 0%, use the centered split and enable the assembled 3D view. Toggling it off and on refreshes the artwork and restores the front pose. [Three original print files](../raster-bands/diagnostic/)
3. Capture the default front at **1440 × 900**. From that pose, drag on the model from **(1175, 535)** to **(1063, 480)** and capture the side. Match the outline to the saved originals before applying their measurement coordinates. Use the same framing after each artwork change. The four screenshots above preserve the full editor viewport.
4. For this seed, keep the front and back layers in place. Replace the left-sleeve layer with the corrected full sheet at the same transform. Within that file, only the amber band moves. Its source displacement is **36.24 px left and 16.93 px down** along the 1,000 px guide segment, toward the underarm. Its angle and width stay fixed. The pale line is a visual reference. On the upper sleeve it approaches the garment silhouette, so the quantitative armhole result applies to amber. [Corrected sleeve PNG](corrected-plus-40px/left_sleeve.png) · [Native sleeve layer](after-sleeve-layer.jpg) · [Art hashes and translation](corrected-plus-40px/manifest.json)
5. Repeat the two captures. Accept a crossing when it looks continuous and a residual difference is smaller than the reading uncertainty. Another size, garment or crossing needs its own visible check. For new artwork, use the [Sol design handoff](../../SOL.md) to extend the motif through the measured neighborhood.

## What the measurements support

The front/body and sleeve centers in the front view measured **448.20 / 446.30** before and **448.20 / 447.90** after, in screen y increasing downward. The earlier controlled sleeve shifts indicated about 0.047 screen px of motion for each source px along the local tangent. That estimate suggested a 40 px move. The new render moved the fitted sleeve center **1.60 screen px**. The reference came from a different stripe on this same garment and camera, so this conversion is local to the observed crossing. [Earlier native calibration](../../measurements/metrics.json)

The scorer finds the armhole from the independent color-coded garment, then extrapolates the amber centers to that boundary. All 12 combinations of four amber thresholds and three boundary positions gave a smaller absolute sleeve gap after the adjustment. The signed range was −3.60 to −0.80 px before and −1.30 to +0.85 px after. Those variations reuse the same two images. A subpixel residual has no reliable sign here. At the body, the fitted front and back centers were 523.45 and 522.78 in both captures. As a control on camera registration, every changed pixel in the front-view garment crop fell near the corrected sleeve stripe. [Paired measurements and screenshot hashes](measurements/accepted-capture.json) · [Independent boundary reference](../../evidence/coded-front-full.jpg)

The earlier local strip predicted the larger mismatch at the armhole. Its 10.5-row gap and the native 1.9-pixel gap have different scales. This run establishes digital alignment at two observed crossings with M selected. Physical cut position, grading and sewing variation remain unmeasured. The session ended in **Design** with no listing, publication, order or charge. [Local strip measurements](../raster-bands/registered-check.json)

## Reproduce the files locally

Run these commands from this folder with Python, Pillow and NumPy. The first command uses the existing Phase 2 strip renderer. The second remeasures the four original captures. The last builds the comparison from the captures whose hashes match the accepted measurements. [Workstation Python location](../../artwork/art-notes.md)

```powershell
python prepare_candidate.py --shift-px 40 --out ./replay-plus-40
python measure_native_offsets.py --before-arm before-front.jpg --after-arm after-front.jpg --before-body before-side.jpg --after-body after-side.jpg --result-name replay.json
python compare_previews.py
```

Use a fresh output directory when rendering artwork. A zero-shift replay reproduced the original guide-seeded sleeve pixel for pixel, and a +40 replay reproduced the uploaded correction byte for byte. The scorer also recovered the earlier deliberate body error of 21.57 px and the earlier initial armhole error of 9.10 px. [Zero-shift verification](zero-shift-verified/manifest.json) · [Historical measurements replay](measurements/historical-replay.json)
