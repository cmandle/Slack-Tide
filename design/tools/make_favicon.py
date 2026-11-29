"""The favicon: the logo's staff on its yellow block.

    python design/tools/make_favicon.py

The full logo is two words and does not survive 16 pixels, so the favicon is the part that
does: the long ink staff, the coral crossbar that makes it the t of tide, and the blue water
below the bar. No foot marks and no letters. The level is fixed (a browser tab cannot follow
the tide), with the water standing at the crossbar.

Writes favicon.svg, favicon.ico (16, 32 and 48 px) and apple-touch-icon.png (180 px) into
pipeline/slacktide/site_assets/, from where the site build copies them to the site's root.
The mark is rectangles only, so the PNGs are drawn here with nothing but the standard library.
"""
from __future__ import annotations

import struct
import zlib
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "pipeline" / "slacktide" / "site_assets"
YELLOW, INK, BLUE, CORAL = "#FFEF6B", "#1A1A1A", "#86B2CB", "#FF6B6C"
SIZE = 64.0
# (x, y, width, height, colour) on a 64 unit square, painted in order over the yellow.
STAFF_X, STAFF_W, TOP, BOTTOM = 25.0, 14.0, 6.0, 58.0
BAR_Y, BAR_H = 22.0, 10.0
RECTS = [
    (STAFF_X, TOP, STAFF_W, BOTTOM - TOP, INK),
    (STAFF_X, BAR_Y + BAR_H / 2, STAFF_W, BOTTOM - (BAR_Y + BAR_H / 2), BLUE),
    (12.0, BAR_Y, 40.0, BAR_H, CORAL),
]


def rgb(colour: str) -> tuple[int, int, int]:
    return tuple(int(colour[i:i + 2], 16) for i in (1, 3, 5))


def svg() -> str:
    def n(v):
        return f"{v:g}"
    rects = "".join(f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="{c}"/>' for x, y, w, h, c in RECTS)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><title>Slack Tide</title>'
            f'<rect width="64" height="64" fill="{YELLOW}"/>{rects}</svg>\n')


def png(px: int) -> bytes:
    """The mark at px by px. Each pixel takes each rectangle's colour in proportion to how much
    of the pixel the rectangle covers, which is exact anti-aliasing for upright rectangles."""
    k = px / SIZE
    rows = []
    for j in range(px):
        row = bytearray([0])                       # filter type 0
        for i in range(px):
            r, g, b = (float(v) for v in rgb(YELLOW))
            for x, y, w, h, colour in RECTS:
                ox = max(0.0, min(i + 1, (x + w) * k) - max(i, x * k))
                oy = max(0.0, min(j + 1, (y + h) * k) - max(j, y * k))
                a = ox * oy
                if a > 0:
                    cr, cg, cb = rgb(colour)
                    r, g, b = r + (cr - r) * a, g + (cg - g) * a, b + (cb - b) * a
            row += bytes((round(r), round(g), round(b)))
        rows.append(bytes(row))

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", px, px, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"".join(rows), 9)) + chunk(b"IEND", b""))


def ico(sizes=(16, 32, 48)) -> bytes:
    """An .ico holding one PNG per size."""
    images = [png(s) for s in sizes]
    head = struct.pack("<HHH", 0, 1, len(images))
    offset = 6 + 16 * len(images)
    entries = b""
    for s, data in zip(sizes, images):
        entries += struct.pack("<BBBBHHII", s, s, 0, 0, 1, 24, len(data), offset)
        offset += len(data)
    return head + entries + b"".join(images)


def main():
    (OUT / "favicon.svg").write_text(svg(), encoding="utf-8", newline="\n")
    (OUT / "favicon.ico").write_bytes(ico())
    (OUT / "apple-touch-icon.png").write_bytes(png(180))
    print(f"wrote favicon.svg, favicon.ico and apple-touch-icon.png to {OUT}")


if __name__ == "__main__":
    main()
