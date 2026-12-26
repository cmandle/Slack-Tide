"""South Coast icon set, first contact sheet (29 November 2026).

Writes svg/<name>.svg for every motif and index.html, the sheet the editors react to.
Nothing here is read by the site build. Run: python design/explorations/icons/make_icons.py

Every icon is drawn on the 24 by 24 grid of the category tile icons in
design/reference/icons: flat fills from design/tokens.css, ink outlines at 1.4, round joins.
"""
from pathlib import Path

HERE = Path(__file__).parent
INK = "#1A1A1A"
PAPER = "#F6F1EE"
YELLOW = "#FFEF6B"
GREEN = "#6CCB77"
BLUE = "#86B2CB"
CORAL = "#FF6B6C"
LAV = "#C9A7E3"
ORANGE = "#FFA657"
GREY = "#B8C7D1"
C = "{c}"  # the icon's main colour, filled in when it is drawn


def F(d, fill=C, extra="", sw=1.4):
    return (f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" '
            f'stroke-linejoin="round"{extra}/>')


def L(d):
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="1.4" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def G(transform, *parts):
    return f'<g transform="{transform}">' + "".join(parts) + "</g>"


# name: (label, default colour, body)
ICONS = {
    # the sea
    "whale": ("Sperm whale", BLUE, [
        F("M3 11q0-3 3-3h5q5 0 8 5q-2 4-8 4H6q-3 0-3-3z"),
        L("M19 13l1.5-3.5M20.5 9.5l-2.2-1.2M20.5 9.5l2.3-.8M7 11.5h.01M3.6 14.6h5"
          "M6 6V4.6M6 4.6c-.8-1.4-2.4-1-2.4 0M6 4.6c.8-1.4 2.4-1 2.4 0"),
    ]),
    "fluke": ("Whale's tail", BLUE, [
        F("M10.5 20c.5-3 .5-5.500 0-7.500C7 12 4 10 2.500 6c3.500-.500 7 .500 9.500 3.500"
          "C14.500 6.500 18 5.500 21.500 6 20 10 17 12 13.500 12.500c-.500 2-.500 4.500 0 7.500z"),
        L("M3 21.300c1.500-1 2.500-1 4 0s2.500 1 4 0 2.500-1 4 0 2.500 1 4 0 1.500-.700 2-.700"),
    ]),
    "schooner": ("Schooner", BLUE, [
        F("M7.600 5L3.200 15h4.400z", PAPER),
        F("M9 6.500l4.200-1.500V15H9z"),
        F("M15 6l4.800-1.200.500 10.200H15z"),
        L("M9 3v14M15 3v14M15 3h2"),
        F("M2.500 17h19l-2 3.500h-14z", YELLOW),
    ]),
    "sailboat": ("Sailboat", GREEN, [
        F("M12 3l7.500 12.500H12z"),
        F("M12 6.500L5.500 15.500H12z", PAPER),
        L("M12 2v15.500"),
        F("M4 17.500h16l-2 3.500H6z", YELLOW),
    ]),
    "scallop": ("Scallop", ORANGE, [
        F("M8.500 18.500h7v2.500h-7z"),
        F("M3.500 12a8.500 8.500 0 0117 0c0 3-3.500 6-6 7h-5c-2.500-1-6-4-6-7z"),
        L("M12 19V4.200M12 19L7.700 5.500M12 19l4.300-13.500M12 19L4.600 9.800M12 19l7.400-9.200"),
    ]),
    "quahog": ("Quahog", GREY, [
        F("M3 14c0-5 3.500-8.500 8-8.500 1-.800 2.500-.800 3 .300C18.500 7 21 10 21 14"
          "c0 3-4 5-9 5s-9-2-9-5z"),
        L("M5.500 13c2 3.500 11 3.500 13 0M7.500 10c2 2.500 7 2.500 9 0"),
    ]),
    "herring": ("River herring", BLUE, [
        F("M3 12c3-4 9-4.500 13-1l4.500-3v8L16 13c-4 3.500-10 3-13-1z"),
        L("M6 11.300h.01M8.500 9.600c.800 1.500.800 3.300 0 4.800M11.500 11v2M14 11.300v1.400"),
    ]),
    "gull": ("Gull on a piling", BLUE, [
        F("M8 15.500h7V22H8z"),
        L("M8 18h7M10.500 13.500v2M12.500 13.500v2"),
        F("M6.500 6.500a2.200 2.200 0 014.300-.600c.300 1.200.800 2 2.200 2.600l7 2.500-5 1.200"
          "c-1 1-2.300 1.800-4 1.800-2.500 0-4.200-2-4.200-4.500z", PAPER),
        L("M6.600 6.300L4 6.900l2.700.500M8.600 5.900h.01M11 10.500c1.500 1.200 3.500 1.200 5 .200"),
    ]),
    "lifering": ("Life ring", CORAL, [
        F("M12 3a9 9 0 100 18 9 9 0 000-18zm0 5a4 4 0 110 8 4 4 0 010-8z", C,
          ' fill-rule="evenodd"'),
        L("M14.800 9.200l3.600-3.600M9.200 9.200L5.600 5.600M9.200 14.800l-3.600 3.600"
          "M14.800 14.800l3.600 3.600"),
    ]),
    # the shore
    "lighthouse": ("Lighthouse", CORAL, [
        F("M9.500 9h5l1.500 12h-8z"),
        F("M10 5h4v4h-4z", YELLOW),
        F("M9.300 5L12 2.300 14.700 5z"),
        L("M8.300 9h7.400M6 21h12M9 13.500h6M8.600 17.200h6.800"
          "M7.500 6.300L4.500 5.300M7.500 7.500l-3 1M16.500 6.300l3-1M16.500 7.500l3 1"),
    ]),
    "cannon": ("Fort Phoenix cannon", GREY, [
        F("M3.500 10.500l15-4.500 1.300 3.800-13.800 5.200z"),
        F("M10 12.500a4.500 4.500 0 100 9 4.500 4.500 0 000-9z", YELLOW),
        L("M10 12.500v9M5.500 17h9M3 21.500h18M18.500 6l.600-1.500"),
    ]),
    "bridge": ("Braga Bridge", GREEN, [
        F("M2 15l4-2 3-5 3 4 3-4 3 5 4 2z"),
        L("M9 8v12M15 8v12M6 13v2M18 13v2"
          "M3 21c1.500-1 2.500-1 4 0s2.500 1 4 0 2.500-1 4 0 2.500 1 4 0 1.500-.700 2-.700"),
    ]),
    # the town
    "mill": ("Mill and stack", CORAL, [
        F("M17 5.500h3.500l.500 15.500h-4.500z"),
        F("M3 11h13.500v10H3z"),
        L("M6 13.500v2M9.500 13.500v2M13 13.500v2M6 17.500v2M9.500 17.500v2M13 17.500v2"
          "M2 21h20M16.500 8.500h4.200"),
    ]),
    "millnight": ("Mill at night", CORAL, [
        F("M17 6.500h3.500l.500 14.500h-4.500z"),
        F("M3 11h13.500v10H3z"),
        F("M5.300 13.500h2v2.300h-2zM8.800 13.500h2v2.300h-2zM12.300 13.500h2v2.300h-2z"
          "M5.300 17.300h2v2.300h-2zM12.300 17.300h2v2.300h-2z", YELLOW, sw=.7),
        F("M8.800 17.300h2V21h-2z", INK, sw=.7),
        F("M7.500 2a3.600 3.600 0 103.900 5.300A3.200 3.200 0 017.500 2z", YELLOW),
        L("M2 21h20"),
    ]),
    "townhall": ("Town hall and cupola", GREY, [
        F("M10.300 4.500h3.400V9h-3.400z", PAPER),
        F("M9.800 4.500a2.200 2.200 0 014.400 0z"),
        F("M4 12h16v9H4z"),
        F("M3 12l9-5 9 5z"),
        L("M8 15v6M12 15v6M16 15v6M3 21h18M12 2.300V1.200"),
    ]),
    "barn": ("Barn", CORAL, [
        F("M4 21v-9l3-4.500 5-2.500 5 2.500 3 4.500v9z"),
        F("M9.500 21v-5.500h5V21z", PAPER),
        L("M9.500 15.500l5 5.500M14.500 15.500l-5 5.500M11 9.500h2M2.500 21h19"),
    ]),
    # the land
    "cranberry": ("Cranberries", CORAL, [
        L("M8.500 11c0-3 2-5.500 5-6.500M16 9.700c0-2-.500-4-2.300-5.400"),
        F("M13.700 4.300c2.500-2 5.500-1.500 7 0-1.500 2-4.500 2.500-7 0z", GREEN),
        F("M8.500 11a4.500 4.500 0 100 9 4.500 4.500 0 000-9z"),
        F("M16.200 9.700a3.800 3.800 0 100 7.600 3.800 3.800 0 000-7.600z"),
        L("M6.300 14.500c.300-.900.900-1.400 1.700-1.600"),
    ]),
    "stonewall": ("Stone wall", GREY, [
        F("M3 20v-4h2v-3.500h2.500V10h5v2.500H17V16h4v4z"),
        L("M5 16h12M8 16v4M14 16v4M11 12.500V16M7.500 12.500h5M1.500 20h21"),
    ]),
    "hen": ("Rhode Island Red", CORAL, [
        L("M10.500 18V21M13.500 18V21M9.300 21h2.200M12.300 21h2.200"),
        F("M3.500 8c2 .500 3.500 2 5.500 2 2.500 0 4-1 4.800-3 .500-1.800 1.500-2.700 3-2.700"
          " 1.200 0 2 .900 2 2 0 1-.800 1.500-.800 2.500l.300 3.200c0 4-2.800 6.500-6.300 6.500"
          "-3.500 0-6-2.500-6.800-5.500z"),
        F("M18.700 6.300l2.300.800-2.500.900z", YELLOW),
        L("M15.300 4.600c-.200-1.300.900-1.800 1.300-.800.200-1.300 1.500-1.200 1.400.200"
          "M17 6.200h.01M8.500 12.500c1.500 2.200 4.300 2.200 5.800.500"),
    ]),
    "pine": ("Pine", GREEN, [
        F("M12 2.500l5 6.500h-2.500l4 5.500H5.500l4-5.500H7z"),
        L("M12 14.500V21M9 21h6"),
    ]),
    # the culture
    "azulejo": ("Azulejo tile", BLUE, [
        F("M4 4h16v16H4z"),
        F("M12 6l6 6-6 6-6-6z", PAPER),
        F("M12 9.800a2.200 2.200 0 100 4.400 2.200 2.200 0 000-4.400z"),
        L("M4 8a4 4 0 004-4M16 4a4 4 0 004 4M20 16a4 4 0 00-4 4M8 20a4 4 0 00-4-4"),
    ]),
    "bunting": ("Feast bunting", CORAL, [
        F("M2.800 6.400l3 1L4 12.200z", CORAL),
        F("M6.600 7.700l3.300.500L8 13.700z", YELLOW),
        F("M10.600 8.250h2.800L12 14.200z", BLUE),
        F("M14.100 8.200l3.300-.500L16 13.700z", GREEN),
        F("M18.200 7.400l3-1L20 12.200z", ORANGE),
        L("M2 6c6 3 14 3 20 0M5 17.500h.01M9.500 19h.01M14.500 19h.01M19 17.500h.01"),
    ]),
    "compass": ("Compass rose", YELLOW, [
        F("M12 5.500a6.500 6.500 0 100 13 6.500 6.500 0 000-13z", PAPER),
        F("M12 2l2.200 7.800L22 12l-7.800 2.200L12 22l-2.200-7.800L2 12l7.800-2.200z"),
        L("M12 12h.01"),
    ]),
    "spyglass": ("Spyglass", LAV, [
        G("rotate(-32 12 12)",
          F("M2.500 10h6.500v4H2.500z", PAPER),
          F("M9 9h6v6H9z"),
          F("M15 7.800h6.500v8.400H15z"),
          L("M17.500 7.800v8.400")),
    ]),
}

SECTIONS = [
    ("The sea", ["whale", "fluke", "schooner", "sailboat", "scallop", "quahog", "herring",
                 "gull", "lifering"]),
    ("The shore", ["lighthouse", "cannon", "bridge", "compass", "spyglass"]),
    ("Town and land", ["mill", "millnight", "townhall", "barn", "cranberry", "stonewall",
                       "hen", "pine"]),
    ("Culture", ["azulejo", "bunting"]),
]

CATS = [  # slug, label, colour, current icon file, proposed icon(s)
    ("all", "All", YELLOW, ["compass"]),
    ("nightlife", "Nightlife", CORAL, ["millnight"]),
    ("active", "Active", GREEN, ["sailboat", "pine"]),
    ("arts", "Arts", BLUE, ["azulejo"]),
    ("learn", "Learn", LAV, ["spyglass"]),
    ("seasonal", "Seasonal", ORANGE, ["cranberry", "scallop"]),
    ("fundraisers", "Fundraisers", YELLOW, ["lifering"]),
    ("community", "Community", GREY, ["townhall"]),
]

TOWNS = [  # config.TOWNS order; first guesses, the editors know the towns better
    ("New Bedford", "whale", "whaling port"),
    ("Fall River", "bridge", "Braga Bridge"),
    ("Dartmouth", "gull", "Padanaram harbor"),
    ("Fairhaven", "cannon", "Fort Phoenix"),
    ("Acushnet", "herring", "the river's herring run"),
    ("Westport", "stonewall", "farm walls"),
    ("Somerset", "schooner", "shipbuilding"),
    ("Swansea", "quahog", "Mount Hope Bay shellfish"),
    ("Freetown", "pine", "the state forest"),
    ("Mattapoisett", "lighthouse", "Ned's Point Light"),
    ("Marion", "sailboat", "Sippican Harbor"),
    ("Rochester", "barn", "farms and the country fair"),
    ("Wareham", "cranberry", "the bogs"),
    ("Tiverton", "scallop", "a guess; needs a better one"),
    ("Little Compton", "hen", "the Rhode Island Red"),
]


def body(name, colour=None):
    label, default, parts = ICONS[name]
    return "".join(parts).replace(C, colour or default)


def svg(name, size=24, colour=None, standalone=False):
    label = ICONS[name][0]
    ns = ' xmlns="http://www.w3.org/2000/svg"' if standalone else ""
    return (f'<svg{ns} width="{size}" height="{size}" viewBox="0 0 24 24" role="img" '
            f'aria-label="{label}">{body(name, colour)}</svg>')


def current(slug):
    text = (HERE.parent.parent / "reference" / "icons" / f"{slug}.svg").read_text("utf-8")
    return text.replace('width="24" height="24"', 'width="28" height="28"')


def tile(label, icon, selected=False):
    cls = "tile sel" if selected else "tile"
    return f'<div class="{cls}">{icon}<span>{label}</span></div>'


def roundel():
    """A collage in the manner of the reference roundels: two colours, packed in a circle."""
    import math
    out = [f'<circle cx="200" cy="200" r="196" fill="{PAPER}" stroke="{INK}" stroke-width="2"/>']

    def place(name, cx, cy, size, colour):
        s = size / 24
        out.append(f'<g transform="translate({cx - size / 2:.1f} {cy - size / 2:.1f}) '
                   f'scale({s:.3f})">{body(name, colour)}</g>')

    place("schooner", 200, 196, 130, BLUE)
    ring1 = ["whale", "lighthouse", "scallop", "townhall", "hen", "bridge", "cranberry", "mill"]
    for i, name in enumerate(ring1):
        a = math.radians(i * 45 - 90 + 22.5)
        place(name, 200 + 126 * math.cos(a), 200 + 126 * math.sin(a), 86,
              YELLOW if i % 2 else BLUE)
    ring2 = ["gull", "quahog", "compass", "herring", "pine", "lifering", "barn", "fluke"]
    for i, name in enumerate(ring2):
        a = math.radians(i * 45 - 90)
        place(name, 200 + 168 * math.cos(a), 200 + 168 * math.sin(a), 46,
              BLUE if i % 2 else YELLOW)
    return ('<svg width="400" height="400" viewBox="0 0 400 400" role="img" '
            'aria-label="South Coast roundel">' + "".join(out) + "</svg>")


def frieze():
    names = ["bridge", "mill", "townhall", "pine", "stonewall", "hen", "barn", "whale",
             "schooner", "gull", "cannon", "lighthouse", "sailboat", "cranberry"]
    return "".join(svg(n, 44) for n in names)


CSS = """
:root{--ink:#1A1A1A;--paper:#F6F1EE;--yellow:#FFEF6B;--grid:#C7D6DE;--rule:#A9C1CF;
--sans:'Bricolage Grotesque',system-ui,sans-serif;--mono:'IBM Plex Mono',Menlo,monospace}
*{box-sizing:border-box}
body{margin:0;background:#ECE6E0;color:var(--ink);font:400 12px/1.5 var(--mono);padding:16px}
.frame{max-width:1200px;margin:0 auto;background-color:var(--paper);border:2px solid var(--ink);
border-radius:24px;padding:40px 64px 56px;background-image:linear-gradient(var(--grid) 1px,transparent 1px),
linear-gradient(90deg,var(--grid) 1px,transparent 1px);background-size:28px 28px}
h1{font:800 46px/48px var(--sans);letter-spacing:-.03em;margin:0 0 8px}
h2{font:500 11px/28px var(--mono);letter-spacing:.1em;text-transform:uppercase;
border-bottom:2px solid var(--ink);margin:44px 0 16px}
h3{font:500 10px/1 var(--mono);letter-spacing:.1em;text-transform:uppercase;margin:20px 0 8px;opacity:.75}
p{max-width:720px;margin:0 0 12px}
.bank{display:grid;grid-template-columns:repeat(auto-fill,minmax(118px,1fr));gap:10px}
.cell{background:var(--paper);border:1px solid var(--ink);padding:12px 8px 8px;text-align:center}
.cell svg{display:block;margin:0 auto 8px}
.cell small{display:block;font-size:9px;text-transform:uppercase;letter-spacing:.04em}
.sizes{display:flex;gap:6px;justify-content:center;align-items:flex-end;margin-bottom:6px}
.sizes svg{margin:0}
.tiles{display:grid;grid-template-columns:repeat(8,1fr);gap:8px;max-width:760px}
.tile{height:66px;background:var(--paper);border:1px solid var(--ink);display:flex;flex-direction:column;
align-items:center;justify-content:center;gap:6px}
.tile.sel{background:var(--yellow)}
.tile span{font:400 9px/1 var(--mono);text-transform:uppercase;letter-spacing:.04em}
.towns{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:10px}
.town{display:flex;gap:12px;align-items:center;background:var(--paper);border:1px solid var(--ink);padding:8px 12px}
.town b{font:700 15px/1.2 var(--sans);display:block}
.town small{font-size:10px;opacity:.8}
.chip{display:inline-flex;align-items:center;gap:5px;border:1px solid var(--ink);padding:2px 6px 2px 4px;
font:400 10px/1.4 var(--mono);text-transform:uppercase;letter-spacing:.04em;background:var(--paper)}
.row{display:flex;gap:24px;flex-wrap:wrap;align-items:flex-start}
.card{display:flex;width:460px;min-height:96px;border:1px solid var(--ink);background:var(--paper)}
.card .date{width:104px;background:var(--yellow);display:flex;flex-direction:column;align-items:center;justify-content:center}
.card .date b{font:700 15px/1.3 var(--sans)}
.card .body{flex:1;padding:12px 14px;min-width:0}
.card .body b{font:700 15px/1.3 var(--sans);display:block}
.card .body span{display:block;font-size:11px;margin-bottom:6px}
.card .body .chip{display:inline-flex;margin:0;font-size:10px}
.card .band{width:28px;display:flex;align-items:center;justify-content:center}
.card .band i{font:400 10px/1 var(--mono);font-style:normal;text-transform:uppercase;letter-spacing:.04em;
writing-mode:vertical-rl;transform:rotate(180deg)}
.empty{width:300px;border:1px solid var(--ink);background:var(--paper);padding:20px;text-align:center}
.empty b{font:700 16px/1.3 var(--sans);display:block;margin:8px 0 4px}
.pin{position:relative;width:60px;height:76px}
.seal{display:inline-flex;align-items:center;gap:8px;font-size:9px;text-transform:uppercase;letter-spacing:.04em}
.frieze{display:flex;justify-content:space-between;align-items:flex-end;border-bottom:2px solid var(--rule);
padding:0 4px;margin-top:8px}
.frieze svg{display:block;margin-bottom:-3px}
.foot{font-size:11px;padding-top:10px}
.stickers{display:flex;gap:18px;align-items:center}
.note{font-size:10px;opacity:.75;margin-top:8px}
"""


def page():
    h = []
    h.append("<h1>South Coast icons</h1>")
    h.append("<p>First contact sheet, 29 November 2026. Original drawings on the category "
             "icons' 24 unit grid: flat fills from the palette, ink outlines at 1.4. "
             "Everything here is a first pass to react to; nothing is on the site.</p>")

    h.append("<h2>1. The motif bank</h2>")
    h.append("<p>Each mark at 56 px, then at the tile's 28 and a chip's 16.</p>")
    for title, names in SECTIONS:
        h.append(f"<h3>{title}</h3><div class='bank'>")
        for n in names:
            h.append(f"<div class='cell'>{svg(n, 56)}<div class='sizes'>{svg(n, 28)}{svg(n, 16)}"
                     f"</div><small>{ICONS[n][0]}</small></div>")
        h.append("</div>")

    h.append("<h2>2. Category tiles</h2>")
    h.append("<h3>Now</h3><div class='tiles'>")
    for i, (slug, label, colour, _) in enumerate(CATS):
        h.append(tile(label, current(slug), i == 0))
    h.append("</div><h3>Proposed</h3><div class='tiles'>")
    for i, (slug, label, colour, opts) in enumerate(CATS):
        h.append(tile(label, svg(opts[0], 28, colour), i == 0))
    h.append("</div><h3>Alternates, and a selected tile on yellow</h3><div class='tiles'>")
    alts = [("Active", "pine", GREEN, False), ("Seasonal", "scallop", ORANGE, False),
            ("Nightlife", "millnight", CORAL, True), ("Arts", "azulejo", BLUE, True),
            ("Community", "townhall", GREY, True), ("Learn", "spyglass", LAV, True)]
    for label, n, colour, sel in alts:
        h.append(tile(label, svg(n, 28, colour), sel))
    h.append("</div><p class='note'>Fundraisers is yellow, so its life ring vanishes on a "
             "selected tile unless the ring keeps its coral; shown in coral in the bank.</p>")

    h.append("<h2>3. Town marks</h2>")
    h.append("<p>One mark per town, in the fifteen towns' order. The assignments are first "
             "guesses for the editors to correct.</p><div class='towns'>")
    for town, n, why in TOWNS:
        h.append(f"<div class='town'>{svg(n, 40)}<div><b>{town}</b><small>{why}</small></div></div>")
    h.append("</div>")

    h.append("<h2>4. In use</h2><div class='row'>")
    h.append("<div><h3>Town chip on an upcoming card</h3><div class='card'>"
             "<div class='date'><b>FRI DEC 4</b><span>7:00 PM</span></div>"
             "<div class='body'><b>Placeholder harbor concert</b><span>Zeiterion Performing Arts Center</span>"
             f"<span class='chip'>{svg('whale', 16)}New Bedford</span></div>"
             f"<div class='band' style='background:{CORAL}'><i>Nightlife</i></div></div>"
             "<div class='card' style='margin-top:10px'>"
             "<div class='date'><b>SAT DEC 5</b><span>10:00 AM</span></div>"
             "<div class='body'><b>Placeholder bog walk</b><span>A Wareham land trust</span>"
             f"<span class='chip'>{svg('cranberry', 16)}Wareham</span></div>"
             f"<div class='band' style='background:{GREEN}'><i>Active</i></div></div></div>")
    h.append("<div><h3>Empty state</h3><div class='empty'>" + svg("gull", 72) +
             "<b>Nothing on the tide just now</b>No listings match that town and category. "
             "Try all towns.</div></div>")
    h.append("<div><h3>Town-centre pin</h3><svg width='60' height='76' viewBox='0 0 30 38'>"
             f"<path d='M15 37C9 28 2 22 2 14a13 13 0 0126 0c0 8-7 14-13 23z' fill='{PAPER}' "
             f"stroke='{INK}' stroke-width='1.2' stroke-dasharray='3 2'/>"
             f"<g transform='translate(6.500 5.500) scale(.71)'>{body('lighthouse')}</g></svg>"
             "<h3>Provenance seal</h3><span class='seal'>"
             "<svg width='34' height='34' viewBox='0 0 24 24'>"
             f"<circle cx='12' cy='12' r='10.500' fill='{PAPER}' stroke='{INK}' stroke-width='1'/>"
             f"<circle cx='12' cy='12' r='8.300' fill='none' stroke='{INK}' stroke-width='.600' stroke-dasharray='1 1.200'/>"
             f"<g transform='translate(5.400 5.400) scale(.55)'>{body('spyglass', YELLOW)}</g></svg>"
             "Read by a person</span></div>")
    h.append("<div><h3>Hero stickers, by season</h3><div class='stickers'>" +
             svg("cranberry", 64) + svg("bunting", 64) + svg("scallop", 64) + "</div></div>")
    h.append("</div>")
    h.append("<h3>Footer frieze: the coverage area along the rule</h3>"
             f"<div class='frieze'>{frieze()}</div>"
             "<div class='foot'>Every listing is read by a person before it lands here.</div>")

    h.append("<h2>5. The roundel</h2>")
    h.append("<p>The reference collages, redrawn with our own marks in two colours. For the "
             "About page, a social image, or a favicon study.</p>")
    h.append(f"<div class='row'>{roundel()}</div>")

    fonts = ("https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,700;"
             "12..96,800&family=IBM+Plex+Mono:wght@400;500&display=swap")
    return ("<!doctype html><html lang='en'><head><meta charset='utf-8'>"
            "<meta name='viewport' content='width=device-width,initial-scale=1'>"
            "<meta name='robots' content='noindex'><title>South Coast icons: contact sheet</title>"
            f"<link rel='stylesheet' href='{fonts}'><style>{CSS}</style></head>"
            f"<body><div class='frame'>{''.join(h)}</div></body></html>")


def main():
    out = HERE / "svg"
    out.mkdir(exist_ok=True)
    for name in ICONS:
        (out / f"{name}.svg").write_text(svg(name, standalone=True) + "\n", "utf-8")
    (HERE / "index.html").write_text(page(), "utf-8")
    print(f"{len(ICONS)} icons, index.html")


if __name__ == "__main__":
    main()
