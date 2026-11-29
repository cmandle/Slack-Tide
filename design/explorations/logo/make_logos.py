"""Logo options for slack-tide: drawn letterforms, no font, with the tide staff standing in for
the letter l (the staff as on the tide panel, without the coral reading line).

    python design/explorations/logo/make_logos.py

writes option-1.svg ... option-N.svg and index.html (every option on paper, on the yellow
wordmark block and at header size) beside this file. Nothing here is read by the site build.
Every letter is geometry: a skeleton of lines and arcs given a stroke, or squares on a grid.
"""
from __future__ import annotations

import math
from pathlib import Path

HERE = Path(__file__).parent
INK, PAPER, YELLOW, BLUE, GRID, RULE = "#1A1A1A", "#F6F1EE", "#FFEF6B", "#86B2CB", "#C7D6DE", "#A9C1CF"

X = 60.0      # x-height
ASC = 100.0   # ascender height: k, d and the staff
LEVEL = 0.46  # how full the staff is


def f(v: float) -> str:
    return f"{v:.2f}".rstrip("0").rstrip(".")


def arc(cx, cy, rx, ry, a0, a1, n=48):
    """Points along an ellipse from angle a0 to a1, in degrees, y down (so -90 is the top)."""
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# ---------------------------------------------------------------- the staff

def staff(x, top, bottom, w, line, inner=PAPER, level=LEVEL, ticks=8):
    """The tide staff: an outlined column, foot marks alternating short and long from the left
    edge, water to `level`. No reading line."""
    h = bottom - top
    y_w = bottom - h * level
    out = [f'<rect x="{f(x)}" y="{f(top)}" width="{f(w)}" height="{f(h)}" fill="{inner}"/>',
           f'<rect x="{f(x)}" y="{f(y_w)}" width="{f(w)}" height="{f(bottom - y_w)}" fill="{BLUE}"/>']
    d = []
    for i in range(1, ticks):
        y = top + h * i / ticks
        d.append(f'M{f(x)} {f(y)}h{f(w * (0.62 if i % 2 == 0 else 0.4))}')
    out.append(f'<path d="{" ".join(d)}" fill="none" stroke="{INK}" stroke-width="{f(line * 0.8)}"/>')
    out.append(f'<rect x="{f(x)}" y="{f(top)}" width="{f(w)}" height="{f(h)}" fill="none" stroke="{INK}" stroke-width="{f(line)}"/>')
    return "".join(out)


# ---------------------------------------------------------------- skeleton letters

def skeleton(ch: str, w: float, square: bool):
    """One letter as (paths, dots, advance): centre lines for a stroke of weight w, the baseline
    at y = 0 and the x-height at y = -X. Round ends stop half a stroke short of the edges so the
    drawn letter meets them; square ends run to the edge."""
    h = w / 2
    e = 0 if square else h          # how far a stem end stays inside the edge
    R = (X - w) / 2                 # bowl radius, centre line
    cy = -X / 2
    if ch == "a" or ch == "d":
        top = -ASC + e if ch == "d" else -X + e
        return [arc(h + R, cy, R, R, 0, 360) + [None], [(h + 2 * R, top), (h + 2 * R, -e)]], [], 2 * R + w
    if ch == "c":
        return [arc(h + R, cy, R, R, -44, -316)], [], 2 * R + w - 0.1 * X
    if ch == "e":
        return [[(h, cy)] + arc(h + R, cy, R, R, 0, -316)], [], 2 * R + w
    if ch == "s":
        r = (X - w) / 4
        rx = r * 1.3
        return [arc(h + rx, -X + h + r, rx, r, -32, -270, 40)[:-1] + arc(h + rx, -h - r, rx, r, -90, 148, 40)], [], 2 * rx + w
    if ch == "k":
        a0, a1 = (h, -0.36 * X), (h + 0.5 * X, -X + e)
        j = (a0[0] + (a1[0] - a0[0]) * 0.36, a0[1] + (a1[1] - a0[1]) * 0.36)
        return [[(h, -ASC + e), (h, -e)], [a0, a1], [j, (h + 0.55 * X, -e)]], [], 0.55 * X + w
    if ch == "-":
        return [[(h, -0.44 * X), (h + 0.3 * X, -0.44 * X)]], [], 0.3 * X + w
    if ch == "t":
        return [[(h + 0.17 * X, -1.3 * X + e), (h + 0.17 * X, -e)], [(e, -X + h), (0.5 * X + w - e, -X + h)]], [], 0.5 * X + w
    if ch == "i":
        return [[(h, -X + e), (h, -e)]], [(h, -1.3 * X)], w
    raise ValueError(ch)


def path_d(pts, dx):
    closed = pts and pts[-1] is None
    pts = [p for p in pts if p is not None]
    d = "M" + " L".join(f"{f(x + dx)} {f(y)}" for x, y in pts)
    return d + ("Z" if closed else "")


def word_skeleton(text, w, square, gap, staff_w, line, inner, baseline=0.0, x0=0.0, staff_bottom=None, staff_top=None):
    """Lay a run of letters on a baseline. Returns (ink path data, dots, staff markup, width)."""
    d, dots, staffs, x = [], [], [], x0
    for ch in text:
        if ch == "l":
            top = baseline - ASC if staff_top is None else staff_top
            bottom = baseline if staff_bottom is None else staff_bottom
            staffs.append(staff(x + line / 2, top + line / 2, bottom - line / 2, staff_w - line, line, inner))
            x += staff_w + gap
            continue
        paths, ds, adv = skeleton(ch, w, square)
        for p in paths:
            moved = [None if q is None else (q[0], q[1] + baseline) for q in p]
            d.append(path_d(moved, x))
        dots += [(cx + x, cy + baseline) for cx, cy in ds]
        x += adv + gap
    return d, dots, "".join(staffs), x - gap


def draw(d, dots, w, square, colour=INK, shrink=0.0):
    cap, join = ("butt", "miter") if square else ("round", "round")
    sw = w - 2 * shrink
    out = f'<path d="{" ".join(d)}" fill="none" stroke="{colour}" stroke-width="{f(sw)}" stroke-linecap="{cap}" stroke-linejoin="{join}"/>'
    for cx, cy in dots:
        r = 0.62 * w - shrink
        out += (f'<rect x="{f(cx - r)}" y="{f(cy - r)}" width="{f(2 * r)}" height="{f(2 * r)}" fill="{colour}"/>' if square
                else f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{colour}"/>')
    return out


def monoline(w, square=False, outline=0.0, gap=None, staff_w=None, line=None):
    """A one-line lockup from the skeleton letters. `outline` > 0 hollows the strokes, leaving
    an ink edge that wide, so the letters are tubes like the staff."""
    gap = 0.17 * X if gap is None else gap
    staff_w = max(1.5 * w, 0.3 * X) if staff_w is None else staff_w
    line = (outline or max(2.4, w * 0.3)) if line is None else line

    def render(inner):
        d, dots, st, width = word_skeleton("slack-tide", w, square, gap, staff_w, line, inner)
        body = draw(d, dots, w, square)
        if outline:
            body += draw(d, dots, w, square, inner, outline)
        return body + st, (0, -ASC, width, ASC)
    return render


def stacked(w):
    """Two lines, the staff running the full height of both: s, staff, ack over tide."""
    gap, staff_w, line = 0.17 * X, max(1.5 * w, 0.3 * X), max(2.4, w * 0.3)
    drop = ASC + 0.22 * X

    def render(inner):
        d1, dots1, st, w1 = word_skeleton("slack", w, False, gap, staff_w, line, inner, staff_bottom=drop)
        x2 = skeleton("s", w, False)[2] + gap + staff_w + gap
        d2, dots2, _, w2 = word_skeleton("tide", w, False, gap, staff_w, line, inner, baseline=drop, x0=x2)
        return draw(d1 + d2, dots1 + dots2, w, False) + st, (0, -ASC, max(w1, w2), ASC + drop)
    return render


# ---------------------------------------------------------------- grid letters

BLOCK = {  # seven rows: two of ascender, five of x-height
    "s": ["....", "....", ".###", "#...", ".##.", "...#", "###."],
    "a": ["....", "....", ".##.", "...#", ".###", "#..#", ".###"],
    "c": ["....", "....", ".###", "#...", "#...", "#...", ".###"],
    "k": ["#...", "#...", "#..#", "#.#.", "##..", "#.#.", "#..#"],
    "-": ["...", "...", "...", "...", "###", "...", "..."],
    "t": ["...", ".#.", "###", ".#.", ".#.", ".#.", "..#"],
    "i": ["#", ".", "#", "#", "#", "#", "#"],
    "d": ["...#", "...#", ".###", "#..#", "#..#", "#..#", ".###"],
    "e": ["....", "....", ".##.", "#..#", "####", "#...", ".###"],
}


def blocks(u=14.0):
    """Letters as squares on the page's own grid; the staff is two squares wide."""
    def render(inner):
        out, x = [], 0.0
        for ch in "slack-tide":
            if ch == "l":
                line = u * 0.3
                out.append(staff(x + line / 2, -7 * u + line / 2, -line / 2, 2 * u - line, line, inner, level=3 / 7, ticks=7))
                x += 3 * u
                continue
            rows = BLOCK[ch]
            for r, row in enumerate(rows):
                c = 0
                while c < len(row):
                    if row[c] == "#":
                        n = 1
                        while c + n < len(row) and row[c + n] == "#":
                            n += 1
                        out.append(f'<rect x="{f(x + c * u)}" y="{f((r - 7) * u)}" width="{f(n * u)}" height="{f(u)}" fill="{INK}"/>')
                        c += n
                    else:
                        c += 1
            x += (len(rows[0]) + 1) * u
        return "".join(out), (0, -7 * u, x - u, 7 * u)
    return render


# ---------------------------------------------------------------- the options

OPTIONS = [
    ("Round line", "One even stroke with round ends, the weight of the staff's own outline doubled up. The friendliest of the set and the closest to the current wordmark's tone.", monoline(10.0)),
    ("Heavy round line", "The same skeleton at a heavier weight, so it holds its place on the yellow block at header size. The staff widens with it.", monoline(13.0)),
    ("Square line", "Flat ends and sharp corners, like a line drawn with a ruling pen. Sits closest to the grid, the 1 px outlines and the square controls.", monoline(11.0, square=True)),
    ("Tubes", "Every letter is an outlined tube, drawn the way the staff is, so the staff reads as one of the letters and not a guest among them. The water is the only fill.", monoline(15.0, outline=2.6)),
    ("Grid squares", "Letters set square by square on the page's own graph paper, the staff two squares wide with a mark at every square.", blocks()),
    ("Stacked, one long staff", "Two lines, and the staff runs the height of both: a tide gauge with the name hung on it. Suits a square avatar or a sticker; needs a one-line partner for the header.", stacked(12.0)),
]


def svg(render, inner=PAPER, pad=8.0, height=None, title="slack-tide"):
    body, (x, y, w, h) = render(inner)
    vb = f"{f(x - pad)} {f(y - pad)} {f(w + 2 * pad)} {f(h + 2 * pad)}"
    size = f' height="{f(height)}" width="{f(height * (w + 2 * pad) / (h + 2 * pad))}"' if height else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}"{size} role="img" aria-label="{title}">'
            f'<title>{title}</title>{body}</svg>')


PAGE = """<!doctype html>
<html lang="en-US">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Slack Tide · logo options</title>
<style>
  body { margin: 0; padding: 28px; background: #E9E5DF; color: %(ink)s; font: 400 13px/1.5 ui-monospace, "IBM Plex Mono", Consolas, monospace; }
  h1 { font: 700 22px/1.2 system-ui, sans-serif; margin: 0 0 6px; }
  .lede { max-width: 76ch; margin: 0 0 24px; }
  .opt { background: %(paper)s; border: 2px solid %(ink)s; border-radius: 16px; margin: 0 0 24px; overflow: hidden; }
  .opt h2 { font: 700 15px/1.2 system-ui, sans-serif; margin: 0; padding: 14px 20px 4px; }
  .opt p { margin: 0; padding: 0 20px 14px; max-width: 80ch; }
  .big { padding: 28px 20px; border-top: 1px solid %(ink)s;
         background: linear-gradient(%(grid)s 1px, transparent 1px) 0 0 / 28px 28px, linear-gradient(90deg, %(grid)s 1px, transparent 1px) 0 0 / 28px 28px, %(paper)s; }
  .big svg { display: block; max-width: 100%%; height: auto; }
  .row { display: flex; flex-wrap: wrap; gap: 28px; align-items: flex-end; padding: 18px 20px 20px; border-top: 1px solid %(ink)s; }
  .cell { display: flex; flex-direction: column; gap: 6px; }
  .cell span { font-size: 10px; letter-spacing: 0.06em; text-transform: uppercase; opacity: 0.7; }
  .header { display: flex; align-items: stretch; border-bottom: 2px solid %(rule)s; min-width: 300px; background: %(paper)s; }
  .block { display: flex; align-items: center; background: %(yellow)s; }
  .block svg, .plain svg { display: block; }
</style>
</head>
<body>
<h1>slack-tide logo options</h1>
<p class="lede">Drawn letterforms, no font, with the tide staff in place of the l and no reading line on it. Each option is shown large on the page's paper, then on the yellow wordmark block at the desktop and phone header sizes, then alone at favicon scale. Regenerate with <code>python design/explorations/logo/make_logos.py</code>.</p>
%(options)s
</body>
</html>
"""


def main():
    cards = []
    for n, (name, note, render) in enumerate(OPTIONS, 1):
        (HERE / f"option-{n}.svg").write_text(svg(render), encoding="utf-8", newline="\n")
        tall = n == 6
        big = svg(render, height=300 if tall else 150)
        desk = svg(render, inner=PAPER, pad=10, height=84 if tall else 54)
        phone = svg(render, inner=PAPER, pad=10, height=64 if tall else 40)
        tiny = svg(render, height=44 if tall else 22)
        cards.append(
            f'<section class="opt"><h2>{n}. {name}</h2><p>{note}</p>'
            f'<div class="big">{big}</div>'
            f'<div class="row">'
            f'<div class="cell"><div class="header"><div class="block">{desk}</div></div><span>Desktop header</span></div>'
            f'<div class="cell"><div class="header"><div class="block">{phone}</div></div><span>Phone header</span></div>'
            f'<div class="cell"><div class="plain">{tiny}</div><span>Small, on paper</span></div>'
            f'</div></section>')
    page = PAGE % {"ink": INK, "paper": PAPER, "yellow": YELLOW, "grid": GRID, "rule": RULE, "options": "\n".join(cards)}
    (HERE / "index.html").write_text(page, encoding="utf-8", newline="\n")
    print(f"wrote {len(OPTIONS)} options to {HERE}")


if __name__ == "__main__":
    main()
