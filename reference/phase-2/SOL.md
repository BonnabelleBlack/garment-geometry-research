# Making a new design for the 141 sweatshirt

Use this profile for **Fourthwall Sublicolor 141, size M selected**. Start with the new brief and four empty **5037 × 6600** sRGB artboards. The profile supplies coordinates and a way to inspect two specific joins. The artwork, lettering, palette and subjects can all be new. Keep the original proof files available as controls. [Product profile](calibration.json) · [Accepted native views](README.md)

1. **Compose the four regions.** Put the focal illustration and lettering inside the dashed safe area on the correct supplier guide. Extend background color and texture to all four edges of each file. Include the separate collar and waistband pieces on each body sheet and the separate cuff on each sleeve sheet. Source coordinate zero is the upper-left of the whole PNG. The wearer’s left sleeve has its front on the left of its flat sheet. The right sleeve has its front on the right. Keep guides on a nonprinting layer. [Vendor sheets](guides/) · [Original editable example](artwork/soundings-profile.json)
2. **Carry a motif across a measured join.** Print the five source points for each side with the command below. They trace the same short crossing through the body side or the left armhole. Use the middle point as the meeting point, follow the adjacent points for direction, extend the motif across the estimated boundary and then blend into the panel composition. The demonstrated centers are front `(.885, .7075)` to back `(.145, .7075)` at the body, and front `(.880, .28344)` to left sleeve `(.31754, .17737)` at the arm. A wide ribbon survives more uncertainty than small lettering. Elsewhere, use related colors and panel-specific motifs unless another join has been calibrated.
3. **Review the actual exports locally.** Name the four final PNGs consistently using `front`, `back`, `left_sleeve` and `right_sleeve`. Inspect the two unwrapped strip images exported below. Their vertical centers divide the two panels. Check the crossing’s height, width and direction. A flat strip that looks continuous establishes that the files encode the intended design. The independent check is step 5.
4. **Apply all four files in the native Design step.** Open the recycled *sweatshirt*, choose M only and select the matching placement before each upload. The correct untouched full-sheet transform reads **33.58 × 44.00**, **Good / 150 DPI**, with 0° rotation. Keep the default center. For a replacement, remove that experiment layer and add the new, complete sheet. If the transform or outline differs from the saved reference, check the product, placement and source frame before adjusting the illustration. Wait for the correct filename and readout.
5. **Check the two joins on the assembled garment.** In the desktop editor select Front, open Layers, use 0% editor zoom and the centered split, and toggle 3D view off/on after changing multiple regions. This both refreshes the other panels and resets the pose. The left armhole is at viewer right in the default front view. For the side join, rotate toward the wearer’s left and tilt up from below until the front and back are visible between sleeve and waistband. At the 1440 × 900 reference size, dragging from (1175,535) to (1063,480) recreates that pose. Confirm the pose by comparing the outline to the coordinate capture. Save both native screenshots. [Front pose](evidence/coded-front-full.jpg) · [Body-side pose](evidence/coded-side-low-full.jpg)
6. **Correct an observable mismatch.** Measure the two crossing centers at the visible boundary, in the same pose, relative to the visible stroke width. Widen a stroke if its apparent displacement approaches the 1–2 screen pixel reading uncertainty. For the side join, move only the back section of the course. For the armhole, change the sleeve’s along-edge position first, then its local direction if needed. Regenerate that one file and recheck the native view. This proof reached its stopping point in the Design step. Keeping a Fourthwall item Hidden would make it purchasable by direct link. [Visibility definitions](https://help.fourthwall.com/create-and-sell-products/how-to-guides/hide-archive-and-restore-products)

## Local commands

For a new position, identify the piece and its orientation from the extracted outlines. The sweatshirt PDF supplies editable front and left-sleeve safe areas. Extend a broad crossing through the space between the safe line and the outer silhouette. At the tested armhole the guide midpoint left the amber stripe 1.9 native screen pixels high. A 40-source-pixel move toward the front underarm reduced the measured gap to 0.3 native pixels. Apply that correction once if starting from this exact guide seed. The accepted Soundings profile already contains its own calibration. [Extracted outlines](template-study/silhouettes/README.md) · [PDF curves](template-study/pdf-paths/README.md) · [Guide-seeded files, native views and correction](template-study/native-seed/README.md)

Run these from this Phase 2 folder with Python and Pillow. On the workstation, use the bundled Pillow-enabled Python listed in the [art notes](artwork/art-notes.md) if the default interpreter lacks Pillow.

```powershell
python scripts/seam-strips.py points
python scripts/seam-strips.py unwrap --source artwork/soundings-final --pattern 'soundings-{panel}.png' --out previews/soundings-strips
```

The first command gives normalized paths at the tested crossing positions. `--at 0.6 --depth 400` gives a nearby position along the short measured segment and a 400-source-pixel extension on either side. A new position remains a prediction until checked on the garment. In the second command substitute the new art directory, naming pattern and output directory. [Example body strip](previews/soundings-strips/body-side-unwrapped.png) · [Example arm strip](previews/soundings-strips/left-armhole-unwrapped.png)

For a quick **flat placement check**, use the cached Printful front and left-sleeve guides. Run the following from the Phase 2 folder in PowerShell. Replace the two example PNGs with the corresponding files for the new design and choose a fresh output directory. The boards show where details land relative to the safe area, the collar, the waistband and the cuff. In this proof, landmarks on the front and visible upper sleeve landed within about one screen pixel of their native positions. This step works offline. [Flat reference and measured comparisons](printful-api/flat-preview/README.md)

```powershell
$front = (Resolve-Path 'artwork/soundings-final/soundings-front.png').Path
$sleeve = (Resolve-Path 'artwork/soundings-final/soundings-left_sleeve.png').Path
.\printful-api\flat-preview\render_product320_flat.ps1 -PreviewOnly `
  -FrontArtwork $front -LeftSleeveArtwork $sleeve `
  -OutputDirectory (Join-Path $PWD 'previews/new-flat-check')
```

To use the fast chest check, run the following from `local-preview`. Give the renderer the path to the new front PNG relative to that directory. The affine output is the preferred approximate chest view from this test. The transparent image covers 97 × 145 pixels in the registered pose. Other pixels in a composite are the calibration garment.

```powershell
.\render_front_preview.ps1 -Artwork '..\artwork\soundings-final\soundings-front.png' -OutputStem new-front-check
```

## Reproducing the proof

```powershell
python scripts/make-probe.py --width 880 --height 1120 --output-dir probes
python local-preview/generate_coordinate_front.py
python measurements/generate_coordinate_panels.py
python scripts/seam-strips.py render
python scripts/seam-strips.py render --fault body-side
python scripts/seam-strips.py render --fault left-armhole
python scripts/seam-strips.py render --trial
python scripts/seam-strips.py render --refined
python scripts/make-garment.py
python scripts/seam-strips.py unwrap --out previews/calibration-strips
.\measurements\measure_seams.ps1
python scripts/present-proof.py
```

The measurement script searches for these specific amber fixtures in the saved screenshots. A new motif or different palette requires choosing an appropriate identifiable stroke and matching its color in both images. Revisit the supplier guide, panel handedness and calibration if the product, guide revision, transform or pose changes. The profile’s seam measurements do not transfer to the 140 hoodie.

## Saving the garment mockups

Within Fourthwall’s **Design** step, open the embedded **Preview** tab, choose a stitch color if prompted, select a thumbnail and use **Download mockup**. The Night Conservatory run returned six transparent 800 × 800 PNGs. Its front and three-quarter mockups showed a break in the copper vine at a shoulder fold. Record any visible difference and keep the rotatable front and low-side views from step 5 for the actual seam measurements. [Original mockups and the two measured poses](garments/night-conservatory/README.md)
