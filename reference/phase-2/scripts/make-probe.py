#!/usr/bin/env python3
"""Create illustrative, region-sized diagnostic images for placement checks.

The dimensions supplied on the command line are image pixels, not garment
measurements. Every file labels itself as a diagnostic and carries its own
region ID, orientation marker, numbered coordinate grid, and edge fiducials.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


INK = (31, 43, 55)
PAPER = (248, 247, 241)
GRID = (207, 210, 204)
ACCENT = (224, 82, 66)
BLUE = (50, 119, 174)
GOLD = (226, 173, 45)
GREEN = (41, 133, 103)

REGIONS = (
    ("front", "FRONT BODY", "F"),
    ("back", "BACK BODY", "B"),
    ("left-sleeve", "WEARER LEFT SLEEVE", "L"),
    ("right-sleeve", "WEARER RIGHT SLEEVE", "R"),
)


def font(size: int) -> ImageFont.ImageFont:
    return ImageFont.load_default(size=size)


def centered(draw: ImageDraw.ImageDraw, point: tuple[int, int], text: str,
             text_font: ImageFont.ImageFont, fill: tuple[int, int, int]) -> None:
    bounds = draw.textbbox((0, 0), text, font=text_font)
    x = point[0] - (bounds[2] - bounds[0]) / 2
    y = point[1] - (bounds[3] - bounds[1]) / 2 - bounds[1]
    draw.text((round(x), round(y)), text, font=text_font, fill=fill)


def draw_corner_marker(draw: ImageDraw.ImageDraw, center: tuple[int, int],
                       radius: int, code: str, shape: int) -> None:
    x, y = center
    outline_box = (x - radius, y - radius, x + radius, y + radius)
    if shape == 0:
        draw.rectangle(outline_box, fill=INK)
        draw.ellipse((x - radius // 2, y - radius // 2,
                      x + radius // 2, y + radius // 2), fill=GOLD)
    elif shape == 1:
        draw.ellipse(outline_box, fill=ACCENT)
        draw.rectangle((x - radius // 2, y - radius // 2,
                        x + radius // 2, y + radius // 2), fill=PAPER)
    elif shape == 2:
        draw.polygon(((x, y - radius), (x + radius, y),
                      (x, y + radius), (x - radius, y)), fill=BLUE)
        draw.ellipse((x - radius // 3, y - radius // 3,
                      x + radius // 3, y + radius // 3), fill=PAPER)
    else:
        draw.polygon(((x, y - radius), (x + radius, y + radius),
                      (x - radius, y + radius)), fill=GREEN)
        draw.ellipse((x - radius // 3, y, x + radius // 3,
                      y + radius // 2), fill=PAPER)
    centered(draw, (x, y + radius + radius // 2), code,
             font(max(10, radius)), INK)


def make_region(width: int, height: int, slug: str,
                title: str, letter: str) -> Image.Image:
    image = Image.new("RGB", (width, height), PAPER)
    draw = ImageDraw.Draw(image)

    short_side = min(width, height)
    margin = max(35, round(short_side * 0.075))
    left, top = margin, margin
    right, bottom = width - margin - 1, height - margin - 1
    span_x, span_y = right - left, bottom - top
    line_width = max(2, round(short_side / 300))
    small_font = font(max(14, round(short_side * 0.032)))
    title_font = font(max(21, round(short_side * 0.055)))
    grid_font = font(max(13, round(short_side * 0.028)))

    # A distinctive top bar and a double-mark on the left establish orientation.
    draw.rectangle((left, top, right, bottom), outline=INK, width=line_width * 2)
    draw.line((left + 1, top + 1, right - 1, top + 1), fill=ACCENT,
              width=line_width * 4)
    draw.line((left + 1, top + line_width * 6,
               left + 1, bottom - 1), fill=BLUE, width=line_width * 3)

    for percent in (0, 25, 50, 75, 100):
        x = left + round(span_x * percent / 100)
        y = top + round(span_y * percent / 100)
        if percent in (25, 50, 75):
            draw.line((x, top, x, bottom), fill=GRID, width=line_width)
            draw.line((left, y, right, y), fill=GRID, width=line_width)

        tick = max(8, round(short_side * 0.015))
        draw.line((x, top - tick, x, top + tick), fill=INK, width=line_width)
        draw.line((x, bottom - tick, x, bottom + tick), fill=INK,
                  width=line_width)
        draw.line((left - tick, y, left + tick, y), fill=INK,
                  width=line_width)
        draw.line((right - tick, y, right + tick, y), fill=INK,
                  width=line_width)

        centered(draw, (x, top - tick * 2), str(percent), grid_font, INK)
        centered(draw, (x, bottom + tick * 2), str(percent), grid_font, INK)
        if percent in (0, 25, 50, 75, 100):
            centered(draw, (left - tick * 2, y), str(percent), grid_font, INK)
            centered(draw, (right + tick * 2, y), str(percent), grid_font, INK)

    cross_radius = max(7, round(short_side * 0.014))
    for percent in (0, 25, 50, 75, 100):
        x = left + round(span_x * percent / 100)
        y = top + round(span_y * percent / 100)
        draw.ellipse((x - cross_radius, y - cross_radius,
                      x + cross_radius, y + cross_radius),
                     fill=ACCENT if percent == 50 else PAPER,
                     outline=INK, width=line_width)

    # Unique corner shapes make a mirrored or rotated panel easier to spot.
    radius = max(11, round(short_side * 0.027))
    inset = radius * 2 + 3
    markers = (
        ((left + inset, top + inset), "A", 0),
        ((right - inset, top + inset), "B", 1),
        ((right - inset, bottom - inset), "C", 2),
        ((left + inset, bottom - inset), "D", 3),
    )
    for point, code, shape in markers:
        draw_corner_marker(draw, point, radius, code, shape)

    header_y = top + round(span_y * 0.22)
    centered(draw, (width // 2, header_y), title, title_font, INK)
    centered(draw, (width // 2, header_y + round(short_side * 0.078)),
             f"REGION {letter}  |  {slug.upper()}", small_font, BLUE)

    # A direction arrow that sits above the title and is intentionally asymmetric.
    arrow_x, arrow_y = width // 2, top + round(span_y * 0.105)
    arrow_height = max(20, round(short_side * 0.052))
    draw.line((arrow_x, arrow_y + arrow_height, arrow_x, arrow_y),
              fill=GREEN, width=line_width * 3)
    draw.polygon(((arrow_x, arrow_y - line_width * 2),
                  (arrow_x - round(arrow_height * 0.34),
                   arrow_y + round(arrow_height * 0.42)),
                  (arrow_x + round(arrow_height * 0.34),
                   arrow_y + round(arrow_height * 0.42))), fill=GREEN)
    centered(draw, (arrow_x + arrow_height, arrow_y + arrow_height // 2),
             "TOP", small_font, GREEN)

    centered(draw, (width // 2, bottom - round(span_y * 0.12)),
             "ILLUSTRATIVE PROBE / PIXEL COORDINATES ONLY",
             small_font, INK)
    return image


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=("Create four region-sized diagnostic images. Width and "
                     "height are pixel counts and do not encode garment "
                     "dimensions."))
    parser.add_argument("--width", type=int, default=1200,
                        help="output image width in pixels (default: 1200)")
    parser.add_argument("--height", type=int, default=1600,
                        help="output image height in pixels (default: 1600)")
    parser.add_argument("--output-dir", type=Path, default=None,
                        help="output directory (default: ../probes)")
    args = parser.parse_args()
    if args.width < 320 or args.height < 320:
        parser.error("width and height must both be at least 320 pixels")
    return args


def main() -> None:
    args = parse_args()
    output_dir = args.output_dir or Path(__file__).resolve().parents[1] / "probes"
    output_dir.mkdir(parents=True, exist_ok=True)
    for slug, title, letter in REGIONS:
        path = output_dir / f"probe-{slug}.png"
        make_region(args.width, args.height, slug, title, letter).save(path)
        print(f"{path}: {args.width}x{args.height} px")


if __name__ == "__main__":
    main()
