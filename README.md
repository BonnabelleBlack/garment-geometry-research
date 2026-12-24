# Creator OS — garment geometry research handoff

This is the standalone, private research workspace for onboarding Fourthwall apparel, starting with Printful-fulfilled all-over-print products. It is not the full Merch Studio source tree.

## Start here
1. Read [CLAUDE.md](CLAUDE.md) and [research brief](RESEARCH-BRIEF.md).
2. Read [Phase 2 proof](reference/phase-2/README.md), [template geometry investigation](reference/phase-2/template-study/README.md), [Printful API results](reference/phase-2/printful-api/README.md) and [existing design handoff](reference/phase-2/SOL.md).
3. Use [priority queue](catalog/priority-queue.csv), then the complete historical [Fourthwall catalog snapshot](catalog/fourthwall-products.json), [Printful catalog](catalog/printful-products.json) and [guideline archive index](catalog/guideline-archive-index.json).
4. Resume from [STATUS.md](STATUS.md). Record each new claim with evidence and source URL; commit progress in small batches.

## What is and isn't included
The source collection contained 591 Printful products, 645 Fourthwall products, 361 products with guideline downloads, 343 unique archived assets, and 1.77 GB of original assets (2026-12-02 historical snapshot). This handoff includes product-level indexes, public download URLs, archive hashes/member metadata, sanitized API observations, extracted geometry, scripts and calibration data. It deliberately does not redistribute supplier template binaries or UI screenshots, account credentials, private tokens, raw shop data, or unrelated projects. Original reference docs retain some links to absent binary assets. Retrieve official templates yourself only as authorized for Printful product design and verify hashes. Scripts may refer to original local dependencies or omitted assets; read before running and adapt only as needed.

No production patterns or exact UV maps have been established. Do not confuse sampled silhouettes, safe areas, flat editor rectangles or preview-seam observations with true manufacturing cut/stitch geometry. Catalog data and links may be stale; recheck identity and availability.
