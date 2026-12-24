"""Download and inspect official Printful product-guide ZIPs, standard library only."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import tempfile
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
UA = "Mozilla/5.0 (compatible; phase2-template-archive/1.0)"
SOURCES = [
    {
        "product": "All-Over Print Recycled Unisex Sweatshirt",
        "fourthwall_product_id": "pro_320",
        "printful_api_product_id": 320,
        "printful_product_code": 141,
        "printful_m_variant_id": 9732,
        "product_url": "https://www.printful.com/custom/collections/bestsellers/all-over-print-recycled-unisex-sweatshirt",
        "download_url": "https://printful.s3-accelerate.amazonaws.com/upload/guideline/AOP_Sweatshirt_guideline.zip",
        "filename": "320-sweatshirt.zip",
        "native_canvas_px": [5037, 6600],
        "native_canvas_evidence": "Fourthwall native designer accepted 5037x6600; see phase-2/printful-api/compatibility.json",
        "guide_size_coverage": "The retained guide source says the four outer panel sheets apply across all offered sizes, but gives no explicit named size range; it is one shared artwork canvas per outer placement, not size-specific pattern geometry.",
    },
    {
        "product": "All-Over Print Recycled Unisex Hoodie",
        "fourthwall_product_id": "pro_d0e6b02bd9c940cc95",
        "printful_api_product_id": 388,
        "printful_product_code": 140,
        "printful_m_variant_id": 10871,
        "product_url": "https://www.printful.com/custom/mens/hoodies/all-over-print-recycled-unisex-hoodie?productId=388",
        "download_url": "https://printful.s3-accelerate.amazonaws.com/upload/guideline/AOP_Hoodie_customer_template.zip",
        "filename": "388-hoodie.zip",
        "native_canvas_px": [6000, 6000],
        "native_canvas_evidence": "Fourthwall native M accepted 6000x6000 on six outer regions; see phase-2/printful-api/compatibility.json",
        "guide_size_coverage": "AOP_Hoodie_guideline.pdf page 1 states SIZE RANGE 2XS–6XL. It provides one shared 6000x6000 artwork canvas per outer placement; this is not evidence that physical garment pieces are ungraded. Native Fourthwall canvas validation was M only.",
    },
    {
        "product": "Shared inside-label accessory, 2.5 by 1 inches",
        "printful_api_product_ids": [320, 388],
        "fourthwall_product_ids": ["pro_320", "pro_d0e6b02bd9c940cc95"],
        "printful_m_variant_ids": [9732, 10871],
        "product_urls": [
            "https://www.printful.com/custom/mens/sweatshirts/all-over-print-recycled-unisex-sweatshirt?productId=320",
            "https://www.printful.com/custom/mens/hoodies/all-over-print-recycled-unisex-hoodie?productId=388",
        ],
        "download_url": "https://printful.s3-accelerate.amazonaws.com/upload/guideline/Inside_label_2.5-1.zip",
        "filename": "shared-inside-label.zip",
        "guide_size_coverage": "Separate accessory linked by both product pages. No additional native label upload was tested.",
    },
]


def image_dimensions(name: str, data: bytes) -> dict | None:
    low = name.lower()
    if low.endswith(".png") and len(data) >= 24 and data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR":
        w, h = struct.unpack(">II", data[16:24])
        return {"format": "PNG", "width_px": w, "height_px": h}
    if low.endswith(".psd") and len(data) >= 26 and data[:4] == b"8BPS":
        version, = struct.unpack_from(">H", data, 4)
        channels, = struct.unpack_from(">H", data, 12)
        h, w = struct.unpack_from(">II", data, 14)
        depth, = struct.unpack_from(">H", data, 22)
        return {"format": "PSD", "width_px": w, "height_px": h, "channels": channels, "depth_bits": depth, "version": version}
    return None


def pdf_metadata(data: bytes) -> dict:
    fields = {}
    for key in (b"CreationDate", b"ModDate", b"Title"):
        match = re.search(rb"/" + key + rb"\s*\(([^)]*)\)", data)
        fields[key.decode("ascii").lower()] = match.group(1).decode("latin1", "replace") if match else None
    fields["vendor_revision"] = None
    fields["note"] = "PDF creation/modification timestamps and title metadata are not version identifiers."
    return fields


def catalog_sizes(product_id: int) -> dict:
    url = f"https://api.printful.com/products/{product_id}"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=25) as response:
        result = json.load(response)["result"]
    if result["product"]["id"] != product_id:
        raise ValueError(f"Catalog identity did not match {product_id}")
    return {
        "source": url, "checked_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "variants": [{"id": v["id"], "size": v["size"], "color": v["color"]} for v in result["variants"]],
        "scope": "Sizes offered in the catalog at capture. Native frame tests selected M only.",
    }


def fetch(item: dict, destination: Path) -> dict:
    req = urllib.request.Request(item["download_url"], headers={"User-Agent": UA}, method="GET")
    with urllib.request.urlopen(req, timeout=180) as response:
        status = response.status
        headers = response.headers
        digest = hashlib.sha256()
        target = destination / item["filename"]
        count = 0
        with target.open("xb") as out:
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                count += len(chunk)
                digest.update(chunk)
                out.write(chunk)
    entries = []
    with zipfile.ZipFile(target) as archive:
        for info in archive.infolist():
            row = {
                "name": info.filename,
                "uncompressed_bytes": info.file_size,
                "compressed_bytes": info.compress_size,
                "modified_zip_timestamp": list(info.date_time),
                "crc32_hex": f"{info.CRC:08x}",
            }
            if info.filename.lower().endswith((".png", ".psd")):
                with archive.open(info) as member:
                    header = member.read(64)
                row["image"] = image_dimensions(info.filename, header)
            if info.filename.lower().endswith(".pdf") and not info.filename.startswith("__MACOSX/"):
                with archive.open(info) as member:
                    row["pdf_metadata"] = pdf_metadata(member.read())
            member_hash = hashlib.sha256()
            with archive.open(info) as member:
                while True:
                    chunk = member.read(1024 * 1024)
                    if not chunk:
                        break
                    member_hash.update(chunk)
            row["sha256"] = member_hash.hexdigest()
            entries.append(row)
    catalog = {"catalog_sizes": catalog_sizes(item["printful_api_product_id"])} if "printful_api_product_id" in item else {}
    return {
        **item,
        **catalog,
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "http_status": status,
        "http_last_modified": headers.get("Last-Modified"),
        "http_etag": headers.get("ETag"),
        "archive_bytes": count,
        "sha256": digest.hexdigest(),
        "local_file": item["filename"],
        "zip_member_count": len(entries),
        "vendor_revision": None,
        "members": entries,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE,
                        help="Verify this manifest offline, or capture the current sources in a new directory.")
    out = parser.parse_args().out.resolve()
    saved = out / "manifest.json"
    if saved.is_file():
        for record in json.loads(saved.read_text(encoding="utf-8"))["archives"]:
            with (out / record["local_file"]).open("rb") as archive:
                if hashlib.file_digest(archive, "sha256").hexdigest() != record["sha256"]:
                    raise ValueError(f"Archived bytes differ from manifest for {record['local_file']}")
            print(f"Verified {record['local_file']}")
        return
    if out.exists():
        parser.error("Choose a new directory for a capture, or an existing one with its manifest.")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent, prefix="printful-guides-") as temp:
        staged = Path(temp) / "capture"
        staged.mkdir()
        manifest = {
            "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "method": "One streamed GET per linked ZIP. Original bytes and each member digest are retained.",
            "archives": [fetch(item, staged) for item in SOURCES],
        }
        (staged / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        staged.rename(out)
    print(f"Wrote {saved}")


if __name__ == "__main__":
    main()
