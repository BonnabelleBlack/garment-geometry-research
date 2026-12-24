# Output contract

Create garments.csv with one row per Fourthwall product: fourthwall_template_id, name, provider, printful_id, manufacturer_code, identity_status, technique, scope, product_url, guideline_url, geometry_level, profile_path, shared_family_id, size_scope, status, blockers, source_urls, last_checked.

Identity statuses: verified / probable / unknown / disproven. Geometry levels: none / layout_only / guide_geometry / preview_calibrated / manufacturer_production_confirmed. Never mark manufacturer_production_confirmed based on visual similarity. Keep per-panel evidence and scope distinct. Profile schema is a guide; no guessed values.

Save sources with exact URL, date checked, claim, access/license/cost, version/hash and limitations; keep unsuccessful queries and why they failed. Keep generic alternatives separate. Flag reference assets not licensed for redistribution. Commit small batches.
