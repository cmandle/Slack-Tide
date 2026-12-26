"""South Coast library: the marks (26 December 2026).

The first contact sheet's 24 marks stay where they were drawn, in make_icons.py. This
file adds the rest in the same hand: the 24 unit grid, flat palette fills, ink outlines
at 1.4, round joins. make_library.py reads MARKS and GROUPS from here.

A mark is (label, default colour, parts, tags). The placeholder C in a part is the
mark's main colour, so the library page can recolour it.
"""
import re
from pathlib import Path

from make_icons import (BLUE, C, CORAL, F, G, GREEN, GREY, ICONS as FIRST, INK, L, LAV,
                        ORANGE, PAPER, YELLOW)

HERE = Path(__file__).parent
REFERENCE_ICONS = HERE.parent.parent / "reference" / "icons"


def n(v):
    return f"{v:.3f}".rstrip("0").rstrip(".")


def El(cx, cy, rx, ry, fill=C, sw=1.4):
    """An ellipse as a path, so every shape in a mark is the same element."""
    d = (f"M{n(cx - rx)} {n(cy)}a{n(rx)} {n(ry)} 0 1 0 {n(2 * rx)} 0"
         f"a{n(rx)} {n(ry)} 0 1 0 {n(-2 * rx)} 0z")
    return F(d, fill, sw=sw)


def Ci(cx, cy, r, fill=C, sw=1.4):
    return El(cx, cy, r, r, fill, sw)


def R(x, y, w, h, fill=C, sw=1.4):
    return F(f"M{n(x)} {n(y)}h{n(w)}v{n(h)}h{n(-w)}z", fill, sw=sw)


def Lc(d, colour, sw=1.4):
    """A line in a colour other than ink (an eye on an ink body)."""
    return (f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def B(d, colour=C, w=1.4):
    """A band: a coloured line with the 1.4 ink outline on both sides (anchor, neck, handle)."""
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{n(w + 2.8)}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{n(w)}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def wave(y):
    return L(f"M3 {n(y)}c1.5-1 2.5-1 4 0s2.5 1 4 0 2.5-1 4 0 2.5 1 4 0 1.5-.7 2-.7")


def water(y):
    return F(f"M2 {n(y)}c1.7-1 2.8-1 4.5 0s2.8 1 4.5 0 2.8-1 4.5 0 2.8 1 4.5 0 1.5-.6 2-.7"
             "V22.5H2z", BLUE)


def around(cx, cy, step, *parts, start=0, count=None):
    """The same parts repeated round a centre (petals, blades, rays)."""
    count = count or round(360 / step)
    return [G(f"rotate({n(start + step * k)} {n(cx)} {n(cy)})", *parts) for k in range(count)]


MORE = {
    # ------------------------------------------------------------------ the sea
    "anchor": ("Anchor", BLUE, [
        B("M12 7.5v12M5 13.5c.3 4 3.2 6.2 7 6.2s6.7-2.2 7-6.2M8.5 10.5h7", C, 1.4),
        F("M5 10.6l-2.6 4h5.2z"),
        F("M19 10.6l-2.6 4h5.2z"),
        Ci(12, 5, 2.2, PAPER),
    ], "sea harbor ship mooring"),
    "lobster": ("Lobster", CORAL, [
        L("M9.3 10.2L6 10.5M9.2 12L6 13.3M9.6 13.6l-2.8 2.4M14.7 10.2l3.3.3M14.8 12l3.2 1.3"
          "M14.4 13.6l2.800 2.400M9.600 8.600L6.800 7.200M14.400 8.600l2.800-1.400"),
        F("M6.8 7.2C4 7.4 2.6 5 3.6 2.4L5.4 4.4 6.6 2.2C8.2 3.8 8.2 6 6.8 7.2z"),
        F("M17.2 7.2C20 7.4 21.4 5 20.4 2.4L18.6 4.4 17.4 2.2C15.8 3.8 15.8 6 17.2 7.2z"),
        F("M10.2 18.400h3.600l2 3.100H8.200z"),
        F("M9.700 14h4.600l-.500 4.600h-3.600z"),
        L("M9.900 15.600h4.200M10.100 17.200h3.800"),
        El(12, 10.8, 2.9, 3.8),
        L("M11 8.800h.01M13 8.800h.01M11.300 7.100l-.700-2.500M12.700 7.100l.700-2.500"),
    ], "sea shellfish seafood dinner bake"),
    "crab": ("Crab", BLUE, [
        L("M6.200 15L3 16M6.800 16.800l-2.600 2.600M17.800 15l3.200 1M17.200 16.800l2.600 2.600"
          "M8.800 17.800l-1.300 2.900M15.200 17.800l1.300 2.900M7.500 10.500L5.500 8M16.500 10.500l2-2.500"
          "M10 9.300V7.300M14 9.300V7.300"),
        F("M5.600 8.400C3.200 8.200 2.200 5.800 3.200 3.600L4.900 5.400 6 3.300C7.600 4.900 7.400 7.400 5.600 8.400z"),
        F("M18.400 8.400c2.400-.2 3.400-2.600 2.400-4.800L19.100 5.400 18 3.300c-1.600 1.600-1.400 4.100.400 5.100z"),
        F("M4.500 13.500c1.500-3 4-4.500 7.500-4.500s6 1.500 7.500 4.500c-1.500 3-4 4.500-7.500 4.500s-6-1.500-7.500-4.500z"),
        L("M10.300 14.500c1.100.700 2.300.700 3.400 0"),
    ], "sea shellfish blue crab shore"),
    "dragger": ("Fishing dragger", GREEN, [
        L("M9.500 14.500V3.500M9.500 5L4 12.500M9.500 5l5 4.500M9.500 3.500h2.200"),
        F("M13 9.500h5.500v5H13z", PAPER),
        L("M14.800 11.800h2"),
        F("M2.500 14.500H22l-2.800 5.500H5.500z"),
        L("M3.900 16.800h16.800"),
        wave(21.6),
    ], "sea fishing boat scalloper fleet new bedford working waterfront"),
    "buoy": ("Bell buoy", CORAL, [
        F("M9.500 5.500h5l2.300 11H7.200z"),
        F("M8.560 10h6.880l.630 3H7.930z", PAPER),
        F("M4.500 16.500h15l-1.200 3.200H5.700z"),
        Ci(12, 3.8, 1.6, YELLOW),
        wave(21.6),
    ], "sea harbor channel marker"),
    "wheel": ("Ship's wheel", ORANGE, [
        L("M2.200 12h19.600M12 2.200v19.600M5.070 5.070l13.860 13.860M18.930 5.070L5.070 18.930"),
        F("M12 5a7 7 0 100 14 7 7 0 000-14zm0 2.300a4.700 4.700 0 110 9.400 4.700 4.700 0 010-9.400z", C,
          ' fill-rule="evenodd"'),
        Ci(12, 12, 1.9),
    ], "sea ship helm steer"),
    "starfish": ("Sea star", ORANGE, [
        F("M12 3l2.470 6.100 6.560.460-5.040 4.240 1.590 6.390L12 16.700l-5.580 3.490 1.590-6.390"
          "-5.040-4.240 6.560-.460z"),
        L("M12 7.500h.01M12 12.300h.01M16 11.300h.01M8 11.300h.01M14.500 16h.01M9.500 16h.01"),
    ], "sea shore tide pool beach star"),
    "wave": ("Breaking wave", BLUE, [
        F("M2 20C2 12 6 6 12.500 6c4 0 6.500 2.500 6.500 5.500 0 2-1.500 3.300-3 3 1 2 3.500 2.500 6 5.500z"),
        L("M16 14.500c-1.800-.300-2.800-1.800-2.200-3.500M5.500 17.500c.800-3.500 2.800-6 5.500-7"
          "M20.500 6.500h.01M21.500 9.500h.01M18.500 4h.01"),
    ], "sea surf beach swim tide water"),
    "seal": ("Harbor seal", GREY, [
        F("M7 21V11.500a5 5 0 0110 0V21z"),
        L("M10 11h.01M14 11h.01M9.500 14.200L6 13.500M9.500 15.200l-3.300.900M14.500 14.200l3.500-.700"
          "M14.500 15.200l3.300.900"),
        F("M11.100 12.900h1.800l-.900 1.100z", INK),
        water(19.6),
    ], "sea animal winter wildlife"),
    "horseshoecrab": ("Horseshoe crab", ORANGE, [
        L("M12 17.500v5M8.300 15.300l-1.500 1.200M9.200 17l-1.300 1.300M15.700 15.300l1.500 1.200M14.800 17l1.300 1.300"),
        F("M7.500 13h9l-2.300 5.200H9.800z"),
        F("M3 13.500C3 8.500 7 5 12 5s9 3.500 9 8.500c0 .800-.700 1.300-1.500 1l-3-1.200h-9l-3 1.200"
          "c-.800.300-1.500-.200-1.500-1z"),
        L("M12 7.500v5.800M8 10h.01M16 10h.01"),
    ], "sea shore beach wildlife spring"),

    # ---------------------------------------------------------------- the shore
    "heron": ("Great blue heron", BLUE, [
        L("M11 16.500v5M13.500 16.500v5M9.500 21.500H11M13.500 21.500H15"),
        B("M14 11.500C17.500 9.500 12.500 7.500 15 4.800", C, 1.5),
        F("M4.500 17.500L8 12c1.500-2 4.500-2.200 6.500-1 1.800 1.200 2 3.500.500 5-1.500 1.300-4 1-6.500.500z"),
        F("M16.800 3.700L22 4.700l-5.200.700z", YELLOW),
        Ci(15.3, 4.3, 1.8),
        L("M15.600 4.100h.01M14 3.300l-2.800-.800M8.500 14.500c2 .800 4 .600 5.500-.500"),
    ], "shore bird marsh wildlife river walk"),
    "osprey": ("Osprey nest", GREY, [
        L("M12 13.500V22M12 17l-3.500-3.500M12 17l3.500-3.500"),
        F("M9.800 9c0-3 1.200-5.500 3.200-5.500 1.400 0 2.200 1 2.200 2.300 0 1.300-.700 2-.700 3.200z", PAPER),
        L("M12.800 5.600h2"),
        F("M15.100 5.300l2 .900-2.100.700z", YELLOW),
        F("M5.500 12c0-2 2.800-3.200 6.500-3.200s6.500 1.200 6.500 3.200z", ORANGE),
        L("M4.500 10.500l2.500.800M19.500 10.500l-2.500.800M8.500 9l1.500 1.500M15.500 9l-1.300 1.500"),
        F("M6 12h12v1.800H6z"),
    ], "shore bird marsh wildlife westport river"),
    "beachrose": ("Beach rose", CORAL, [
        L("M12 16v6"),
        F("M12 20.500c-1.500-2.500-4.500-3-6.500-2 1.500 2.500 4.500 3 6.500 2z", GREEN),
        F("M12 19c1.500-2.500 4.500-3 6.500-2-1.500 2.500-4.500 3-6.500 2z", GREEN),
        Ci(12, 7.2, 3.1), Ci(15.42, 9.69, 3.1), Ci(14.12, 13.71, 3.1), Ci(9.88, 13.71, 3.1),
        Ci(8.58, 9.69, 3.1),
        Ci(12, 10.6, 2.1, YELLOW),
    ], "shore flower dune summer garden rosa rugosa"),
    "cattails": ("Cattails", ORANGE, [
        L("M8 22V6M12.500 22V3.500M17 22V8"),
        F("M10.200 22c-.300-5-2.200-9-5.700-11 1.700 3.500 2.700 7 3.200 11z", GREEN),
        F("M14.500 22c.400-4 2-7.500 5.500-9.500-1.500 3-2.700 6-3 9.500z", GREEN),
        B("M8 8.500v5", C, 1.6), B("M12.500 6v5.500", C, 1.6), B("M17 10.500V15", C, 1.6),
        L("M3 22h18"),
    ], "shore marsh wetland reeds land trust walk"),
    "umbrella": ("Beach umbrella", CORAL, [
        F("M3 12a9 9 0 0118 0z"),
        F("M9 12c0-4 1-7 3-9 2 2 3 5 3 9z", PAPER),
        L("M12 3V1.800M12 12v9.500M6 21.500h12"),
    ], "shore beach summer swim horseneck"),
    "turbine": ("Wind turbine", GREY, [
        F("M11.200 10.500h1.600l.900 10.500h-3.400z", PAPER),
        *around(12, 9.5, 120, F("M12 9.500l-1.300-5.500Q12 1 13.300 4z")),
        Ci(12, 9.5, 1.3, PAPER),
        wave(21.6),
    ], "shore offshore wind energy terminal new bedford"),
    "pier": ("Pier", ORANGE, [
        L("M3.500 8.500V5M9 8.500V5M2 5h8.500"),
        R(5, 11, 2.2, 10), R(11, 11, 2.2, 10), R(17, 6.5, 2.5, 14.5),
        F("M2 8.500h15V11H2z"),
        L("M17 9h2.500"),
        water(19.8),
    ], "shore dock wharf harbor waterfront"),

    # --------------------------------------------------------------------- town
    "tripledecker": ("Triple-decker", GREEN, [
        F("M5 4.500h14V21H5z"),
        F("M4 3h16v1.800H4z", PAPER),
        L("M5 10h14M5 15.500h14M7 10V7.300h4.500V10M7 15.500v-2.700h4.500v2.700M7 21v-2.700h4.500V21"),
        R(14, 6.2, 3.2, 2.4, PAPER, .9), R(14, 11.7, 3.2, 2.400, PAPER, .9),
        R(14, 17.2, 3.2, 2.4, PAPER, .9),
        L("M3 21h18"),
    ], "town house housing neighborhood fall river new bedford community"),
    "steeple": ("Meetinghouse steeple", GREY, [
        F("M4.500 21v-7.500L12 9.500l7.500 4V21z", PAPER),
        F("M10 6.500h4v5h-4z", PAPER),
        L("M12 8.200v1.600M7.500 15.500v2.800M16.500 15.500v2.800"),
        F("M12 1.500l2.300 5H9.700z"),
        F("M10.500 21v-3.500a1.500 1.500 0 013 0V21z"),
        L("M3 21h18"),
    ], "town church seamen's bethel common concert community"),
    "streetlamp": ("Street lamp", YELLOW, [
        L("M12 10.500V21M9.500 21h5M10.500 18.500h3M9.300 12.500h5.400M12 2.500v-1"
          "M6 6.200l-1.800-.700M6 8.500H4.200M18 6.200l1.800-.700M18 8.500h1.800"),
        F("M9 5h6l-1.200 5.500h-3.600z"),
        F("M8.200 5L12 2.500 15.800 5z", GREY),
    ], "town gas lamp cobblestone historic district night stroll nightlife"),
    "marquee": ("Theater marquee", CORAL, [
        F("M10 2h4v8h-4z", YELLOW),
        L("M12 4h.01M12 6h.01M12 8h.01"),
        F("M5.500 15h13v6h-13z", PAPER),
        L("M9.800 15v6M14.200 15v6"),
        F("M2.500 10h19L20 15H4z"),
        L("M6 12.500h.01M9 12.500h.01M12 12.500h.01M15 12.500h.01M18 12.500h.01M3 21h18"),
    ], "town theatre zeiterion show film stage nightlife arts"),
    "bandstand": ("Bandstand", GREEN, [
        L("M6 9.500V18M10 9.500V18M14 9.500V18M18 9.500V18M12 4V2.200"),
        F("M5 14.500h14V18H5z", PAPER),
        L("M8 14.500V18M12 14.500V18M16 14.500V18"),
        F("M3.500 9.500L12 4l8.500 5.500z"),
        F("M4 18h16v3H4z", GREY),
        L("M2.500 21h19"),
    ], "town gazebo common park concert summer community"),
    "battleship": ("Battleship", GREY, [
        L("M12 6V2.800M10.600 4.200h2.800M4.500 13L2 12M19.500 13l2.500-1"),
        F("M10.500 6h3v5h-3z"),
        F("M8 10.500h8v4H8z"),
        F("M4.500 12.300h3v2.200h-3z"), F("M16.500 12.300h3v2.200h-3z"),
        F("M1.500 14.500h21L20.300 19H4z"),
        L("M8 16.700h.01M12 16.700h.01M16 16.700h.01"),
        wave(21.4),
    ], "town battleship cove fall river museum history"),
    "carousel": ("Carousel", LAV, [
        L("M7 12.500V19M12 12.500V19M17 12.500V19M12 3.500v-2"),
        El(7, 15.6, 1.8, 1.2, YELLOW), El(12, 16.8, 1.8, 1.2, YELLOW), El(17, 15.6, 1.8, 1.2, YELLOW),
        F("M3 10l9-6.500L21 10z"),
        F("M3 10h18v1.500a1.500 1.500 0 01-3 0 1.500 1.500 0 01-3 0 1.500 1.500 0 01-3 0 1.500 1.500 0 01-3 0"
          " 1.500 1.500 0 01-3 0 1.500 1.500 0 01-3 0z", YELLOW),
        F("M12 1.200l3 1-3 1z", CORAL, sw=1),
        F("M3.500 19h17v2.500h-17z"),
    ], "town fair family children battleship cove ride"),
    "train": ("Commuter train", LAV, [
        L("M8.500 18.500L6 21.500M15.500 18.500l2.500 3M4.500 21.500h15"),
        F("M5.500 5.500A2.500 2.500 0 018 3h8a2.500 2.500 0 012.500 2.500V16a2.500 2.500 0 01-2.500 2.500H8"
          "A2.500 2.500 0 015.500 16z"),
        F("M7.500 6h9v5h-9z", PAPER),
        Ci(8.7, 14.8, 1, YELLOW, .9), Ci(15.3, 14.8, 1, YELLOW, .9),
        L("M10.800 14.800h2.400"),
    ], "town south coast rail station transit getting there"),
    "bicycle": ("Bicycle", CORAL, [
        Ci(6, 15.5, 4), Ci(18, 15.5, 4),
        L("M6 15.500L9.500 9h6l2.500 6.500M9.500 9l2.500 6.500H6M12 15.500L15.500 9M9.500 9l-.400-1.200"
          "M7.700 7.800h3M15.500 9l-.700-2.200h2.400"),
    ], "town bike ride path active rail trail"),
    "storefront": ("Storefront", YELLOW, [
        F("M4 9h16v12H4z", PAPER),
        F("M5.800 12.500h6v5h-6z", BLUE),
        F("M14 12.500h4V21h-4z"),
        L("M15.200 17h.01"),
        F("M3.500 4.500h17L22 9.500H2z"),
        L("M7.600 4.500L7 9.500M12 4.500v5M16.400 4.500l.600 5M2.500 21h19"),
    ], "town shop bookstore downtown main street small business"),

    # ------------------------------------------------------------ farm and land
    "tractor": ("Tractor", GREEN, [
        L("M17 10.500v-4"),
        F("M10 10.500h10V16H10z"),
        F("M5 4.500h7v9H5z"),
        F("M6.500 6h4v3.500h-4z", PAPER),
        Ci(8, 16.3, 4.7, YELLOW), Ci(18.5, 18.6, 2.4, YELLOW),
        L("M8 16.300h.01M18.500 18.600h.01M2 21h20"),
    ], "farm field harvest westport rochester"),
    "cow": ("Dairy cow", CORAL, [
        L("M8.500 6.500C7.300 5.500 7.200 4 7.800 3M15.500 6.500c1.200-1 1.300-2.500.700-3.500"),
        F("M7.200 8.800L2.800 7.500l1.500 4z"), F("M16.800 8.800l4.400-1.300-1.500 4z"),
        F("M7 8c0-1.700 2-2.500 5-2.500s5 .800 5 2.500l-1 8H8z", PAPER),
        F("M13 5.500c2.300.100 4 .900 4 2.500l-.400 3.200c-2-.400-3.300-2.400-3.600-5.700z", GREY),
        El(12, 16.5, 5, 3.6),
        L("M10.200 16.500h.01M13.800 16.500h.01M9.500 10.500h.01M14.500 10.500h.01"),
    ], "farm dairy animal fair westport"),
    "pumpkin": ("Pumpkin", ORANGE, [
        El(7.8, 14.2, 4.8, 6), El(16.2, 14.2, 4.8, 6), El(12, 14.2, 4.3, 6.6),
        F("M11 7.800c0-2 .500-3.500 2-4.600l1.300 1.200c-1 .800-1.300 2-1.300 3.400z", GREEN),
        L("M14.200 5.800c1.500-.500 2.600.300 2.300 1.400"),
    ], "farm fall autumn halloween harvest seasonal patch"),
    "apple": ("Apple", CORAL, [
        F("M12 8c-1.500-1.200-4-1.500-5.800 0-2.500 2-2.200 6.500 0 9.800 1.500 2.200 3.500 3 5.800 1.700"
          " 2.300 1.300 4.300.500 5.800-1.700 2.200-3.300 2.500-7.800 0-9.800-1.800-1.500-4.300-1.200-5.800 0z"),
        L("M12 8c0-2 .500-3.500 1.500-4.500M7.500 12c.200-1.200.800-2 1.800-2.400"),
        F("M13.200 5.500c1.500-2 3.500-2.500 5.500-1.800-1 2-3 2.800-5.500 1.800z", GREEN),
    ], "farm orchard fall picking school learn seasonal"),
    "corn": ("Sweet corn", YELLOW, [
        F("M12 2.500c2.300 2 3.500 6 3.500 10 0 3.500-1.300 6.500-3.500 8-2.200-1.500-3.500-4.500-3.500-8"
          " 0-4 1.200-8 3.500-10z"),
        L("M9.300 8h5.400M8.700 11.500h6.600M12 4v9"),
        F("M12 21.500c-4.500-1-7-5-7-10.500 3 1.500 6 5 7 10.500z", GREEN),
        F("M12 21.500c4.500-1 7-5 7-10.500-3 1.500-6 5-7 10.500z", GREEN),
    ], "farm summer harvest farm stand"),
    "sunflower": ("Sunflower", YELLOW, [
        L("M12 15v7"),
        F("M12 20c1.500-2.300 4-2.800 6-2-1.300 2.300-4 2.800-6 2z", GREEN),
        *around(12, 10.5, 45, El(12, 5, 1.9, 2.9)),
        Ci(12, 10.5, 3.4, ORANGE),
    ], "farm flower summer garden field"),
    "grapes": ("Grapes", LAV, [
        L("M12 8V4M12 5H9.200"),
        Ci(7.4, 10.5, 2.5), Ci(12, 10.5, 2.5), Ci(16.6, 10.5, 2.5), Ci(9.7, 14.3, 2.5),
        Ci(14.3, 14.3, 2.5), Ci(12, 18.1, 2.5),
        F("M12.500 7c1-2.500 3.500-3.500 6.300-2.600-.700 2.600-3.300 3.600-6.300 2.600z", GREEN),
    ], "farm vineyard wine westport rivers sakonnet tasting"),
    "farmstand": ("Farm stand", ORANGE, [
        L("M5 9v12M19 9v12"),
        Ci(8.5, 12.6, 1.7, CORAL), Ci(12, 12.6, 1.7, YELLOW), Ci(15.5, 12.6, 1.7, GREEN),
        F("M3.500 14.300h17V21h-17z", PAPER),
        L("M9 17.700h6"),
        F("M4 4.500h16L22 9H2z"),
        L("M8 4.500L7.300 9M12 4.500V9M16 4.500l.700 4.500M2 21h20"),
    ], "farm market stall farmers market produce seasonal"),
    "leaf": ("Maple leaf", ORANGE, [
        F("M12 2.500l1.800 3.700L16.500 5 16 9l4.500-.800-1.500 3 2.500 1.600-4.700 2.400.500 2.300-4.600-.700v4.700"
          "h-1.400v-4.700l-4.600.700.500-2.300-4.700-2.400L5 11.200l-1.500-3L8 9l-.500-4 2.700 1.200z"),
        L("M12 16.500V9M12 13l3-2.200M12 13l-3-2.200"),
    ], "land fall autumn foliage walk seasonal"),
    "beehive": ("Beehive", YELLOW, [
        F("M5 20.500C5 11.500 8 6 12 6s7 5.500 7 14.500z"),
        L("M5.600 16.500h12.800M6.600 12.800h10.800M8.600 9.300h6.800"),
        F("M10.500 20.500v-2a1.500 1.500 0 013 0v2z", INK),
        El(19, 4.5, 1.6, 1.1, YELLOW, 1),
        L("M18.400 3.400l-.600-1.400M19.600 3.400l.600-1.400M16.300 5.600h.01M14.800 4.300h.01M3 20.500h18"),
    ], "farm honey bees garden pollinator"),

    # -------------------------------------------------------- culture and table
    "galo": ("Barcelos rooster", INK, [
        L("M11.500 18v2M14 18v2"),
        F("M9.500 14.500c-4 0-6.500-3-6.500-7 0-2 1-3.700 2.500-4.300-.500 2 .300 3.600 1.800 4.600"
          " 1.700 1.200 3 2.700 3.500 4.700z"),
        F("M15.600 5c-.400-1.600.800-2.300 1.500-1.300.200-1.600 1.900-1.600 1.900 0 .800-.900 1.900 0 1.200 1.300z",
          CORAL),
        F("M19.300 6l2.500.900-2.600.900z", YELLOW),
        F("M8 13.500c0-2.500 2-4 4.500-4 1 0 1.800-.800 2-2 .300-1.800 1.300-3 2.800-3 1.400 0 2.200 1 2.200 2.200"
          " 0 1-.600 1.600-.600 2.600 0 3 .100 5-1.500 6.800-1.200 1.400-3 2-5 2-2.500 0-4.400-1.800-4.400-4.600z"),
        El(18.9, 9.9, .9, 1.3, CORAL, 1),
        F("M12.500 12.300c-.600-1-2.200-.600-2.200.700 0 1.200 1.400 2 2.200 2.800.800-.800 2.200-1.600 2.200-2.800"
          " 0-1.300-1.600-1.700-2.200-.700z", CORAL, sw=.8),
        Lc("M17.600 6.300h.01", PAPER),
        F("M8 20h9.500l1 2H7z", YELLOW),
    ], "culture portuguese folk feast luck rooster"),
    "guitarra": ("Portuguese guitar", ORANGE, [
        F("M11 4h2v6h-2z", GREY),
        F("M12 8.500c2 2 6 3 6 7 0 3.500-2.500 6-6 6s-6-2.500-6-6c0-4 4-5 6-7z"),
        Ci(12, 14.8, 1.9, PAPER),
        L("M9.500 18.800h5"),
        F("M9 4a3 3 0 016 0z", YELLOW),
    ], "culture portuguese fado music strings nightlife"),
    "accordion": ("Accordion", CORAL, [
        F("M7.500 7h9v10h-9z", PAPER),
        L("M9.700 7v10M12 7v10M14.300 7v10"),
        F("M3 5.500h4.500v13H3z"),
        F("M16.500 5.500H21v13h-4.500z"),
        L("M4.500 8H6M4.500 10.500H6M4.500 13H6M4.500 15.500H6M18.800 8.500h.01M18.800 12h.01M18.800 15.500h.01"),
    ], "culture music folk feast dance nightlife"),
    "drum": ("Drum", CORAL, [
        F("M4.500 9.500V17c0 1.700 3.400 3 7.500 3s7.500-1.300 7.500-3V9.500z"),
        L("M4.500 11.500l3.700 7.200L12 12.500l3.800 6.200 3.700-7.200"),
        El(12, 9.5, 7.5, 2.8, PAPER),
        L("M6.500 2.500l5 6.500M17.500 2.500l-5 6.500"),
    ], "culture music parade band rhythm nightlife"),
    "chowder": ("Chowder", BLUE, [
        L("M8.500 7c-1-1.200 1-2.300 0-3.800M12 7c-1-1.200 1-2.300 0-3.800M15.500 7c-1-1.200 1-2.300 0-3.800"
          "M9 21.500h6"),
        F("M3 11.500h18c0 5-3.500 8.500-9 8.500s-9-3.500-9-8.500z"),
        El(12, 11.5, 9, 2.3, PAPER),
        L("M9 11.300h.01M12.500 12.200h.01M15.500 11h.01"),
    ], "table food soup clam supper dinner"),
    "pint": ("Pint", YELLOW, [
        F("M7 6.500h10L15.800 21H8.200z"),
        F("M6.500 8.500C5 8.500 4.800 6 6.500 5.500c0-2 2.500-2.700 3.700-1.300 1.300-1.700 4.300-1.200 4.600.800"
          " 2-.500 3.700 1.500 2.400 3.500z", PAPER),
        L("M10.500 12.500h.01M13.500 15h.01M11 18h.01"),
    ], "table beer brewery taproom nightlife"),
    "wineglass": ("Wine glass", CORAL, [
        F("M7.500 3h9c.600 5-1.500 9.500-4.500 9.500S6.900 8 7.500 3z", PAPER),
        F("M7.400 7h9.200c-.300 3.300-2.100 5.500-4.600 5.500S7.700 10.300 7.400 7z"),
        L("M12 12.500v8M8.500 20.500h7"),
    ], "table wine vineyard tasting nightlife"),
    "coffee": ("Coffee", BLUE, [
        L("M8 6.500c-1-1.200 1-2.200 0-3.700M12 6.500c-1-1.200 1-2.200 0-3.700"
          "M16.500 11h1.300a2.400 2.400 0 010 4.800h-1.300M3 21.500h15"),
        F("M4.500 9h12v6a4 4 0 01-4 4h-4a4 4 0 01-4-4z"),
    ], "table cafe morning meetup community"),
    "icecream": ("Ice cream", LAV, [
        F("M8 12.500h8L12 22z", ORANGE),
        L("M9.800 15.500l3.400 2.500M14.200 15.500l-3.400 2.500M12 4.500c.200-1.200.800-1.800 1.800-2"),
        F("M7 12.500a5 5 0 0110 0c0 .800-.600 1.300-1.300 1.300-.800 0-1-.800-1.800-.800s-1.100.800-1.900.800"
          "-1.100-.800-1.900-.800-1 .800-1.800.800c-.700 0-1.300-.500-1.300-1.300z"),
        Ci(12, 6, 1.5, CORAL),
    ], "table summer dessert family treat"),

    # ---------------------------------------------------------------- nightlife
    "microphone": ("Microphone", CORAL, [
        L("M6 10a6 6 0 0012 0M12 16v4.500M8.500 20.500h7"),
        F("M8.500 5.500a3.500 3.500 0 017 0V10a3.500 3.500 0 01-7 0z"),
        L("M8.500 7.500h7M8.500 10h7"),
    ], "nightlife open mic comedy karaoke singing music"),
    "record": ("Record", GREY, [
        Ci(12, 12, 9.5),
        L("M12 5.300a6.700 6.700 0 016.700 6.700M12 18.700A6.700 6.700 0 015.300 12"),
        Ci(12, 12, 3.2, YELLOW),
        L("M12 12h.01"),
    ], "nightlife vinyl dj music dance"),
    "discoball": ("Disco ball", GREY, [
        L("M12 5.500V2M20 3.500v2.400M18.800 4.700h2.400M3.800 5.200v1.800M2.900 6.100h1.800"),
        Ci(12, 13, 7.5),
        L("M4.500 13h15M5.400 9.500h13.200M5.400 16.500h13.200M12 5.500v15M8.300 6.500c-1.600 4-1.600 9 0 13"
          "M15.700 6.500c1.600 4 1.600 9 0 13"),
    ], "nightlife dance party dj club"),
    "cocktail": ("Cocktail", CORAL, [
        F("M4 4.500h16l-8 9z", PAPER),
        F("M6.200 7h11.600L12 13.500z"),
        L("M12 13.500v7M8 20.500h8M15.500 2.500l-5 7"),
        Ci(13, 6, 1.4, GREEN),
    ], "nightlife bar drinks happy hour"),

    # ------------------------------------------------------------------- active
    "boot": ("Hiking boot", ORANGE, [
        F("M6 3.500h6.500v7l5.500 2c1.800.700 2.500 1.800 2.500 3.500v2H6z"),
        F("M5 18h16.500v2.500H5z", GREY),
        L("M9.800 6h2.700M9.800 8.500h2.700M10.800 11l2 1M6 5.500h1.500"),
    ], "active hike walk trail land trust outdoors"),
    "kayak": ("Kayak", YELLOW, [
        G("rotate(-35 12 12)",
          F("M2 12c3-2.800 6.500-3.800 10-3.800s7 1 10 3.800c-3 2.800-6.500 3.800-10 3.800s-7-1-10-3.800z"),
          El(12, 12, 2.4, 1.6, PAPER),
          L("M12 6.300v11.400"),
          El(12, 4.3, 1.3, 2, BLUE), El(12, 19.7, 1.3, 2, BLUE)),
    ], "active paddle river bay outdoors water"),
    "binoculars": ("Binoculars", GREY, [
        L("M5.500 7V4.500h3V7M15.500 7V4.500h3V7"),
        F("M10.500 10h3v4h-3z", PAPER),
        F("M3.500 10a3 3 0 013-3h1a3 3 0 013 3v7a3 3 0 01-3 3h-1a3 3 0 01-3-3z"),
        F("M13.500 10a3 3 0 013-3h1a3 3 0 013 3v7a3 3 0 01-3 3h-1a3 3 0 01-3-3z"),
        L("M3.500 16h7M13.500 16h7"),
    ], "active birding bird walk wildlife watch"),
    "sneaker": ("Running shoe", GREEN, [
        F("M2.500 15c0-2 .500-4.500 1.500-6l3 1.500c1 1.500 2.500 2 4 1.500l1.500-2c2 2.500 4.500 4 7.500 4.500"
          " 1.200.200 1.800 1 1.800 2V18H2.500z"),
        F("M2 18h20v2.200H2z", PAPER),
        L("M12.800 11.800l-1.300 1.700M14.800 12.900l-1.300 1.700M6 13v5M8.500 13.500V18"),
    ], "active run 5k race road walk fitness"),
    "dog": ("Dog", ORANGE, [
        F("M6.500 8c0-2.500 2.500-4 5.500-4s5.500 1.500 5.500 4v5c0 3.500-2.500 6-5.500 6s-5.500-2.500-5.500-6z"),
        F("M7 5.500c-2.500 0-4 2-3.800 5 .100 2 .800 3.300 1.800 4 1-1.500 1.500-3.500 1.500-6.500z"),
        F("M17 5.500c2.500 0 4 2 3.800 5-.100 2-.800 3.300-1.800 4-1-1.500-1.500-3.500-1.500-6.500z"),
        El(12, 14.6, 3.4, 2.8, PAPER),
        El(12, 13.4, .8, .5, INK, .9),
        L("M12 14.300v1M10.700 15.900c.800.500 1.800.500 2.600 0M9.500 10h.01M14.500 10h.01"),
    ], "active dog walk pets adoption shelter community"),
    "kite": ("Kite", CORAL, [
        F("M13 2.500l6 6.500-6 8-5.500-8z"),
        L("M13 2.500V17M7.500 9H19M13 17c-1 1.500-3 1.500-3.500 3s-2 1.500-3 1.500"
          "M10.500 18.500l-1.500-1M8 21.200l-.500-1.600"),
    ], "active beach wind family spring"),

    # --------------------------------------------------------------------- arts
    "masks": ("Stage masks", YELLOW, [
        F("M11 3.500h9.500V10c0 3.200-2 5.800-4.750 5.800S11 13.200 11 10z", BLUE),
        L("M13.800 7.500h1.400M17.300 7.500h1.400M14.300 12.500c1-1.200 2.700-1.200 3.700 0"),
        F("M3.500 8H13v6.500c0 3.200-2 5.800-4.750 5.800S3.500 17.700 3.500 14.500z"),
        L("M6 12h1.400M9.500 12h1.400M6 15.500c1.200 1.800 3.300 1.800 4.500 0"),
    ], "arts theatre theater play drama stage"),
    "brush": ("Paintbrush", CORAL, [
        G("rotate(40 12 12)",
          F("M11 1.500h2V11h-2z", ORANGE),
          F("M10.300 11h3.400v3h-3.400z", GREY),
          F("M10.300 14h3.400c.600 2.500 0 5.500-1.700 8-1.700-2.500-2.300-5.500-1.700-8z")),
    ], "arts painting class studio gallery"),
    "camera": ("Camera", GREY, [
        F("M3 7.500h4.500L9 5h6l1.500 2.500H21V19H3z"),
        Ci(12, 13, 4, PAPER), Ci(12, 13, 1.8, BLUE),
        L("M17.800 10.200h.01"),
    ], "arts photography photo exhibit walk"),
    "clapper": ("Clapperboard", GREY, [
        F("M3.500 10h17v10.500h-17z"),
        F("M3.500 6.500L20 3.500l.600 3-16.500 3z", PAPER),
        L("M7.300 5.800l1.300 3M11.300 5.100l1.300 3M15.300 4.400l1.300 3M6.500 13.500h7M6.500 16.500h4"),
    ], "arts film movie screening cinema"),
    "yarn": ("Yarn and needles", LAV, [
        L("M4.500 2.500L14 15M19.500 2.500L10 15M17.500 18.800c1.500 1.500 3 1.700 4.200.700"),
        Ci(12, 13.5, 7),
        L("M5.800 10.500c4.200.300 8.200 2.500 11.200 6.500M5.200 14.500c3 .300 6 2.200 8 5.700"
          "M9 7.300c4 .700 7.500 3.200 9.700 7.200"),
    ], "arts craft knitting fiber makers circle"),

    # -------------------------------------------------------------------- learn
    "pencil": ("Pencil", YELLOW, [
        G("rotate(135 12 12)",
          F("M5 10h11v4H5z"),
          F("M2.500 10H5v4H2.500z", CORAL),
          F("M16 10l5.500 2-5.500 2z", PAPER),
          F("M19.500 11.300l2 .700-2 .700z", INK, sw=.8)),
    ], "learn write workshop class school"),
    "lightbulb": ("Light bulb", YELLOW, [
        F("M12 2.500a6.500 6.500 0 00-3.800 11.800c.800.600 1.300 1.500 1.300 2.700h5c0-1.200.500-2.100 1.300-2.700"
          "A6.500 6.500 0 0012 2.500z"),
        F("M9.500 17h5v2.500a1.500 1.500 0 01-1.500 1.500h-2a1.500 1.500 0 01-1.500-1.500z", GREY),
        L("M9.500 19h5M10.300 10.500l1.700 2.300 1.700-2.300M12 12.800V17"),
    ], "learn idea talk lecture workshop"),
    "mortarboard": ("Mortarboard", LAV, [
        F("M6.500 11v5c0 1.600 2.500 2.800 5.500 2.800s5.500-1.200 5.500-2.800v-5z"),
        F("M12 4l10 5-10 5L2 9z"),
        L("M20 10v5"),
        Ci(20, 16.2, 1.1, YELLOW, 1),
    ], "learn school college class graduation umass"),
    "magnifier": ("Magnifying glass", BLUE, [
        B("M15 15l5.500 5.500", ORANGE, 1.4),
        Ci(10, 10, 6.5),
        L("M6.500 9.200c.300-1.600 1.400-2.700 3-3"),
    ], "learn history research genealogy library look"),

    # ----------------------------------------------------------------- seasonal
    "snowflake": ("Snowflake", BLUE, [
        F("M21.500 12l-4.750 8.230h-9.500L2.500 12l4.750-8.230h9.500z"),
        *around(12, 12, 60, L("M12 12V5.500M10.400 6.300L12 7.900l1.600-1.600")),
    ], "seasonal winter holiday snow cold stroll"),
    "fireworks": ("Fireworks", CORAL, [
        L("M12 15v6.500M12 9.800h.01"),
        *around(12, 9.8, 90, L("M12 7.300V4.900"), Ci(12, 2.9, 1.3, C, 1)),
        *around(12, 9.8, 90, L("M12 7.300V4.900"), Ci(12, 2.9, 1.3, YELLOW, 1), start=45),
    ], "seasonal fourth july summer celebration festival night"),
    "sun": ("Sun", YELLOW, [
        Ci(12, 12, 4.6),
        L("M12 2.500v2.700M12 18.800v2.700M2.500 12h2.700M18.800 12h2.700M5.300 5.300l1.900 1.900"
          "M16.800 16.800l1.900 1.900M5.300 18.700l1.900-1.900M16.800 7.200l1.900-1.900"),
    ], "seasonal summer day beach weather"),
    "basket": ("Market basket", ORANGE, [
        L("M6.500 11.500c0-9 11-9 11 0"),
        Ci(9.3, 9.8, 2.2, CORAL), Ci(14.3, 9.5, 2.5, GREEN),
        F("M4 11.500h16L18.200 21H5.800z"),
        L("M4.700 14.800h14.600M5.300 18h13.400M9.500 11.500l.400 9.500M14.500 11.500l-.400 9.500"),
    ], "seasonal market farmers produce harvest picnic"),
    "wreath": ("Wreath", GREEN, [
        F("M12 3.500a8.500 8.500 0 100 17 8.500 8.500 0 000-17zm0 3.700a4.800 4.800 0 110 9.600"
          " 4.800 4.800 0 010-9.600z", C, ' fill-rule="evenodd"'),
        Ci(7.4, 7.2, .9, CORAL, .8), Ci(17.2, 8.4, .9, CORAL, .8), Ci(5.6, 13.6, .9, CORAL, .8),
        Ci(18.300, 14, .9, CORAL, .8),
        L("M11 19.300l-1.200 2.700M13 19.300l1.200 2.700"),
        F("M12 18.300l-3.300-2v4.400z", CORAL), F("M12 18.300l3.300-2v4.400z", CORAL),
        Ci(12, 18.3, 1.1, CORAL, 1),
    ], "seasonal winter holiday christmas stroll december"),
    "tulip": ("Tulip", CORAL, [
        L("M12 13.500V22"),
        F("M12 21c-3-.500-5.200-3-5.700-6.800 3.200.600 5.200 3.200 5.700 6.800z", GREEN),
        F("M12 21c3-.500 5.200-3 5.700-6.800-3.200.600-5.200 3.200-5.700 6.800z", GREEN),
        F("M7.500 4.500L9.800 7 12 3.500 14.200 7l2.300-2.500V10a4.500 4.500 0 01-9 0z"),
    ], "seasonal spring flower garden easter may"),

    # -------------------------------------------------------------- fundraisers
    "ribbon": ("Awareness ribbon", CORAL, [
        F("M12 2.500C8.300 2.500 6.200 6 7.800 9.300L9.700 13 6 20.500h4l2-4 2 4h4L14.300 13l1.900-3.700"
          "C17.800 6 15.700 2.500 12 2.500zM12 6c1.300 0 2 1.300 1.400 2.500L12 11.200l-1.400-2.700"
          "C10 7.300 10.700 6 12 6z", C, ' fill-rule="evenodd"'),
        L("M12 11.200l2.300 1.800M9.700 13l2.300 3.500"),
    ], "fundraisers cause charity walk benefit"),
    "ticket": ("Raffle ticket", YELLOW, [
        F("M3 7h18v3.500a1.500 1.500 0 000 3V17H3v-3.500a1.500 1.500 0 000-3z"),
        L("M15.500 8.900v.01M15.500 11v.01M15.500 13v.01M15.500 15.100v.01M6 10.500h6M6 13.500h4"),
    ], "fundraisers raffle admission gala tickets"),
    "gift": ("Gift", CORAL, [
        F("M4.500 11h15v10h-15z"),
        F("M3.500 7.500h17V11h-17z"),
        F("M10.500 7.500h3V21h-3z", YELLOW),
        F("M12 7.500C10 3.300 6.300 3.300 6.300 5.500S9.500 7.500 12 7.500z", YELLOW),
        F("M12 7.500c2-4.200 5.700-4.200 5.700-2S14.500 7.500 12 7.500z", YELLOW),
    ], "fundraisers giving donation auction holiday toy drive"),
    "jar": ("Donation jar", CORAL, [
        F("M7.500 7h9v1.200c1.600.800 2.500 2 2.500 3.800v7a2 2 0 01-2 2H7a2 2 0 01-2-2v-7"
          "c0-1.800.900-3 2.500-3.800z", PAPER),
        Ci(9.3, 17.7, 2, YELLOW), Ci(14.2, 17.9, 2, YELLOW), Ci(11.8, 14.6, 2, YELLOW),
        F("M7 3.500h10V7H7z"),
        L("M10 5.200h4"),
    ], "fundraisers donation coins collection charity"),
    "cupcake": ("Bake sale cupcake", LAV, [
        F("M6.500 13h11L16 21.500H8z", ORANGE),
        L("M9.700 13l.500 8.500M12 13v8.500M14.300 13l-.500 8.500"),
        F("M5.800 13.500c-1.300-1.800 0-4.300 2.200-4.300 0-2.700 1.800-4.200 4-4.200s4 1.500 4 4.200"
          "c2.200 0 3.500 2.500 2.200 4.300z"),
        Ci(12, 4.2, 1.6, CORAL),
    ], "fundraisers bake sale dessert supper"),

    # ---------------------------------------------------------------- community
    "hand": ("Raised hand", YELLOW, [
        F("M7.500 12V6A1.250 1.250 0 0110 6V4.500a1.250 1.250 0 012.500 0v1a1.250 1.250 0 012.500 0v2"
          "a1.250 1.250 0 012.500 0V15c0 3.500-2.500 6.500-6 6.500-2.500 0-4-1.200-5-3L4.200 14"
          "c-.600-1.200.800-2.300 1.800-1.400z"),
        L("M10 6v5M12.500 5.500V11M15 7.500V11"),
    ], "community volunteer help vote sign up"),
    "megaphone": ("Megaphone", ORANGE, [
        L("M7.500 14l1 5.500H11l-1-5M19.500 8.500l2-1.200M19.800 12H22M19.500 15.500l2 1.200"),
        F("M3.500 9.500h4l9.500-5v15l-9.500-5h-4z"),
        L("M7.500 9.500v5"),
    ], "community announcement rally call notice"),
    "ballot": ("Ballot box", BLUE, [
        F("M8.500 2.500h7V10h-7z", PAPER),
        L("M10.300 6l1.400 1.400 2.200-2.600"),
        F("M3 9.500h18V12H3z", GREY),
        F("M4 12h16v8.500H4z"),
        L("M9.500 16.200h5"),
    ], "community vote election town meeting civic"),
    "bubbles": ("Conversation", BLUE, [
        F("M9.500 3.500H21V12h-3v3l-3-3H9.500z", YELLOW),
        F("M3 9h11.500v8h-5l-3 3v-3H3z"),
        L("M6.300 13h.01M8.800 13h.01M11.300 13h.01"),
    ], "community talk forum discussion meetup language"),
    "seedling": ("Seedling", GREEN, [
        L("M12 21V11"),
        F("M12 12c0-4-3-6.500-7.500-6.500C4.500 10 7.500 12.500 12 12z"),
        F("M12 14c0-3.500 2.500-5.500 7-5.500 0 4-2.500 6-7 5.500z"),
        F("M5 21.500c1-2.500 3.500-4 7-4s6 1.500 7 4z", ORANGE),
    ], "community garden planting cleanup green spring"),
}

FIRST_TAGS = {
    "whale": "sea whaling new bedford moby museum",
    "fluke": "sea whale tail watch",
    "schooner": "sea tall ship sail ernestina",
    "sailboat": "sea sail regatta marion active",
    "scallop": "sea shellfish new bedford seafood seasonal",
    "quahog": "sea clam shellfish chowder",
    "herring": "sea fish river run acushnet spring",
    "gull": "sea bird seagull piling dartmouth empty",
    "lifering": "sea rescue ring fundraisers",
    "lighthouse": "shore light ned's point palmer island mattapoisett",
    "cannon": "shore fort phoenix fairhaven history",
    "bridge": "shore braga fall river",
    "compass": "shore rose navigation all",
    "spyglass": "shore telescope look learn",
    "mill": "town factory textile fall river new bedford",
    "millnight": "town factory moon night nightlife",
    "townhall": "town civic cupola meeting community",
    "barn": "farm rochester westport",
    "cranberry": "farm bog wareham harvest seasonal",
    "stonewall": "farm wall westport",
    "hen": "farm chicken rhode island red little compton",
    "pine": "land tree forest freetown active",
    "azulejo": "culture portuguese tile arts",
    "bunting": "culture feast festival flags seasonal",
}

TILE_LABELS = {
    "all": "Splat", "nightlife": "Note", "active": "Tree", "arts": "Palette",
    "learn": "Open book", "seasonal": "Tomato", "fundraisers": "Heart", "community": "Town hall",
}


def current_tiles():
    """The eight icons on the site's category tiles today, read from design/reference/icons."""
    out = {}
    for slug, label in TILE_LABELS.items():
        text = (REFERENCE_ICONS / f"{slug}.svg").read_text("utf-8")
        inner = re.search(r"<svg[^>]*>(.*)</svg>", text, re.S).group(1)
        colour = re.search(r'fill="(#[0-9A-Fa-f]{6})"', inner).group(1)
        inner = inner.replace(f'fill="{colour}"', f'fill="{C}"')
        out[f"tile-{slug}"] = (label, colour.upper(), [inner], f"current tile {slug} category")
    return out


MARKS = {}
for _name, (_label, _colour, _parts) in FIRST.items():
    MARKS[_name] = (_label, _colour, _parts, FIRST_TAGS[_name])
MARKS.update(MORE)
MARKS.update(current_tiles())

GROUPS = [
    ("The sea", ["whale", "fluke", "schooner", "sailboat", "dragger", "anchor", "wheel", "buoy",
                 "lifering", "wave", "scallop", "quahog", "lobster", "crab", "starfish",
                 "horseshoecrab", "herring", "seal", "gull"]),
    ("The shore", ["lighthouse", "pier", "cannon", "bridge", "turbine", "compass", "spyglass",
                   "umbrella", "heron", "osprey", "beachrose", "cattails"]),
    ("Town", ["mill", "millnight", "townhall", "steeple", "tripledecker", "storefront", "marquee",
              "streetlamp", "bandstand", "carousel", "battleship", "train", "bicycle"]),
    ("Farm and land", ["barn", "tractor", "farmstand", "stonewall", "hen", "cow", "beehive",
                       "cranberry", "pumpkin", "apple", "corn", "grapes", "sunflower", "pine",
                       "leaf"]),
    ("Culture and table", ["azulejo", "bunting", "galo", "guitarra", "accordion", "drum",
                           "chowder", "pint", "wineglass", "coffee", "icecream"]),
    ("Nightlife", ["microphone", "record", "discoball", "cocktail"]),
    ("Active", ["boot", "sneaker", "kayak", "binoculars", "dog", "kite"]),
    ("Arts", ["masks", "brush", "camera", "clapper", "yarn"]),
    ("Learn", ["pencil", "lightbulb", "mortarboard", "magnifier"]),
    ("Seasonal", ["sun", "fireworks", "basket", "tulip", "snowflake", "wreath"]),
    ("Fundraisers", ["ribbon", "ticket", "gift", "jar", "cupcake"]),
    ("Community", ["hand", "megaphone", "ballot", "bubbles", "seedling"]),
    ("On the tiles today", [f"tile-{s}" for s in TILE_LABELS]),
]


def body(name, colour=None, classes=False):
    """A mark's inner markup. With classes, the main colour carries class m (fills) or ms
    (strokes) so a stylesheet can recolour it; without, the colour is written in."""
    label, default, parts, tags = MARKS[name]
    colour = colour or default
    text = "".join(parts)
    if classes:
        text = (text.replace(f'fill="{C}"', f'class="m" fill="{colour}"')
                .replace(f'stroke="{C}"', f'class="ms" stroke="{colour}"'))
    return text.replace(C, colour)


def svg(name, size=24, colour=None, standalone=False, classes=False):
    label = MARKS[name][0]
    ns = ' xmlns="http://www.w3.org/2000/svg"' if standalone else ""
    return (f'<svg{ns} width="{size}" height="{size}" viewBox="0 0 24 24" role="img" '
            f'aria-label="{label}">{body(name, colour, classes)}</svg>')


def is_new(name):
    return name in MORE
