# Manufacturer Reference Library (v0.1)

**Status: partial acquisition; catalog index complete for the API snapshot, guideline discovery incomplete.** Shared Creator OS reference data, not a brand or calibration profile. Phase 2 originals and experiments are read-only inputs. No generated mockups, images, physical patterns, geometry extraction, or shop writes.

## Files and contract

- `acquire.py`: standard-library Python 3.11+ runner (uses hashlib.file_digest). Reads public Printful catalog; optional authenticated read-only metadata; paginated public Fourthwall catalog; five-product HTML probe; approved guideline links; atomic JSON checkpoints per endpoint; content-addressed originals.
- `bulk_catalog.py`: supplements catalog with official eight-region Printful variant export and category labels. Title associations remain candidates unless variant ID was confirmed by a product detail.
- `approved-links.json`: explicitly observed product-specific File guidelines links, with source and evidence. Add records only after verifying the live official product identity and its visible guideline Download control; do not guess CDN names or enumerate buckets.
- `library/catalog.json` and `catalog.csv`: master product index, including unmatched products; each row links to the product folder and assets registry. `variant-export.json` and `variant-export.csv` hold unique variants and regional observations. Physical dimensions in export are product dimensions, NOT artwork canvas dimensions.
- `library/Printful/products/<category-id>/<api-id>-<title>/`: product index, raw detailed metadata where available, and historical Phase 2 metadata explicitly marked as historical. Category labels are in the index and `printful-categories.json`.
- `library/Printful/originals/<hash-prefix>/<sha256>.<ext>`: original unmodified packages and files, referenced from product records. ZIP contents are inventoried but not extracted; originals preserve all contained formats. Identical bytes share an asset path in the library. Phase 2 source copies remain intact outside the library.
- `library/assets.json`: URL, product associations, download status, revision history, hashes, byte counts, ETag/Last-Modified, archive member metadata.
- `library/page-probes/`: observed static links (or no static links), NOT proof no guidelines exist.
- `library/report.json`, `last-run-errors.json`, `acquisition-errors.jsonl` when errors occur: actual counts and failure history. Missing guideline and placement data are tracked in product indexes.
- `library/fourthwall-catalog.json`, `printful-catalog-source.json`, `printful-variant-export.zip`: provider snapshots. No actual catalog product photographs downloaded.

## Operate (PowerShell from this directory)

```powershell
python acquire.py --scope pilot --probe-pages --fourthwall --links approved-links.json
python bulk_catalog.py
```

For full product-detail and authenticated metadata acquisition after access is established:

```powershell
# PRINTFUL_ACCESS_TOKEN must be available to the process; optional PRINTFUL_STORE_ID.
# Configure credentials outside this repository, with read-only scopes if possible.
python acquire.py --scope all --fourthwall --links approved-links.json
python bulk_catalog.py
```

Alternatively use `--token-file <external-file>` for a single-line token stored outside the project. Never include tokens in code, command line arguments, exports or chat. Existing completed endpoint files are skipped on normal runs. `--limit N` bounds the selected product subset for testing; use no limit to resume the rest. Single writer only. `--root <path>` selects an independent output library; Phase 2 seeds are optional if their manifest is not present. Stop safely and rerun the same command; interrupted asset transfers are restarted, not byte-range resumed. A failed page is logged rather than bypassed.

Refresh catalog and known guideline revisions without rescan of all product details:

```powershell
python acquire.py --scope catalog --refresh --fourthwall --links approved-links.json
python bulk_catalog.py --refresh
```

Use `--scope all --refresh` only if you explicitly want to re-read all product endpoints. Changed bytes are stored under a new SHA-256 while old originals are retained. Conditional GET reduces unchanged transfers when ETags/Last-Modified are supplied. Source URLs and filenames may change; manually verify newly observed links and add them to approved-links.json. A normal catalog refresh regenerates master indices; always rerun bulk_catalog.py afterward.

## Permissions and rate policy

- Official API: https://developers.printful.com/docs/ and https://developers.printful.com/docs/v2-beta/
- Public /products, /products/{id}, /categories; authenticated /v2/catalog-products/{id}/catalog-variants, mockup-templates and mockup-styles. V2 routes need an available token; their live acquisition has not yet been exercised by this new runner. Existing Phase 2 authenticated snapshots were reused as historical records only.
- Public requests paced at >=2.2s per Printful API request (30/min documented public limit); authenticated requests >=0.65s, slower when indicated by headers; 429 and selected transient server errors retried with wait. Never evade rate limits or access blocks. Do not use the legacy mockup generator POST routes.
- Variant export: https://www.printful.com/custom-products/export (official link from https://help.printful.com/hc/en-us/articles/50263594032401-Can-I-download-a-list-of-all-Printful-products). Bulk file has no explicit product ID; associations are candidate name matches except where verified by product API.
- Fourthwall public pagination: https://api.fourthwall.com/open-api/v1.0/product-templates/page/1 ; schema https://docs.fourthwall.com/openapi/platform.json. Verified matches come from Phase 2 native evidence, not matching numeric IDs; probable means unique normalized title or model candidate, not a verified supplier relationship.
- Guidelines: public product page File guidelines UI, then the exact observed downloadable URL. Static HTML did not expose guideline anchors for the five pilot pages. Do not automate undocumented internal endpoints or mass mirror digital items without establishing permission. Printful's digital assets are subject to its terms, and should only be used for the relevant permitted Printful products; no public redistribution. https://www.printful.com/policies/download/terms-of-service
- Original assets remain separate from any future geometry, calibration or creative work; do not modify the content-addressed store. No store, purchase, publish or render operations.

## Open gaps and next steps

1. Establish access to the configured token in the local runner environment; do not send it to an agent in chat. Then test authenticated v2 metadata on the same five product IDs before a full detail scan. Confirm pagination, placement dimensions, DPI, and technique coverage. Some metadata fields may be unavailable.
2. Obtain permission for systematic guideline discovery, or get an official bulk source from Printful support. Use the normal visible File guidelines control for individually needed items; static HTML is insufficient. Add exact observed links with evidence to approved-links.json. Do not claim complete template acquisition simply because product/variant catalog is complete.
3. Review probable Fourthwall matches with exact supplier, model, technique, size and placement evidence. Unmatched means no unique candidate under the implemented name heuristic; it is not proof the product is absent.
4. Audit the 33 product records without a candidate in the regional variant export and 173 unassociated export variants using API product-detail records; never promote title matches automatically. Printful API coverage can differ from storefront availability.
5. Run a full detailed acquisition within documented limits when access and pilot results permit. Catalog IDs, manufacturer code and Fourthwall ID are independent; don't infer any missing codes. Some products have no downloadable package.

## Verified run, 2026-12-01 local / 2026-12-02 UTC

- 591 API product records, 109 distinct primary category IDs, all 591 category names resolved. Master CSV and per-product index each contain 591 records.
- Public API detail pilot: sweatshirt 320 (11 variants), mug 19 (3), flag 490 (1), clear iPhone case 181 (33), mouse pad 518 (1). All five detail responses succeeded. None of the five HTML probes exposed static guideline links; only the sweatshirt already had its template. The other four guideline acquisitions remain blocked on link discovery.
- Official bulk export: 23,150 regional rows, 13,040 unique IDs, 47 API-confirmed associations, 12,820 title candidates, 173 unmatched. 558 catalog products received associations. Regional export does not substitute for full authenticated print-area data.
- Fourthwall: 645 of 645 products retrieved, 2 verified / 142 probable / 447 unmatched Printful matches.
- Three Phase 2 source archives were hash-verified and imported; one fresh 257 crew-neck guideline ZIP was acquired using the previously observed official link. Four unique files, 42,713,421 original bytes, three products with one or more guideline assets. 588 product guidelines unresolved. All four conditional refreshes returned 304; all four original SHA-256 hashes verified, no new revisions or duplicate assets created.
- Historical authenticated metadata preserved for 320 and 388. No fresh authenticated v2 metadata: PRINTFUL_ACCESS_TOKEN was absent from the local process/user/machine environments. Full detail/metadata scan not run because complete template discovery and authenticated pilot did not pass. Zero HTTP acquisition failures during final catalog refresh does not mean zero missing data.
- Total library footprint at final verification: 77,083,002 bytes (about 77.1 MB), including catalog/variant indices and original files. No catalog photographs or generated mockups downloaded.

## Authenticated pilot follow-up

The user supplied an existing external token-file path. The runner read it locally without displaying or copying the secret. All five pilot products successfully acquired v2-product, v2-variants, mockup-templates and mockup-styles metadata (20 successful endpoint results, zero logged errors). Fresh v2 metadata now covers five products. Full authenticated catalog scan and systematic official guideline discovery remain outstanding. Use --token-file with the user-authorized external file; do not embed credentials in the project.

## File guidelines collector

`collect_guidelines.py` opens reviewed public product pages in Edge using the project-local Playwright environment (`.collector-venv`). It waits for the normal page controls and cookie dialog, opens File guidelines, reads visible table cells including row/column spans, records catalog technique and exact download hrefs, and merges eligible URLs into `approved-links.json`. Raw evidence and run report are in `library/guideline-discovery/`. Known successful captures are skipped unless `--refresh` is given. Product title matching is an identity check, not proof of a supplier match. For multi-technique products, controls are attempted and unresolved techniques logged; this behavior is not yet live-validated. Links outside the existing trusted guideline paths are not auto-approved. No undocumented private endpoint requests, hidden data extraction, or access-control bypass. Stop on HTTP 401/403/429. Default run is limited to the five pilot pages. A larger reviewed URL map requires documented permission, supplied via `--permission-file`; this flag does not itself confer permission. No bulk crawl performed. Printful digital items are for use in connection with Printful products only.

Setup if needed: `python -m venv .collector-venv`, then `.\.collector-venv\Scripts\python.exe -m pip install playwright==1.65.3`. Uses installed Microsoft Edge, no separate Chromium download.

Run: `.\.collector-venv\Scripts\python.exe collect_guidelines.py` (add `--refresh` to recapture). Follow with `python acquire.py --scope catalog --links approved-links.json` and `python bulk_catalog.py` to acquire the approved assets and regenerate the indexes. No API token required for this public guideline collection.

## Broad first pass (2026-12-01)
User authorized collection of all currently mapped products, deferring missing page associations and alternate techniques. `python -u run_first_pass.py` visits each mapped product once, using batches of eight, then downloads approved URLs and rebuilds JSON/CSV indices after each batch. Uses `candidate-page-map.json` (499 candidates of 591 catalog records), checks page identity, does not retry unresolved pages in this pass, and records status in `library/first-pass-status.json` and per-product discovery JSON. A run log is saved at `library/first-pass-run.log` when launched via PowerShell Tee-Object. Single writer: do not start a second copy concurrently. Stops on access restrictions or low disk (5 GiB reserve; temporary copies and indexing can briefly consume additional disk). Resume using the same command after reviewing any stop reason. First-pass runner does not execute a full authenticated metadata scan; it associates existing API/catalog/variant evidence and collected guideline rows. Missing manufacturer codes remain unknown. The full alternate-technique and unmapped product passes are separate. At launch: 13 mapped products attempted, 10 unique archives across 10 products, 291,347,197 bytes of originals. Full-run completion not yet verified.
