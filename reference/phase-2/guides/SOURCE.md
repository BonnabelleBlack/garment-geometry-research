# Printful sweatshirt guide — source and handling notes

The later [original-template experiment](../template-study/README.md) retained the complete sweatshirt and hoodie ZIPs, including the original layered PSDs. It established a mechanical PNG silhouette extraction and verified two safe-area vectors in the sweatshirt PDF. The notes below describe the earlier, selective extraction used for the native calibration. [Archive and member hashes](../template-study/originals/manifest.json)

## Match

Printful's official product page identifies **All-Over Print Recycled Unisex Sweatshirt, product code #141**, with the “All-over synthetic” technique. Opening its File guidelines control in this experiment exposed the ZIP link below. Its four outer panel sheets apply across the offered size range. The archive provides an artwork layout without a separate pattern or measurements for a size-M garment.

## Official sources

- Product page: https://www.printful.com/custom/collections/bestsellers/all-over-print-recycled-unisex-sweatshirt
- Official ZIP (observed on the page's File guidelines interaction): https://printful.s3-accelerate.amazonaws.com/upload/guideline/AOP_Sweatshirt_guideline.zip
- ZIP SHA-256: `7839BE537FF5D7F5E8894BF90BEB9FDC37B9832E99621FCEC40F212BDA2BC71B`

## Preserved files

Kept the five relevant manufacturer PNG guides (front, back, left sleeve, right sleeve, label panel), the guide PDF, and the small logo template. Omitted all large PSDs and ZIP metadata files. PNG guide canvas dimensions are 5037 × 6600 px; the guide labels the print file size as 33.5 × 44 in (85.29 × 111.76 cm), at 150 dpi minimum. The 12 px width discrepancy from 33.5 × 150 is in the vendor files themselves; preserve the original pixels, and don't resize silently. Refer to `SHA256SUMS.txt` for the preserved PNG hashes.

## Geometry and orientation observations

- The files provide separate front, back, left sleeve and right sleeve canvases, each at identical 5037 × 6600 px dimensions. This is a panel artwork layout convention, not evidence that differently shaped sewing pieces share identical physical dimensions.
- The vendor PDF labels front/back sleeve safe print areas and includes a garment map identifying front/back side sections, sleeve sides, collars and bottom cuffs. It indicates that mirroring is the mode when a design should match at the side, and includes a “flip to mirror” vs. “don't flip” layout illustration. Follow the sewn piece orientation in the diagrams rather than assuming two sleeve canvases are identical or rotating the artwork by intuition.
- The black print-field silhouettes and dashed outlines in the PNGs are guide artwork/layers. Hide guide layers before exporting any print file, per the PNG instruction and PDF.
- The source does not provide a machine-readable seam path, numeric coordinates for those seam runs, sleeve-cap front/back notches, or an explicit left/right shoulder-side correspondence. Obtain those through measured image registration against vendor preview screenshots; do not infer exact placement from this guide alone.

## Explicit vendor limitation

The PDF warns that cut-and-sew placement varies and that it cannot guarantee a continuous graphic across front and back. The product page adds that white fabric can show at seams and folds. A physical sample would be needed to measure ink placement and sewing variation on an actual garment.

## Reproduction

Download only from the official URL above, verify the ZIP hash, and inspect before extraction. A Python standard-library extraction can whitelist the files used here:

```python
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

keep = {
    "allover_print_unisex_sweatshirt_front_template.png",
    "allover_print_unisex_sweatshirt_back_template.png",
    "allover_print_unisex_sweatshirt_left_sleeve_template.png",
    "allover_print_unisex_sweatshirt_right_sleeve_template.png",
    "allover_print_unisex_sweatshirt_label_panel_template.png",
    "logo_template.png",
    "Sweatshirt_GUIDELINE.pdf",
}
with ZipFile("AOP_Sweatshirt_guideline.zip") as z:
    for name in keep:
        p = PurePosixPath(name)
        if p.is_absolute() or ".." in p.parts or name not in z.namelist():
            raise ValueError(f"unexpected archive member: {name}")
        Path("guides", p.name).write_bytes(z.read(name))
```
