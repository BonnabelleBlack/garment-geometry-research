"""Generate low-memory per-panel coordinate ramps for the seam experiment."""
from pathlib import Path
import struct
import zlib

WIDTH, HEIGHT = 5037, 6600
PIXELS_PER_METER_150_DPI = 5906
OUT = Path(__file__).parent


def chunk(kind: bytes, data: bytes) -> bytes:
    payload = kind + data
    return struct.pack(">I", len(data)) + payload + struct.pack(">I", zlib.crc32(payload))


def make_png(path: Path, red: int | None, green: int | None) -> None:
    """Write RGB with u in blue, v in a channel, and the other channel fixed."""
    encoder = zlib.compressobj(level=6)
    x_values = bytes(round(255 * x / (WIDTH - 1)) for x in range(WIDTH))
    with path.open("wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        f.write(chunk(b"IHDR", struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0)))
        f.write(chunk(b"pHYs", struct.pack(">IIB", PIXELS_PER_METER_150_DPI, PIXELS_PER_METER_150_DPI, 1)))
        for y in range(HEIGHT):
            v = round(255 * y / (HEIGHT - 1))
            row = bytearray(1 + WIDTH * 3)
            row[0] = 0
            row[1::3] = bytes([v if red is None else red]) * WIDTH
            row[2::3] = bytes([v if green is None else green]) * WIDTH
            row[3::3] = x_values
            data = encoder.compress(row)
            if data:
                f.write(chunk(b"IDAT", data))
        f.write(chunk(b"IDAT", encoder.flush()))
        f.write(chunk(b"IEND", b""))


if __name__ == "__main__":
    # Sleeve: (R,G,B) = (64, 255*v, 255*u)
    make_png(OUT / "coordinate-sleeve.png", red=64, green=None)
    # Back: (R,G,B) = (255*v, 64, 255*u)
    make_png(OUT / "coordinate-back.png", red=None, green=64)
    print(f"Wrote {WIDTH}x{HEIGHT} RGB coordinate ramps (150 dpi) to {OUT}")
