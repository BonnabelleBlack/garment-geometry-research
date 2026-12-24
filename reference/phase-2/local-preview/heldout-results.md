# Fixed-pose front preview result

## Frozen test

The local prediction was rendered from `artwork/soundings-final/soundings-front.png` before the held-out native preview was opened. Artwork SHA-256 is `cf964ab2e2e8ae730b26ea20f9475ee02c5eee367bb5a3696b544a657e4d1f61`. The held-out screenshot is `../evidence/soundings-front-full.jpg`, SHA-256 `46b97616ecc1c62ed04f078bc7896a6e952b82b49b28421954d52f81882b0789`.

The fixed front-facing viewport is 1440×900. Scoring uses only x=1126–1222 and y=438–582 inclusive, which contains 14,065 central chest pixels. The comparison figure shows that crop enlarged 4× with nearest-neighbor display so pixel differences remain visible.

| Preview prediction | RGB MAE / 255 | RGB RMSE | Amber beacon center error |
|---|---:|---:|---:|
| Frozen bilinear coordinate-map prediction | 21.49 | 43.00 | 1.11 screen px |
| Affine map with the same light correction | 19.79 | 40.42 | 0.71 screen px |
| Least-squares quadratic map, explored after the holdout | 21.38 | 43.03 | 0.72 screen px |
| Frozen coordinate map with 8×8 area sampling, explored after the holdout | 20.68 | 38.45 | 0.98 screen px |

The preregistered coordinate-map prediction fails its rule. It had to improve on affine MAE by at least 10% and 2 RGB levels. Its MAE is 8.58% higher than the affine baseline. The quadratic fit did not help. Area sampling reduced the coordinate-map prediction's RMSE and removed much of its visible speckling, but its MAE remains 4.52% higher than affine.

The amber beacon center was measured as a red-excess centroid inside a fixed 8×9 pixel window. Native center is approximately (1175.50, 514.68), the frozen map predicts (1175.63, 515.78), and the affine baseline predicts (1176.21, 514.60). These differences are around one screen pixel. The beacon is only a handful of screenshot pixels across, so the centroid cannot establish finer accuracy or validate any physical garment position.

## What the failure shows

The calibrated chest crop spans roughly 2,170×2,720 source pixels, reduced to 97×145 viewport pixels. The diagnostic PNG encodes each source axis in only 256 channel values, and the capture is JPEG. The conversion also assumes neutral light multiplication in linear sRGB. Those channel, compression, and lighting errors create coordinate noise. Direct point sampling then aliases the design's fine lines. Bilinear interpolation across four-pixel map samples did not suppress that noise enough. Eight-by-eight area sampling improved image filtering, but not the underlying coordinate map. The simpler affine fit did better for this design and pose.

Treat the learned map as a pose-bound visual preview aid with about one-pixel beacon-center agreement in this single capture. Do not use its apparent center agreement as evidence that general artwork edges, other garment regions, another pose, another size, or physical stitching will align. The result covers only the declared front chest crop.

## Reproduce

Run from this directory in Windows PowerShell. The renderer uses the existing .NET `System.Drawing` library and needs no package installation.

```powershell
.\render_front_preview.ps1 `
  -Artwork ..\artwork\soundings-final\soundings-front.png `
  -OutputStem trial

.\score_front_preview.ps1 `
  -ActualScreenshot ..\evidence\soundings-front-full.jpg `
  -OutputStem soundings-final-pre-holdout
```

The renderer accepts a new front PNG only at 5037×6600 and reuses the fixed map and lighting calibration. It writes transparent prediction PNGs for the sampled map, affine baseline, quadratic fit, and area-filtered map, plus a composite over the calibration screenshot and a manifest with input hashes and run time. The saved pre-holdout prediction took 0.876 seconds to render. The later area-filtered diagnostic took under 2 seconds. Scoring and figure generation took about 3 seconds. `score_front_preview.ps1` writes `heldout-front-score.txt` and `heldout-front-comparison.png`.
