"""Read the two matched products' documented mockup metadata using an existing token."""
import argparse
import datetime
import json
import os
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit, urlunsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


PRODUCTS = {320: 9732, 388: 10871}
BASE = "https://api.printful.com"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def public_catalog_data(value):
    """Keep product data while omitting URL query strings and temporary access links."""
    if isinstance(value, list):
        return [public_catalog_data(x) for x in value]
    if isinstance(value, dict):
        return {k: public_catalog_data(v) for k, v in value.items() if k != "_links"}
    if isinstance(value, str) and value.startswith(("https://", "http://")):
        url = urlsplit(value)
        return urlunsplit((url.scheme, url.hostname, url.path, "", ""))
    return value


def get_catalog(path, headers):
    req = Request(BASE + path, headers=headers, method="GET")
    try:
        with build_opener(NoRedirect()).open(req, timeout=25) as response:
            return response.status, json.load(response)
    except HTTPError as exc:
        try:
            error = json.load(exc)
        except ValueError:
            error = {}
        return exc.code, error


def for_variant(result, variant):
    if not isinstance(result, dict):
        return result
    result = result.copy()
    for key in ("variant_printfiles", "variant_mapping"):
        if isinstance(result.get(key), list):
            result[key] = [row for row in result[key] if row.get("variant_id") == variant]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    token_source = parser.add_mutually_exclusive_group(required=True)
    token_source.add_argument("--token-env", help="name of an existing environment variable")
    token_source.add_argument("--token-file", type=Path, help="external UTF-8 file containing only the token")
    parser.add_argument("--store-env", help="optional existing variable containing the Printful store ID")
    parser.add_argument("--out", type=Path, default=Path(__file__).with_name("authenticated-metadata.json"))
    args = parser.parse_args()
    token = (os.getenv(args.token_env, "") if args.token_env else args.token_file.read_text(encoding="utf-8-sig")).strip()
    if not token or any(c.isspace() for c in token):
        parser.error("Supply a configured single-line token")
    headers = {"Authorization": "Bearer " + token, "Accept": "application/json",
               "User-Agent": "CreatorOS-GarmentResearch/2.0"}
    if args.store_env:
        store = os.getenv(args.store_env, "").strip()
        if not store.isdecimal():
            parser.error("The configured store ID must be numeric")
        headers["X-PF-Store-Id"] = store
    report = {"checked_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "scope": "Product metadata GETs only. Source artwork and credentials are excluded.", "products": {}}
    # An account-level token may need store context for the legacy v1 reads.
    # The comparison file records a count, and never includes account store IDs.
    if not args.store_env:
        status, body = get_catalog("/stores", headers)
        stores = body.get("result", []) if status == 200 else []
        report["store_context"] = {"list_status": status, "available_count": len(stores) if status == 200 else None}
        if len(stores) == 1:
            headers["X-PF-Store-Id"] = str(stores[0]["id"])
    for product, medium in PRODUCTS.items():
        reads = {}
        report["products"][product] = {"medium_variant": medium, "reads": reads}
        for key, route in {
            "printfiles": f"/mockup-generator/printfiles/{product}?technique=CUT-SEW",
            "layout_templates": f"/mockup-generator/templates/{product}?technique=CUT-SEW",
            "mockup_templates_v2": f"/v2/catalog-products/{product}/mockup-templates?limit=100",
            "medium_variant_v2": f"/v2/catalog-variants/{medium}",
            "mockup_styles_v2": f"/v2/catalog-products/{product}/mockup-styles?limit=100",
        }.items():
            status, body = get_catalog(route, headers)
            entry = {"url": BASE + route, "status": status}
            if status == 200:
                if key == "mockup_templates_v2":
                    rows = body.get("data", [])
                    entry["paging"] = body.get("paging")
                    entry["rows_returned"] = len(rows)
                    entry["medium_or_unqualified"] = public_catalog_data([
                        row for row in rows if not row.get("catalog_variant_ids") or medium in row["catalog_variant_ids"]])
                elif key == "medium_variant_v2":
                    entry["variant"] = {k: body["data"].get(k) for k in
                                       ("id", "catalog_product_id", "name", "size", "color", "placement_dimensions")}
                elif key == "mockup_styles_v2":
                    entry["placements"] = []
                    for row in body.get("data", []):
                        placement = {k: v for k, v in row.items() if k != "mockup_styles"}
                        placement["styles"] = [{k: style.get(k) for k in ("id", "category_name", "view_name")}
                                               for style in row.get("mockup_styles", [])]
                        entry["placements"].append(public_catalog_data(placement))
                else:
                    entry["result"] = public_catalog_data(for_variant(body.get("result", {}), medium))
            elif status == 400 and "store_id" in str(body.get("result", "")):
                entry["vendor_message"] = "This endpoint requires store_id."
            reads[key] = entry
            print(product, key, status)
    args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
