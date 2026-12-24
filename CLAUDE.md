# Assignment: complete garment geometry research

You are the research owner for the Creator OS Merch Studio's product-onboarding work. We want coordinated artwork across front, back, sleeves, pocket, hood, collars, cuffs and other printable regions for every relevant Fourthwall apparel product, especially all-over-print. The goal is reusable, mechanical product profiles; expensive AI manual calibration must be a last resort.

## Mandatory reading
README.md, RESEARCH-BRIEF.md, STATUS.md, catalog/priority-queue.csv, reference/phase-2/README.md, reference/phase-2/template-study/README.md, reference/phase-2/printful-api/README.md, reference/phase-2/SOL.md. Existing evidence outranks assumptions. The file snapshots are historic, not current live truth.

## Work order
1. Audit the catalogs and build/maintain a complete inventory of relevant Fourthwall garment IDs, product names, manufacturer codes and fulfillment providers. Prioritize AOP hoodies/sweatshirts, tees/crop tops, jerseys, tank tops, leggings/joggers/shorts, dresses and swimwear; include ordinary multi-placement apparel with appropriate simpler profiles. Do not assume a display name matches a Printful model. Verify every crosswalk and preserve uncertainty.
2. For each garment family, search for authorized exact production geometry first. Check manufacturer design guides, technical catalogs, DXF/AAMA/ASTM, SVG/PDF vector paths, pattern revisions, stitch paths, registration notches, allowances, grading, fabric/stretch, UV/meshes and mockup mapping. Inspect actual downloadable/documented assets, not only search snippets.
3. Identify shared constructions and deduplicated archives; reuse only if confirmed, not merely same fabric/dimensions. Keep supplier/factory/revision/size distinct.
4. Mechanically derive safe-area curves, printable masks, piece silhouettes, orientations and flat canvas transforms from official templates when production geometry is unavailable. Document quality and units, distinguish cut/stitch from safe lines and artwork bounds. Use existing extraction logic as reference. Validate by inspection, hashes and repeatable checks.
5. For missing seam correspondences, list the minimal native experiment or supplier request needed. Do not fabricate profile values or claim generic CAD patterns are exact. Do not implement a new system or run extensive calibration experiments in this research phase. Propose a bounded pilot separately.
6. Keep a results ledger in research-output/ using the documented schema. If a task cannot proceed without account access or physical validation, mark blocked, specify the exact input required, and move to the next independent task.
7. At the end of every session, update STATUS.md with progress, counts by status, exact next actions and blockers; commit changes with a descriptive message. Do not overwrite previous evidence. Keep source citations as direct URLs with retrieval dates and notes. Do not push secrets or restricted vendor originals.

## Boundaries
No purchasing, product publication, shop writes, credentials in Git, proprietary asset extraction from undocumented/internal endpoints, bypassing controls, or unapproved redistribution. Use authorized publicly obtainable documents and official APIs. No new dependencies or software builds in research phase. Prefer documented, repeatable processes and batches. Research public links/metadata; if a legitimate API needs credentials, request minimal authorized access from Bonnie rather than borrowing account credentials or inventing them. Do not send manufacturer inquiries without approval; draft them. Use GitHub for durable research notes, not a huge binary archive.

## Completion
An inventory is complete when every in-scope Fourthwall garment is represented or explicitly excluded with rationale. A product profile is complete at a stated evidence level, not because every field is filled. Separate exact manufacturer-confirmed geometry, exact guide-derived geometry, preview-derived calibration and generic reference. Include explicit null/unknown fields. End with a prioritized gap-and-acquisition report.
