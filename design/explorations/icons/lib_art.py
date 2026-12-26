"""South Coast library: the artwork (26 December 2026).

Larger pieces composed from the marks in lib_marks.py: stickers, seals, town stamps, map
pins, scenes, roundels, friezes, dividers and repeat patterns. Nothing here is drawn by
hand a second time; change a mark and every piece that uses it follows.

ITEMS is a list of dicts: id, label, group, w, h (the viewBox), inner (the markup), tags,
and show (the width it is shown at on the library page). Seals and stamps carry live text
in the site's two typefaces, so a standalone file needs those fonts installed or loaded.
"""
import math

from make_icons import TOWNS
from lib_marks import (BLUE, CORAL, GREEN, GREY, INK, LAV, MARKS, ORANGE, PAPER, YELLOW, body, n)

RULE = "#A9C1CF"
SANS = "'Bricolage Grotesque',system-ui,sans-serif"
MONO = "'IBM Plex Mono',Menlo,monospace"
ITEMS = []


def add(id, label, group, w, h, inner, tags, show):
    ITEMS.append(dict(id=id, label=label, group=group, w=w, h=h, inner=inner, tags=tags, show=show))


def place(name, x, y, size, colour=None):
    """A mark with its top left corner at x, y."""
    return (f'<g transform="translate({n(x)} {n(y)}) scale({n(size / 24)})">'
            f'{body(name, colour)}</g>')


def stand(name, x, ground, size, colour=None):
    """A mark centred on x with the grid's ground line (y 21) on the ground."""
    return place(name, x - size / 2, ground - size * 21 / 24, size, colour)


def ink(d, w=1.6, fill="none"):
    return (f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def name_of(mark):
    return MARKS[mark][0]


# ------------------------------------------------------------------ stickers

def _shape(kind, cx, cy):
    if kind == "circle":
        return f'<circle cx="{cx}" cy="{cy}" r="40"'
    if kind == "square":
        return f'<rect x="{cx - 40}" y="{cy - 40}" width="80" height="80"'
    if kind == "burst":
        pts = []
        for i in range(24):
            r = 42 if i % 2 == 0 else 35.5
            a = math.pi * i / 12 - math.pi / 2
            pts.append(f"{n(cx + r * math.cos(a))},{n(cy + r * math.sin(a))}")
        return f'<polygon points="{" ".join(pts)}"'
    lobes, base = 14, 35  # rosette: a scalloped round
    r = base * math.sin(math.pi / lobes)
    d = []
    for i in range(lobes + 1):
        a = 2 * math.pi * i / lobes - math.pi / 2
        x, y = n(cx + base * math.cos(a)), n(cy + base * math.sin(a))
        d.append(f"M{x} {y}" if i == 0 else f"A{n(r)} {n(r)} 0 0 1 {x} {y}")
    return f'<path d="{"".join(d)}z"'


def sticker(mark, kind, fill, size=50):
    back = _shape(kind, 50, 50) + f' fill="{INK}"/>'
    face = (_shape(kind, 46, 46) + f' fill="{fill}" stroke="{INK}" stroke-width="2" '
            'stroke-linejoin="round"/>')
    return back + face + place(mark, 46 - size / 2, 46 - size / 2, size)


STICKERS = [
    ("whale", "circle", YELLOW), ("scallop", "rosette", BLUE), ("lighthouse", "square", YELLOW),
    ("schooner", "circle", CORAL), ("galo", "burst", YELLOW), ("cranberry", "rosette", PAPER),
    ("pumpkin", "circle", GREEN), ("lobster", "burst", BLUE), ("bandstand", "square", LAV),
    ("snowflake", "rosette", GREY), ("sun", "burst", ORANGE), ("bunting", "circle", PAPER),
]
for _mark, _kind, _fill in STICKERS:
    add(f"sticker-{_mark}", f"{name_of(_mark)} sticker", "Stickers", 96, 96,
        sticker(_mark, _kind, _fill, 54 if _kind == "square" else 50),
        f"sticker hero badge {_kind} {MARKS[_mark][3]}", 96)


# --------------------------------------------------------------------- seals

def seal(id, top, bottom, mark, colour=None):
    style = (f'font-family="{MONO}" font-size="8.500" font-weight="500" letter-spacing="1.200" '
             f'fill="{INK}" text-anchor="middle" style="text-transform:uppercase"')
    return (
        f'<circle cx="60" cy="60" r="56" fill="{PAPER}" stroke="{INK}" stroke-width="2"/>'
        f'<circle cx="60" cy="60" r="35" fill="none" stroke="{INK}" stroke-width="1.200"/>'
        f'<path id="{id}-t" d="M17 60A43 43 0 01103 60" fill="none"/>'
        f'<path id="{id}-b" d="M10.500 60A49.500 49.500 0 00109.500 60" fill="none"/>'
        f'<text {style}><textPath href="#{id}-t" startOffset="50%">{top}</textPath></text>'
        f'<text {style}><textPath href="#{id}-b" startOffset="50%">{bottom}</textPath></text>'
        f'<circle cx="13.500" cy="60" r="1.500" fill="{INK}"/>'
        f'<circle cx="106.500" cy="60" r="1.500" fill="{INK}"/>'
        + place(mark, 38, 38, 44, colour))


SEALS = [
    ("seal-read", "Read by a person", "Slack Tide", "spyglass", YELLOW, "provenance approved"),
    ("seal-venue", "Posted by the venue", "Slack Tide", "marquee", None, "provenance source"),
    ("seal-organizer", "Verified organizer", "Slack Tide", "compass", None, "provenance trusted"),
    ("seal-coast", "South Coast", "Mass. and R.I.", "whale", None, "about footer region"),
    ("seal-events", "Slack Tide", "South Coast events", "schooner", None, "about footer social"),
]
for _id, _top, _bottom, _mark, _colour, _tags in SEALS:
    add(_id, f"{_top} seal", "Seals", 120, 120, seal(_id, _top, _bottom, _mark, _colour),
        f"seal stamp round {_tags}", 120)


# -------------------------------------------------------------------- stamps

def perforated(x0, y0, x1, y1, pitch=8, r=2.4):
    """A rectangle with a postage stamp's bitten edge, traced clockwise."""
    d = [f"M{x0} {y0}"]
    for ax, ay, bx, by in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
        length = abs(bx - ax) + abs(by - ay)
        count = round(length / pitch)
        ux, uy = (bx - ax) / length, (by - ay) / length
        for i in range(count):
            m = length / count * (i + .5)
            mx, my = ax + ux * m, ay + uy * m
            d.append(f"L{n(mx - ux * r)} {n(my - uy * r)}"
                     f"A{r} {r} 0 0 0 {n(mx + ux * r)} {n(my + uy * r)}")
        d.append(f"L{bx} {by}")
    return "".join(d) + "z"


def stamp(town, state, mark, panel):
    return (
        f'<path d="{perforated(4, 4, 92, 116)}" fill="{PAPER}" stroke="{INK}" stroke-width="1.400" '
        'stroke-linejoin="round"/>'
        f'<rect x="11" y="11" width="74" height="66" fill="{panel}" stroke="{INK}" stroke-width="1.200"/>'
        + place(mark, 22, 18, 52) +
        f'<text x="48" y="93" text-anchor="middle" font-family="{SANS}" font-weight="700" '
        f'font-size="9.500" letter-spacing="-.200" fill="{INK}">{town}</text>'
        f'<text x="48" y="105" text-anchor="middle" font-family="{MONO}" font-size="5.200" '
        f'letter-spacing=".600" fill="{INK}" style="text-transform:uppercase">{state}</text>')


RHODE_ISLAND = {"Tiverton", "Little Compton"}
PANELS = {"whale": YELLOW, "bridge": YELLOW, "gull": BLUE, "cannon": GREEN, "herring": YELLOW,
          "stonewall": GREEN, "schooner": CORAL, "quahog": YELLOW, "pine": YELLOW,
          "lighthouse": BLUE, "sailboat": BLUE, "barn": YELLOW, "cranberry": GREEN,
          "scallop": BLUE, "hen": YELLOW, "dragger": YELLOW, "battleship": BLUE,
          "grapes": YELLOW, "osprey": BLUE}
# second guesses the new marks make possible; the editors know the towns better
ALTERNATES = [
    ("New Bedford", "dragger", "the fishing fleet"),
    ("Fall River", "battleship", "Battleship Cove"),
    ("Westport", "grapes", "the vineyards"),
    ("Tiverton", "osprey", "the Sakonnet River; still a guess"),
]
for _town, _mark, _why in list(TOWNS) + ALTERNATES:
    _state = "Rhode Island" if _town in RHODE_ISLAND else "Massachusetts"
    _slug = _town.lower().replace(" ", "-")
    add(f"stamp-{_slug}-{_mark}", f"{_town}: {name_of(_mark).lower()}", "Town stamps", 96, 120,
        stamp(_town, _state, _mark, PANELS[_mark]), f"stamp town mark {_town.lower()} {_why}", 112)


# ---------------------------------------------------------------------- pins

PIN = "M15 37C9 28 2 22 2 14a13 13 0 0126 0c0 8-7 14-13 23z"


def town_pin(mark):
    return (f'<path d="{PIN}" fill="{PAPER}" stroke="{INK}" stroke-width="1.200" '
            f'stroke-dasharray="3 2"/>' + place(mark, 6.5, 5.5, 17))


def category_pin(mark, colour):
    return (f'<path d="{PIN}" fill="{INK}" transform="translate(1.500 1.500)"/>'
            f'<path d="{PIN}" fill="{colour}" stroke="{INK}" stroke-width="1.200"/>'
            + place(mark, 6.5, 5.5, 17, PAPER))


CATEGORY_PINS = [("Nightlife", "millnight", CORAL), ("Active", "sailboat", GREEN),
                 ("Arts", "azulejo", BLUE), ("Learn", "spyglass", LAV),
                 ("Seasonal", "cranberry", ORANGE), ("Fundraisers", "lifering", YELLOW),
                 ("Community", "townhall", GREY)]
for _cat, _mark, _colour in CATEGORY_PINS:
    add(f"pin-{_cat.lower()}", f"{_cat} pin", "Map pins", 32, 40, category_pin(_mark, _colour),
        f"pin map category {_cat.lower()}", 48)
for _town, _mark in (("New Bedford", "whale"), ("Fall River", "bridge"), ("Fairhaven", "cannon"),
                     ("Mattapoisett", "lighthouse"), ("Wareham", "cranberry"),
                     ("Little Compton", "hen")):
    add(f"pin-{_town.lower().replace(' ', '-')}", f"{_town} town pin", "Map pins", 32, 40,
        town_pin(_mark), f"pin map town centre dashed {_town.lower()}", 48)


# -------------------------------------------------------------------- scenes

def sea(y, fill=BLUE, width=240, height=150):
    return ink(f"M0 {y}q10-6 20 0" + "t20 0" * (width // 20 - 1) + f"V{height}H0z", 1.6, fill)


def land(y, fill, width=240, height=150):
    return (f'<rect x="0" y="{y}" width="{width}" height="{height - y}" fill="{fill}"/>'
            + ink(f"M0 {y}h{width}"))


def ripple(x, y):
    return ink(f"M{x} {y}q5-4 10 0t10 0")


def bird(x, y, s=5):
    return ink(f"M{x} {y}q{s}-{s + 1} {2 * s} 0q{s}-{s + 1} {2 * s} 0")


def flags(y, width=240, flag=20, drop=17):
    colours = [CORAL, YELLOW, BLUE, GREEN, ORANGE, LAV]
    out = [ink(f"M0 {y}h{width}", 1.4)]
    for i in range(width // flag):
        x = i * flag
        out.append(ink(f"M{x + 2} {y}h{flag - 4}l-{(flag - 4) / 2:g} {drop}z", 1.4,
                       colours[i % len(colours)]))
    return "".join(out)


SCENES = [
    ("scene-tide", "Nothing on the tide", "empty state gull piling water quiet", [
        place("sun", 178, 10, 44),
        stand("buoy", 44, 112, 42),
        place("gull", 72, 26, 96),
        sea(106), ripple(24, 128), ripple(150, 134), ripple(92, 142), ripple(196, 122),
    ]),
    ("scene-harbor", "Harbor", "harbor schooner lighthouse fleet waterfront about", [
        bird(112, 30), bird(140, 46, 4),
        ink("M148 106c8-13 24-19 44-19s36 6 44 19z", 1.6, GREEN),
        stand("lighthouse", 192, 90, 64),
        stand("schooner", 92, 107, 84),
        stand("dragger", 28, 108, 44),
        sea(104), stand("fluke", 128, 128, 40), ripple(40, 130), ripple(196, 136),
    ]),
    ("scene-farm", "Farm", "farm barn field westport rochester little compton", [
        place("sun", 192, 8, 40),
        land(116, GREEN),
        stand("barn", 62, 116, 92), stand("pine", 132, 116, 72), stand("pine", 160, 116, 52),
        stand("stonewall", 206, 116, 60),
        stand("sunflower", 26, 140, 40), stand("hen", 120, 142, 34), stand("pumpkin", 176, 144, 30),
    ]),
    ("scene-milltown", "Mill town at night", "town mill night fall river new bedford nightlife", [
        ink("M150 16h.01M186 30h.01M214 12h.01M128 34h.01M232 44h.01", 2.6),
        land(118, GREY),
        stand("millnight", 66, 118, 104), stand("tripledecker", 150, 118, 76),
        stand("steeple", 208, 118, 64),
    ]),
    ("scene-feast", "Feast on the common", "feast festival bandstand bunting summer music", [
        flags(8),
        land(122, GREEN),
        stand("bandstand", 120, 122, 100),
        stand("streetlamp", 30, 122, 60), stand("streetlamp", 210, 122, 60),
        stand("accordion", 66, 144, 34), stand("drum", 176, 144, 34),
    ]),
    ("scene-bog", "Bog at harvest", "cranberry bog fall harvest wareham seasonal", [
        place("leaf", 150, 10, 30), place("leaf", 172, 48, 20),
        land(100, GREEN),
        stand("farmstand", 58, 100, 84), stand("pumpkin", 126, 100, 40),
        stand("pine", 206, 100, 70),
        sea(114, CORAL),
        ink("M20 128h.01M44 138h.01M70 126h.01M96 140h.01M118 130h.01M196 128h.01M218 140h.01"
            "M30 144h.01M176 142h.01M230 124h.01", 3.4),
        place("cranberry", 136, 114, 34),
    ]),
    ("scene-stroll", "Winter stroll", "winter holiday stroll downtown december seasonal", [
        place("snowflake", 128, 12, 22), place("snowflake", 186, 34, 15),
        place("snowflake", 18, 14, 17), place("snowflake", 222, 8, 13),
        land(120, GREY),
        stand("storefront", 76, 120, 100), stand("streetlamp", 160, 120, 76),
        stand("pine", 212, 120, 64),
        place("wreath", 149, 93, 22),
    ]),
]
for _id, _label, _tags, _parts in SCENES:
    add(_id, _label, "Scenes", 240, 150, "".join(_parts), f"scene spot illustration {_tags}", 240)


# ------------------------------------------------------------------ roundels

def roundel(centre, ring1, ring2, a, b):
    out = [f'<circle cx="200" cy="200" r="196" fill="{PAPER}" stroke="{INK}" stroke-width="2"/>',
           place(centre, 135, 131, 130, a)]
    for i, name in enumerate(ring1):
        t = math.radians(i * 45 - 67.5)
        out.append(place(name, 200 + 126 * math.cos(t) - 43, 200 + 126 * math.sin(t) - 43, 86,
                         b if i % 2 else a))
    for i, name in enumerate(ring2):
        t = math.radians(i * 45 - 90)
        out.append(place(name, 200 + 168 * math.cos(t) - 23, 200 + 168 * math.sin(t) - 23, 46,
                         a if i % 2 else b))
    return "".join(out)


ROUNDELS = [
    ("roundel-coast", "South Coast roundel", "schooner",
     ["whale", "lighthouse", "scallop", "townhall", "hen", "bridge", "cranberry", "mill"],
     ["gull", "quahog", "compass", "herring", "pine", "lifering", "barn", "fluke"], BLUE, YELLOW),
    ("roundel-harbor", "Harbor roundel", "dragger",
     ["anchor", "buoy", "lobster", "wheel", "crab", "pier", "seal", "wave"],
     ["starfish", "heron", "turbine", "horseshoecrab", "umbrella", "osprey", "beachrose",
      "cattails"], BLUE, CORAL),
    ("roundel-farm", "Farm roundel", "barn",
     ["tractor", "pumpkin", "cow", "sunflower", "farmstand", "apple", "beehive", "corn"],
     ["leaf", "grapes", "hen", "pine", "stonewall", "cranberry", "tulip", "seedling"],
     GREEN, ORANGE),
    ("roundel-town", "Town roundel", "bandstand",
     ["marquee", "tripledecker", "steeple", "carousel", "storefront", "galo", "train",
      "streetlamp"],
     ["accordion", "pint", "guitarra", "coffee", "bicycle", "drum", "masks", "icecream"],
     CORAL, YELLOW),
]
for _id, _label, _centre, _r1, _r2, _a, _b in ROUNDELS:
    add(_id, _label, "Roundels", 400, 400, roundel(_centre, _r1, _r2, _a, _b),
        "roundel collage about social image two colours", 230)


# ------------------------------------------------------------------- friezes

def frieze(names):
    width = 30 * len(names)
    rule = f'<path d="M0 22h{width}" fill="none" stroke="{RULE}" stroke-width="1.500"/>'
    return rule + "".join(place(x, i * 30 + 3, 1, 24) for i, x in enumerate(names))


FRIEZES = [
    ("frieze-coast", "The coverage area", ["bridge", "mill", "townhall", "pine", "stonewall",
                                           "hen", "barn", "whale", "schooner", "gull", "cannon",
                                           "lighthouse", "sailboat", "cranberry"]),
    ("frieze-harbor", "Along the harbor", ["pier", "dragger", "buoy", "schooner", "lighthouse",
                                           "sailboat", "gull", "battleship", "turbine", "bridge",
                                           "heron", "cattails", "umbrella", "seal"]),
    ("frieze-town", "Down the main street", ["mill", "tripledecker", "steeple", "townhall",
                                             "streetlamp", "marquee", "storefront", "bandstand",
                                             "carousel", "bicycle", "train", "millnight",
                                             "streetlamp", "tripledecker"]),
    ("frieze-farm", "Out past the farms", ["barn", "tractor", "stonewall", "pine", "farmstand",
                                           "beehive", "hen", "sunflower", "pumpkin", "tulip",
                                           "seedling", "pine", "stonewall", "barn"]),
]
for _id, _label, _names in FRIEZES:
    add(_id, _label, "Friezes", 30 * len(_names), 26, frieze(_names),
        "frieze footer rule strip skyline", 30 * len(_names) * 2)


# ------------------------------------------------------------------ dividers

def _wave_rule():
    return ink("M0 12q6-7 12 0" + "t12 0" * 39, 1.6)


def _rope():
    twists = "".join(f"M{x} 17l6-10" for x in range(4, 470, 10))
    return (f'<path d="M3 7h474v10H3z" fill="{ORANGE}" stroke="{INK}" stroke-width="1.400" '
            'stroke-linejoin="round"/>' + ink(twists, 1.4))


def _staff():
    ticks = "".join(f"M{x} 18v-{12 if x % 40 == 0 else 6}" for x in range(0, 481, 8))
    return ink("M0 18h480" + ticks, 1.4)


def _lights():
    out = [ink("M0 6q20 12 40 0" + "t40 0" * 11, 1.4)]
    for i in range(24):
        x = 10 + 20 * i
        y = 9 + (3 if i % 2 == 0 else 0)  # the string sags between its posts
        fill = [YELLOW, CORAL, BLUE, GREEN][i % 4]
        out.append(f'<circle cx="{x}" cy="{y + 3}" r="3.200" fill="{fill}" stroke="{INK}" '
                   'stroke-width="1.200"/>')
    return "".join(out)


DIVIDERS = [
    ("divider-wave", "Wave rule", _wave_rule(), "water sea line"),
    ("divider-rope", "Rope", _rope(), "rope line dock nautical"),
    ("divider-bunting", "Bunting", flags(3, 480, 16, 16), "flags feast festival"),
    ("divider-lights", "String lights", _lights(), "lights night feast nightlife"),
    ("divider-staff", "Tide staff", _staff(), "ruler gauge ticks tide"),
]
for _id, _label, _inner, _tags in DIVIDERS:
    add(_id, _label, "Dividers", 480, 24, _inner, f"divider rule border {_tags}", 720)


# ------------------------------------------------------------------ patterns

def pattern(id, tw, th, tile, ground):
    return (f'<defs><pattern id="{id}-tile" width="{tw}" height="{th}" '
            f'patternUnits="userSpaceOnUse">{tile}</pattern></defs>'
            f'<rect width="240" height="120" fill="{ground}"/>'
            f'<rect width="240" height="120" fill="url(#{id}-tile)"/>'
            f'<rect x=".700" y=".700" width="238.600" height="118.600" fill="none" stroke="{INK}" '
            'stroke-width="1.400"/>')


def _berry(x, y):
    return (f'<circle cx="{x}" cy="{y}" r="3.200" fill="{CORAL}" stroke="{INK}" stroke-width="1.200"/>'
            + ink(f"M{x - 1.5} {y - .6}q.3-1 1.300-1.300", .9))


PATTERNS = [
    ("pattern-waves", "Waves", 24, 12, ink("M0 6q6-7 12 0t12 0", 1.4), BLUE, "water sea"),
    ("pattern-scales", "Scallop scales", 24, 24,
     ink("M0 0a12 12 0 0024 0M-12 12a12 12 0 0024 0M12 12a12 12 0 0024 0", 1.4), ORANGE,
     "shell fish scale"),
    ("pattern-azulejo", "Azulejo", 24, 24,
     f'<g transform="translate(-6 -6) scale(1.500)">{body("azulejo")}</g>', BLUE,
     "portuguese tile"),
    ("pattern-net", "Net", 16, 16,
     ink("M0 0l16 16M16 0L0 16", 1.1) + "".join(
         f'<circle cx="{x}" cy="{y}" r="1.600" fill="{PAPER}" stroke="{INK}" stroke-width=".900"/>'
         for x, y in ((0, 0), (16, 0), (0, 16), (16, 16), (8, 8))), GREEN, "fishing mesh"),
    ("pattern-shingles", "Cedar shingles", 24, 16,
     ink("M0 0h24M0 8h24M6 0v8M18 0v8M0 8v8M12 8v8M24 8v8", 1.2), GREY, "house siding shakes"),
    ("pattern-bog", "Cranberry bog", 24, 24,
     _berry(6, 7) + _berry(18, 19) + ink("M18 6.500h.01M6 18.500h.01", 1.6), GREEN,
     "berries dots harvest"),
    ("pattern-awning", "Awning stripe", 16, 16,
     f'<rect width="8" height="16" fill="{CORAL}"/>' + ink("M0 0v16M8 0v16M16 0v16", 1.2), PAPER,
     "stripes market storefront"),
    ("pattern-gulls", "Gulls", 28, 24,
     ink("M3 8q3-4 6 0q3-4 6 0M17 20q2.500-3.500 5 0q2.500-3.500 5 0", 1.3), YELLOW, "birds sky"),
]
for _id, _label, _tw, _th, _tile, _ground, _tags in PATTERNS:
    add(_id, f"{_label} pattern", "Patterns", 240, 120, pattern(_id, _tw, _th, _tile, _ground),
        f"pattern repeat background fill {_tags}", 240)


GROUPS = [
    ("Stickers", "m", "A mark on a backing with the buttons' ink offset: for the hero, a "
                      "season, or a badge on a card."),
    ("Seals", "m", "Round stamps for the provenance line and the footer. The lettering is "
                   "live text in IBM Plex Mono."),
    ("Town stamps", "m", "One postage stamp per town with its mark from the first sheet, and "
                         "four second guesses that the new marks make possible."),
    ("Map pins", "s", "Category pins filled in the category colour, and the dashed "
                      "town-centre pin carrying the town's mark."),
    ("Scenes", "l", "Small compositions for empty states, the About page and section openers."),
    ("Roundels", "l", "The reference collages in our own marks, two colours each."),
    ("Friezes", "wide", "Marks standing along the blue rule, for the footer."),
    ("Dividers", "wide", "Rules to stand between sections."),
    ("Patterns", "l", "Repeat tiles for an empty image cell, a footer band or a social image."),
]


def svg(item, standalone=False, width=None):
    ns = ' xmlns="http://www.w3.org/2000/svg"' if standalone else ""
    width = width or item["show"]
    height = round(width * item["h"] / item["w"], 1)
    return (f'<svg{ns} width="{n(width)}" height="{n(height)}" viewBox="0 0 {item["w"]} {item["h"]}" '
            f'role="img" aria-label="{item["label"]}">{item["inner"]}</svg>')
