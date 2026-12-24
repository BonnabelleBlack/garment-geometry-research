# Native preview seam samples (coordinate panels)

These are rough pixel-derived observations from the native 3D preview screenshots after loading the coordinate gradients. They support choosing source points for another native calibration run. They do **not** establish physical seam registration or manufacturing accuracy.

## Coordinate ramp decoding used

For body front, source colors are `(255u, 255v, 64)`. Assuming the 3D preview applies roughly common per-pixel brightness `L`, estimate `L=B/64`, then `u=R*64/(255B)`, `v=G*64/(255B)`.

The back encodes `(255v,64,255u)` and the sleeve encodes `(64,255v,255u)`. On the back use `u=B*64/(255G)` and `v=R*64/(255G)`. On the sleeve use `u=B*64/(255R)` and `v=G*64/(255R)`.

This common-light assumption is crude. JPEG quantization, model shading, display color conversion, edge blending and perspective affect the ratios. Values can exceed 1 before clipping or shift substantially; treat them as approximate locators.

## Body front/back side seam

Screenshot: `../evidence/coded-side-low-full.jpg`. Side seam is visible above the separately coded hem. The blended seam band lies near screen x=1188; yellow front surface is sampled at x=1184, red back surface at x=1192 (four pixels on either side of the band). Coordinates are `(u,v)` in each source panel.

| Screen y | Front sample (x, RGB) | Front (u,v) approx. | Back sample (x, RGB) | Back (u,v) approx. |
| ---: | --- | --- | --- | --- |
| 520 | (1184, 195,158,54) | (0.91, 0.74) | (1192, 152,53,34) | (0.16, 0.72) |
| 545 | (1184, 199,167,58) | (0.86, 0.72) | (1192, 162,56,30) | (0.13, 0.73) |
| 580 | (1184, 185,189,50) | (0.93, 0.95) | (1192, 193,53,30) | (0.14, 0.91) |

The color transition at x≈1188 spans several pixels. The y=580 samples decode near the separate waistband on the flat guide. The scored body crossing is higher, around y=524. The independent checks use fresh artwork and native screenshots.

## Front to wearer-left sleeve armhole

Screenshot: `../evidence/coded-front-full.jpg`, 3D front view. Wearer's left sleeve appears at viewer right. The boundary curves diagonally from roughly screen (1271,440) toward (1259,470). Samples are 2–7 screen pixels from the boundary, with more uncertainty around y=470 due shadowing and the narrow curved join.

| Screen y | Body sample (x, RGB) | Body (u,v) approx. | Left sleeve sample (x, RGB) | Sleeve (u,v) approx. |
| ---: | --- | --- | --- | --- |
| 440 | (1266, 192,58,49) | (0.98, 0.30) | (1275, 66,35,77) | (0.29, 0.13) |
| 450 | (1266, 178,65,57) | (0.78, 0.29) | (1272, 50,44,70) | (0.35, 0.22) |
| 470 | (1254, 180,82,47) | (0.96, 0.44) | (1263, 50,61,63) | (0.32, 0.31) |

The coordinates are coarse texture locators only. They are not evidence that sleeve-cap and armhole seam paths align when sewn. Use a clean artificial-offset and restoration check in the same native view before trusting a digital calibration.

## Interpretation boundary

These measurements sample the rendered vendor preview pixels and invert the known coordinate ramps using an approximate brightness correction. They establish that coded panels expose distinguishable spatial coordinates near visible preview transitions. They do not verify a local preview reconstruction, exact seam paths, ease/notch alignment, physical print-to-cut registration, or actual sewn result.
