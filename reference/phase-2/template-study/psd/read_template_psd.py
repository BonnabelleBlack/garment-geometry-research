"""Inspect Photoshop version-1 layer and resource metadata without decoding image pixels."""
import argparse
import csv
import json
from pathlib import Path
import struct
import zipfile


HERE = Path(__file__).resolve().parent
ORIGINALS = HERE.parent / "originals"
VECTOR_MASKS = {"vmsk", "vsms"}


def unpack(stream, fmt):
    return struct.unpack(">" + fmt, stream.read(struct.calcsize(">" + fmt)))


def pascal_name(stream, align):
    size, = unpack(stream, "B")
    name = stream.read(size).decode("macroman", errors="replace")
    stream.seek((-(1 + size)) % align, 1)
    return name


def section_end(stream):
    length, = unpack(stream, "I")
    return stream.tell() + length


def check_padding(stream, end):
    remaining = end - stream.tell()
    if remaining < 0 or remaining > 7 or any(stream.read(remaining)):
        raise ValueError("Unexpected trailing metadata inside PSD section")


def resources(stream, end):
    found = []
    while stream.tell() + 12 <= end:
        if stream.read(4) not in (b"8BIM", b"MeSa"):
            raise ValueError("Unrecognized Photoshop image resource signature")
        resource_id, = unpack(stream, "H")
        name = pascal_name(stream, 2)
        size, = unpack(stream, "I")
        row = {"id": resource_id, "name": name, "bytes": size}
        if resource_id == 1032 and size >= 16:
            version, _, _, count = unpack(stream, "IIII")
            row.update(grid_version=version, ruler_guide_count=count)
            stream.seek(size - 16, 1)
        else:
            stream.seek(size, 1)
        stream.seek(size % 2, 1)
        found.append(row)
    check_padding(stream, end)
    return found


def tagged_blocks(stream, end, align):
    found = []
    while stream.tell() + 12 <= end:
        if stream.read(4) != b"8BIM":
            raise ValueError("Unsupported PSD tagged-block signature")
        key = stream.read(4).decode("latin1")
        length, = unpack(stream, "I")
        found.append({"key": key, "bytes": length})
        stream.seek(length + (-length) % align, 1)
    check_padding(stream, end)
    return found


def layer_record(stream):
    top, left, bottom, right, channels = unpack(stream, "iiiiH")
    stream.seek(channels * 6, 1)  # Channel ID (int16) and compressed data length (uint32).
    if stream.read(4) != b"8BIM":
        raise ValueError("Unexpected layer blend signature")
    blend = stream.read(4).decode("latin1")
    opacity, _, flags, _ = unpack(stream, "BBBB")
    end = section_end(stream)
    stream.seek(section_end(stream))  # Raster mask settings.
    stream.seek(section_end(stream))  # Blending ranges.
    name = pascal_name(stream, 4)
    return {
        "name": name,
        "bounds": {"left": left, "top": top, "right": right, "bottom": bottom,
                   "width": right - left, "height": bottom - top},
        "opacity": opacity, "flags": flags, "blend_mode": blend, "channel_count": channels,
        "blocks": tagged_blocks(stream, end, 2),
    }


def inspect_psd(stream, member, archive):
    signature, version, channels, height, width, depth, mode = unpack(stream, "4sH6xHIIHH")
    if (signature, version) != (b"8BPS", 1):
        raise ValueError(f"Expected a version-1 PSD for {member}")
    stream.seek(section_end(stream))  # Color mode data.
    image_resources = resources(stream, section_end(stream))
    mask_section_end = section_end(stream)
    layers, global_blocks = [], []
    if stream.tell() < mask_section_end:
        layer_end = section_end(stream)
        if stream.tell() < layer_end:
            count, = unpack(stream, "h")
            layers = [layer_record(stream) for _ in range(abs(count))]
        stream.seek(layer_end)  # Skip pixel channel payloads as a block.
        if stream.tell() + 4 <= mask_section_end:
            stream.seek(section_end(stream))  # Global layer mask precedes top-level tags.
            global_blocks = tagged_blocks(stream, mask_section_end, 4)
        else:
            check_padding(stream, mask_section_end)
    return {
        "product": archive, "member": member,
        "canvas": {"width_px": width, "height_px": height, "channels": channels,
                   "depth_bits": depth, "color_mode": mode, "psd_version": version},
        "resources": image_resources, "layers": layers, "global_blocks": global_blocks,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE)
    out = parser.parse_args().out
    out.mkdir(parents=True, exist_ok=True)
    docs = []
    for name in ("320-sweatshirt.zip", "388-hoodie.zip"):
        with zipfile.ZipFile(ORIGINALS / name) as archive:
            for item in archive.infolist():
                if item.filename.startswith("__MACOSX/") or not item.filename.lower().endswith(".psd"):
                    continue
                with archive.open(item) as stream:
                    docs.append(inspect_psd(stream, item.filename, name))
    (out / "selected-psd-metadata.json").write_text(json.dumps(docs, indent=2) + "\n", encoding="utf-8")
    with (out / "selected-psd-layers.csv").open("w", newline="", encoding="utf-8") as dest:
        writer = csv.writer(dest)
        fields = ["left", "top", "right", "bottom", "width", "height"]
        writer.writerow(["archive", "member", "canvas_w", "canvas_h", "layer_index", "name",
                         *fields, "opacity", "blend_mode", "channel_count", "vector_block_count"])
        for doc in docs:
            for i, layer in enumerate(doc["layers"]):
                writer.writerow([doc["product"], doc["member"], doc["canvas"]["width_px"],
                                 doc["canvas"]["height_px"], i, layer["name"],
                                 *(layer["bounds"][field] for field in fields), layer["opacity"],
                                 layer["blend_mode"], layer["channel_count"],
                                 sum(b["key"] in VECTOR_MASKS for b in layer["blocks"])])
    blocks = [b for d in docs for layer in d["layers"] for b in layer["blocks"]]
    blocks.extend(b for d in docs for b in d["global_blocks"])
    paths = [r for d in docs for r in d["resources"] if r["id"] == 1025 or 2000 <= r["id"] <= 2998]
    print(f"{len(docs)} garment-package PSDs, {len(paths)} working or saved paths, "
          f"{sum(b['key'] in VECTOR_MASKS for b in blocks)} vector masks, "
          f"{sum(b['key'] in {'TySh','tySh'} for b in blocks)} type-tool settings")


if __name__ == "__main__":
    main()
