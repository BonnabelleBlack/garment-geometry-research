# Soundings procedural art workflow

## Regenerate

Run the bundled Python runtime with Pillow (already present; no installation):

```powershell
& 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt\dependencies\python\python.exe' experiments/merch-factory/phase-2/scripts/make-garment.py
```

Default exports are four full-canvas PNGs and a compact contact sheet in `artwork/soundings-final/`. Edit `soundings-profile.json` to change the palette or course points; points use normalized `[x,y]` coordinates, from top-left `[0,0]` to bottom-right `[1,1]`. Course paths are rendered in JSON order, after the chart details.

`exports/` contains earlier study files. The four files used for the final native screenshots are in [soundings-final/](soundings-final/).

Use `--width N --height N` for a lower-resolution preview or small generation check. `--profile PATH` and `--out-dir PATH` select alternate inputs/outputs. The canvas export defaults to 5037×6600 px at 150 DPI, matching the supplied guide-file pixel frame. The native designer is the authority for its actual print region.

## Design and calibration status

“Soundings” is an original night-sea bathymetry design: deep tidal ink, broad two-tone shelves, pale aqua and olive contour lines, parchment details, and an amber diagnostic course. The front has a large central sonar/beacon mark in the ROI; the back, wearer-left sleeve, and wearer-right sleeve use distinct but related chart features. Region identity appears on the contact sheet instead of in the garment art.

The lower-body course passes the sampled native M preview anchors: front `[u=.885,v=.7075]` and back `[u=.145,v=.7075]`. The wearer-left arm course passes front `[u=.880,v=.28344]` and sleeve `[u=.31754,v=.17737]`; the sleeve point was refined by a held-out preview sample. The profile stores normalized points and a 150 px amber stroke so later experiments can change position and width cheaply.

These values establish digital preview placement only. They do not claim a stitch-line match or manufacturing tolerance. Printful's guide warns that exact placement or seam alignment cannot be guaranteed, so even a visually clean preview join remains a manufacturing assumption.
