"""Option 6 taken further (29 November 2026): slack over tide, set in Inter, with one long tide
staff that is the l of slack and the stem of the t of tide. The coral reading line is back as
the t's crossbar, and the water stands at it.

    python design/explorations/logo/make_stacked.py

writes stacked.html beside this file. The letters are live text in Inter, loaded from Google
Fonts, so the page needs a connection; the script in the page trims each drawing to its ink once
the font has arrived. A chosen version gets its letters converted to outlines before it is used.
Units are hundredths of the font size (the em is 100).
"""
from __future__ import annotations

from pathlib import Path

HERE = Path(__file__).parent
INK, PAPER, YELLOW, BLUE, CORAL, GRID, RULE = "#1A1A1A", "#F6F1EE", "#FFEF6B", "#86B2CB", "#FF6B6C", "#C7D6DE", "#A9C1CF"

# Inter's proportions, in hundredths of an em.
XH = 54.6     # x-height
ASC = 75.6    # height of l, k and d


def f(v: float) -> str:
    return f"{v:.2f}".rstrip("0").rstrip(".")


def lockup(weight=800, staff_w=20.0, line=3.2, solid=False, ticks=True, over=0.0, under=0.0,
           lead=13.0, bar_h=10.5, arm_l=13.0, arm_r=15.0, inner=PAPER, text=INK):
    """One drawing. The staff runs from the top of the l (plus `over`) to the baseline of tide
    (plus `under`); `lead` is the air between slack's baseline and the top of tide's d."""
    base2 = ASC + lead                      # tide's baseline; slack's is 0
    top, bottom = -ASC - over, base2 + under
    x0, x1 = 0.0, staff_w                   # the staff's outer edges
    bar_y = base2 - XH                      # top of the crossbar: tide's x-height
    font = f'font-family="Inter, sans-serif" font-weight="{weight}" font-size="100" letter-spacing="-2" fill="{text}"'
    out = [f'<text x="{f(x0 - 2.5)}" y="0" text-anchor="end" {font}>s</text>',
           f'<text x="{f(x1 + 1.5)}" y="0" {font}>ack</text>',
           f'<text x="{f(x1 + arm_r - 3)}" y="{f(base2)}" {font}>ide</text>']
    water_top = bar_y + bar_h / 2
    if solid:
        # The staff as a letter stem: solid ink, the water a blue length of it, marks cut in paper.
        out.append(f'<rect x="{f(x0)}" y="{f(top)}" width="{f(staff_w)}" height="{f(bottom - top)}" fill="{text}"/>')
        out.append(f'<rect x="{f(x0)}" y="{f(water_top)}" width="{f(staff_w)}" height="{f(bottom - water_top)}" fill="{BLUE}"/>')
        if ticks:
            n = 12
            d = " ".join(f'M{f(x0)} {f(top + (bottom - top) * i / n)}h{f(staff_w * (0.6 if i % 2 == 0 else 0.38))}'
                         for i in range(1, n) if top + (bottom - top) * i / n < bar_y - 3)
            out.append(f'<path d="{d}" fill="none" stroke="{inner}" stroke-width="{f(line * 0.7)}"/>')
    else:
        h = line / 2
        out.append(f'<rect x="{f(x0 + h)}" y="{f(top + h)}" width="{f(staff_w - line)}" height="{f(bottom - top - line)}" fill="{inner}"/>')
        out.append(f'<rect x="{f(x0 + h)}" y="{f(water_top)}" width="{f(staff_w - line)}" height="{f(bottom - h - water_top)}" fill="{BLUE}"/>')
        if ticks:
            n = 12
            d = " ".join(f'M{f(x0 + h)} {f(top + (bottom - top) * i / n)}h{f(staff_w * (0.58 if i % 2 == 0 else 0.36))}'
                         for i in range(1, n))
            out.append(f'<path d="{d}" fill="none" stroke="{text}" stroke-width="{f(line * 0.75)}"/>')
        out.append(f'<rect x="{f(x0 + h)}" y="{f(top + h)}" width="{f(staff_w - line)}" height="{f(bottom - top - line)}" fill="none" stroke="{text}" stroke-width="{f(line)}"/>')
    # The reading line, as the crossbar of the t. Square ends, like Inter's own.
    out.append(f'<rect x="{f(x0 - arm_l)}" y="{f(bar_y)}" width="{f(arm_l + staff_w + arm_r)}" height="{f(bar_h)}" fill="{CORAL}"/>')
    return "".join(out)


VARIANTS = [
    ("6a. Gauge", "Inter Extra Bold. The staff keeps its outline and foot marks; the coral line is the t's crossbar and the water stands at it.",
     dict()),
    ("6b. Stem", "The staff drawn as a letter stem: solid ink at Inter's own stem width, so l and t read first as letters. The water is the blue length below the crossbar, the marks are cut out of the ink.",
     dict(solid=True, staff_w=14.5, line=3.0)),
    ("6c. Plain stem", "As 6b with no marks at all: ink above the line, blue below it, one coral bar. The quietest version and the one that survives the smallest sizes.",
     dict(solid=True, staff_w=14.5, ticks=False)),
    ("6d. Long gauge", "The outlined staff runs past the letters at both ends, so it reads as an instrument the name is hung on.",
     dict(over=14.0, under=14.0, staff_w=18.0)),
    ("6e. Semi bold", "Inter at 600 with a slimmer staff and crossbar, for a lighter, more editorial tone.",
     dict(weight=600, staff_w=16.0, line=2.6, bar_h=8.5, arm_l=12.0, arm_r=13.0)),
    ("6f. Tight", "The two lines closed up until tide's d sits just under slack's baseline; more compact for an avatar.",
     dict(lead=6.0, solid=True, staff_w=14.5, line=3.0)),
]


def svg(opts, height, inner=PAPER):
    # The viewBox is a generous guess; the page's script trims it to the ink once Inter has loaded.
    return (f'<svg xmlns="http://www.w3.org/2000/svg" class="logo" data-h="{height}" viewBox="-80 -110 320 300" height="{height}" '
            f'role="img" aria-label="slack tide">{lockup(inner=inner, **opts)}</svg>')


PAGE = """<!doctype html>
<html lang="en-US">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Slack Tide · stacked logo, staff as l and t</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@600;800&display=block">
<style>
  body { margin: 0; padding: 28px; background: #E9E5DF; color: %(ink)s; font: 400 13px/1.5 ui-monospace, "IBM Plex Mono", Consolas, monospace; }
  h1 { font: 700 22px/1.2 Inter, system-ui, sans-serif; margin: 0 0 6px; }
  .lede { max-width: 78ch; margin: 0 0 24px; }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(430px, 1fr)); gap: 24px; }
  .opt { background: %(paper)s; border: 2px solid %(ink)s; border-radius: 16px; overflow: hidden; display: flex; flex-direction: column; }
  .opt h2 { font: 700 15px/1.2 Inter, system-ui, sans-serif; margin: 0; padding: 14px 20px 4px; }
  .opt p { margin: 0; padding: 0 20px 14px; flex: 1 1 auto; }
  .big { padding: 28px; border-top: 1px solid %(ink)s; display: flex; justify-content: center;
         background: linear-gradient(%(grid)s 1px, transparent 1px) 0 0 / 28px 28px, linear-gradient(90deg, %(grid)s 1px, transparent 1px) 0 0 / 28px 28px, %(paper)s; }
  .row { display: flex; flex-wrap: wrap; gap: 24px; align-items: flex-end; padding: 18px 20px 20px; border-top: 1px solid %(ink)s; }
  .cell { display: flex; flex-direction: column; gap: 6px; }
  .cell span { font-size: 10px; letter-spacing: 0.06em; text-transform: uppercase; opacity: 0.7; }
  .block { display: inline-flex; padding: 10px 14px; background: %(yellow)s; }
  .dark { display: inline-flex; padding: 10px 14px; background: %(ink)s; }
  svg.logo { display: block; overflow: visible; }
</style>
</head>
<body>
<h1>Stacked logo: one staff as the l and the t</h1>
<p class="lede">Option 6 taken further. slack over tide in Inter, with the long tide staff standing as the l of slack and the stem of the t of tide. The coral reading line is back as the t's crossbar, and the water stands at it. Regenerate with <code>python design/explorations/logo/make_stacked.py</code>.</p>
<div class="grid">
%(options)s
</div>
<script>
  /* Trim each drawing to its ink once Inter is in, and size it to the height it was given. */
  function trim() {
    document.querySelectorAll("svg.logo").forEach(function (s) {
      var b = s.getBBox(), pad = 3, h = +s.getAttribute("data-h");
      s.setAttribute("viewBox", [b.x - pad, b.y - pad, b.width + 2 * pad, b.height + 2 * pad].join(" "));
      s.setAttribute("height", h);
      s.setAttribute("width", h * (b.width + 2 * pad) / (b.height + 2 * pad));
    });
  }
  (document.fonts && document.fonts.load ? Promise.all([document.fonts.load('800 100px Inter'), document.fonts.load('600 100px Inter')]) : Promise.resolve()).then(trim, trim);
</script>
</body>
</html>
"""


def main():
    cards = []
    for name, note, opts in VARIANTS:
        cards.append(
            f'<section class="opt"><h2>{name}</h2><p>{note}</p>'
            f'<div class="big">{svg(opts, 260)}</div>'
            f'<div class="row">'
            f'<div class="cell"><div class="block">{svg(opts, 96)}</div><span>On yellow</span></div>'
            f'<div class="cell"><div class="dark">{svg(dict(opts, text=PAPER), 96, inner=INK)}</div><span>Reversed</span></div>'
            f'<div class="cell">{svg(opts, 48)}<span>48 px</span></div>'
            f'<div class="cell">{svg(opts, 28)}<span>28 px</span></div>'
            f'</div></section>')
    page = PAGE % {"ink": INK, "paper": PAPER, "yellow": YELLOW, "grid": GRID, "rule": RULE, "options": "\n".join(cards)}
    (HERE / "stacked.html").write_text(page, encoding="utf-8", newline="\n")
    print(f"wrote {len(VARIANTS)} variants to {HERE / 'stacked.html'}")


if __name__ == "__main__":
    main()
