# Printful and Fourthwall product compatibility check

This file preserves the anonymous run. The [authenticated comparison](README.md#authenticated-results) subsequently verified print dimensions, DPI and template positions and reproduced the native sweatshirt front board.

The [downloadable template follow-up](../template-study/README.md) later retained both complete product archives. The separate inside-label link on both product pages resolves the label-frame question below. Its PNG and PSD measure 375 × 150 px. This documents the supplier’s file without establishing native Fourthwall label availability.

Checked: 2026-11-30 UTC. This is a read-only public GET experiment. It used no credentials, cookies, store ID, order/mockup task, private Fourthwall session, or write request. The stdlib-only reproducible checker is `compatibility.py`; compact responses are in `compatibility.json`.

## Exact catalog identities

| Garment | Fourthwall template ID | Printful public API product ID | Printful page code | Printful M variant ID | Printful placements |
|---|---|---:|---:|---:|---|
| All-Over Print Recycled Unisex Sweatshirt | `pro_320` | **320** | #141 | **9732** | front, back, left/right sleeve, label panel, inside label |
| All-Over Print Recycled Unisex Hoodie | `pro_d0e6b02bd9c940cc95` | **388** | #140 | **10871** | front, back, left/right sleeve, pocket, hood, label panel, inside label |

Exact title filtering of one documented anonymous `GET /products` catalog response found Printful IDs 320 and 388. Direct detail reads returned the matching records. Printful product-code suffixes #141 and #140 are **not** API IDs: API ID 140 is a Flexfit cap, ID 141 is 404, and ID 257 is a separate All-Over Print men's T-shirt. Fourthwall `pro_320` numerically coincides with Printful ID 320, but this is not proof of a general identifier mapping. Fourthwall's hoodie `pro_...` ID and Printful's 388 are separate namespaces.

The official Fourthwall product-template GETs both returned HTTP 200 and matching Sublicolor names. The hoodie template lists eight regions: back, front, hood, inside label, label panel, pocket, left sleeve, right sleeve. Its API payload reports each customizable area's nominal dimensions as 900×900 px at 300 dpi (3×3 in); these are **not** the all-over-print artwork upload canvases. Neither template response exposed size-variant fields or an M variant ID. The native designer evidence is separate: the sweatshirt accepted a 5037×6600 canvas, while the operator's hoodie check found 40×40 in / 6000×6000 px / 150 DPI Good on all six outer print regions in M. The labels remain separate placements.

## Official guide files and canvas comparison

The official Printful sweatshirt File Guidelines ZIP was downloaded from the public product-page control and its relevant PNG guides were retained under `../guides/`. Front, back, and both sleeve PNGs are each **5037×6600 px**; these exactly match the Fourthwall sweatshirt upload canvas. The guide PDF states a nominal 33.5×44 in at 150 dpi minimum. This is strong evidence of compatible digital canvas dimensions. It does not by itself confirm a direct Printful API `printfiles` mapping to the Fourthwall product.

The official hoodie guide link, observed on the exact Printful product page, is [AOP_Hoodie_customer_template.zip](https://printful.s3-accelerate.amazonaws.com/upload/guideline/AOP_Hoodie_customer_template.zip). It is a 27,234,763-byte ZIP (Last-Modified 2024-01-18, ETag `8e3de8f9189b909d6626df539931174a`). Because the ZIP is comparatively large, the experiment did not retain or download the full archive. The script uses byte-range requests for the ZIP directory and just enough compressed bytes to inspect PNG IHDR headers. Seven applicable PNGs were identified and every one is **6000×6000 px**: back, front, front-pocket, label-panel, hood, left sleeve, and right sleeve. Thus the published hoodie guide canvases match the 6000×6000 pixel canvas accepted by the native Fourthwall hoodie for all six outer regions. The ZIP has no separate `label_inside` PNG even though both product APIs expose that placement. Its inside-label artwork canvas therefore remains undocumented by this guide result.

These matches establish a digital preview/file-size correspondence. They do not verify garment measurements, material behavior, production tolerances, or physical seam alignment. Printful product detail `dimensions` is null for both products, and actual API `printfiles` geometry was not anonymously available.

## Anonymous API access results

- Printful `GET https://api.printful.com/products` returned **200** and 591 catalog records. The script filters locally for the two exact names; it does not save the full catalog or crawl product IDs.
- Printful `GET /products/320` and `/products/388` returned **200**, including technique `CUT-SEW` (display: All-over synthetic), placements, variant counts, and the M variant IDs above. `dimensions` was null.
- Printful `GET /products/140` returned **200** for Flexfit 6277 cap; `/products/141` returned **404**; `/products/257` returned the distinct All-Over Print men's crew-neck T-shirt.
- Both official Fourthwall `GET /open-api/v1.0/product-templates/{id}` URLs returned **200** without credentials. See the compact product names, IDs, regions and reported dimensions in `compatibility.json`.
- For each exact Printful product, documented v1 `GET /mockup-generator/printfiles/{id}?technique=CUT-SEW` and `/mockup-generator/templates/{id}?technique=CUT-SEW` returned **401 Unauthorized**. Documented v2 `GET /v2/catalog-products/{id}` and `/mockup-templates` returned **401**, requiring OAuth. These calls returned no printfile/template pixel dimensions.

Parameter spellings differ across docs: v1 printfiles/layout templates use `technique=CUT-SEW`; v2 catalog-list filtering uses `techniques=cut-sew`. The v2 mockup-templates documentation does not list a technique filter, so none was added.

## Sources

- [Printful v1 API documentation](https://developers.printful.com/docs/) — catalog/product reads and OAuth-protected file/template endpoints.
- [Printful v2 API documentation](https://developers.printful.com/docs/v2-beta/) — catalog-product and mockup-template endpoints.
- [Printful sweatshirt page, productId 320](https://www.printful.com/custom/mens/sweatshirts/all-over-print-recycled-unisex-sweatshirt?productId=320) — exact title, technique, code #141 and File Guidelines control.
- [Printful hoodie page, productId 388](https://www.printful.com/custom/mens/hoodies/all-over-print-recycled-unisex-hoodie?productId=388) — exact title, technique, code #140 and File Guidelines control.
- [Fourthwall sweatshirt template](https://api.fourthwall.com/open-api/v1.0/product-templates/pro_320) and [Fourthwall hoodie template](https://api.fourthwall.com/open-api/v1.0/product-templates/pro_d0e6b02bd9c940cc95) — public template payloads checked on 2026-11-30.
- Retained sweatshirt guide provenance and checksums: `../guides/SOURCE.md` and `../guides/SHA256SUMS.txt`.

## Reproduction

Run `python compatibility.py` from this directory (Python standard library only). It repeats the public catalog and exact detail GETs, the limited ID controls, documented endpoint status probes, two Fourthwall template reads, and hoodie ZIP HTTP range inspection. It does not retain the hoodie ZIP or full Printful catalog. Network observations can change over time; check the timestamp in the resulting JSON.
