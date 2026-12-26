"""South Coast library: the symbols (26 December 2026).

Line glyphs for controls and listing details, one weight, no fill, drawn in the text
colour. They extend the three the site already draws in build.py (calendar, pin, list:
a 20 unit grid at stroke 2, shown at 14 px). These sit on the marks' 24 unit grid at
stroke 2, round caps and joins, so one glyph works from 14 px in a button to 24 px
beside a heading.

A symbol is (label, path data, tags).
"""

INK = "#1A1A1A"
CIRCLE = "M12 3a9 9 0 100 18 9 9 0 000-18z"
WAVES = ("M3 16c1.500-1.500 3-1.500 4.500 0s3 1.500 4.500 0 3-1.500 4.500 0 3 1.500 4.500 0"
         "M3 20.500c1.500-1.500 3-1.500 4.500 0s3 1.500 4.500 0 3-1.500 4.500 0 3 1.500 4.500 0")
STAFF = "M6 3v18M6 5.500h3M6 10h2M6 14.500h3M6 19h2"
CLOUD = "a4 4 0 01-.500-8 5.500 5.500 0 0110.500-1 4.500 4.500 0 01.500 9z"

SYMBOLS = {
    # controls
    "pin": ("Map pin", "M12 21s-7-6.200-7-11.500a7 7 0 0114 0C19 14.800 12 21 12 21z"
            "M12 7.500a2 2 0 100 4 2 2 0 000-4z", "map place location venue"),
    "calendar": ("Calendar", "M4 5.500h16V20H4zM4 10h16M8 3v4.500M16 3v4.500", "date month view"),
    "list": ("List", "M4 6.500h16M4 12h16M4 17.500h16", "view rows menu"),
    "search": ("Search", "M10.500 4.500a6 6 0 100 12 6 6 0 000-12zM15 15l5 5", "find look"),
    "sliders": ("Filters", "M4 7.500h7M17 7.500h3M4 16.500h3M13 16.500h7M11 5v5h6V5zM7 14v5h6v-5z",
                "filter settings refine"),
    "chevron-down": ("Chevron down", "M6 9.500l6 6 6-6", "select open more"),
    "chevron-left": ("Chevron left", "M14.500 6l-6 6 6 6", "previous back month"),
    "chevron-right": ("Chevron right", "M9.500 6l6 6-6 6", "next forward month"),
    "arrow-left": ("Arrow left", "M20 12H4M10 6l-6 6 6 6", "back previous"),
    "arrow-right": ("Arrow right", "M4 12h16M14 6l6 6-6 6", "next go more"),
    "external": ("Leaves the site", "M10 5H5v14h14v-5M14 4h6v6M20 4l-8.500 8.500",
                 "link external source website open"),
    "plus": ("Plus", "M12 5v14M5 12h14", "add event more"),
    "close": ("Close", "M6 6l12 12M18 6L6 18", "dismiss remove clear"),
    "check": ("Check", "M5 12.500l4.500 4.500L19 7", "done approved yes"),
    "download": ("Download", "M12 4v11M7.500 10.500L12 15l4.500-4.500M5 19.500h14", "save file calendar ics"),
    "share": ("Share", "M12 15V4M7.500 8L12 3.500 16.500 8M5 12.500V20h14v-7.500", "send export"),
    "link": ("Link", "M9.500 14.500l5-5M11 7l1.500-1.500a4 4 0 015.660 5.660L16.500 13"
             "M13 17l-1.500 1.500a4 4 0 01-5.660-5.660L7.500 11", "copy url website"),
    "edit": ("Edit", "M4 20l1-4.500L16.500 4l3.500 3.500L8.500 19zM14 6.500l3.500 3.500",
             "pencil change admin"),

    # listing details
    "clock": ("Time", CIRCLE + "M12 7.500V12l3.500 2", "clock hours when"),
    "repeat": ("Repeats", "M4.500 11V9.500a3 3 0 013-3h11M15.500 3.500l3 3-3 3"
               "M19.500 13v1.500a3 3 0 01-3 3h-11M8.500 20.500l-3-3 3-3", "series recurring weekly"),
    "tag": ("Price", "M4 4h8l8.500 8.500-8 8L4 12zM8 8h.01", "cost free tag"),
    "ticket": ("Ticket", "M3.500 7.500h17v3a1.500 1.500 0 000 3v3h-17v-3a1.500 1.500 0 000-3z"
               "M14.500 8v8", "admission tickets cost"),
    "mail": ("Email", "M3.500 6h17v12h-17zM4 6.500l8 6.500 8-6.500", "contact message report"),
    "globe": ("Website", CIRCLE + "M3 12h18M12 3c-5 5-5 13 0 18M12 3c5 5 5 13 0 18",
              "web site link organizer"),
    "person": ("Organizer", "M12 4.500a3.500 3.500 0 100 7 3.500 3.500 0 000-7z"
               "M5 20c0-3.500 3-6 7-6s7 2.500 7 6", "person approver posted by"),
    "people": ("Group", "M9 6a3 3 0 100 6 3 3 0 000-6zM3 19.500c0-3 2.500-5 6-5s6 2 6 5"
               "M16 6.200a3 3 0 010 5.600M18 14.800c1.800.600 3 2.200 3 4.700", "groups meetup members"),
    "info": ("About", CIRCLE + "M12 11v6M12 7.500h.01", "information details"),
    "flag": ("Report", "M5.500 21V4M5.500 5h13l-3 4 3 4h-13", "wrong spotted something report"),

    # states and access
    "verified": ("Verified organizer", "M12 3l7.500 2.500v6c0 4.500-3 8-7.500 9.500"
                 "-4.500-1.500-7.500-5-7.500-9.500v-6zM8.500 12l2.500 2.500 4.500-5",
                 "provenance trusted shield"),
    "eye": ("Read by a person", "M2.500 12c2.500-4 5.700-6 9.500-6s7 2 9.500 6c-2.500 4-5.700 6-9.500 6"
            "s-7-2-9.500-6zM12 9.500a2.500 2.500 0 100 5 2.500 2.500 0 000-5z",
            "provenance reviewed approved seen"),
    "canceled": ("Canceled", CIRCLE + "M5.600 5.600l12.800 12.800", "cancelled off state"),
    "rescheduled": ("Rescheduled", "M20 11V5.500H4V20h7M4 10h16M8 3v4.500M16 3v4.500"
                    "M14.500 17.500h7M18.500 14.500l3 3-3 3", "moved new date state"),
    "accessible": ("Accessible", "M10.500 4.500h.01M10.500 8.500V14H16l2.500 5.500M10.500 11H15"
                   "M8 13a5 5 0 107 6", "wheelchair access"),
    "family": ("Family friendly", "M8 3.200a1.800 1.800 0 100 3.600 1.800 1.800 0 000-3.600z"
               "M4.500 20v-7a3.500 3.500 0 017 0v7M17 9.700a1.500 1.500 0 100 3 1.500 1.500 0 000-3z"
               "M14 20v-2a3 3 0 016 0v2", "children kids all ages"),
    "paw": ("Dogs welcome", "M12 13c-2.500 0-4.500 2-4.500 4.200 0 1.400 1 2.300 2.300 2.300"
            ".800 0 1.400-.500 2.200-.500s1.400.500 2.200.500c1.300 0 2.300-.900 2.300-2.300 0-2.200-2-4.200-4.500-4.200z"
            "M6 10v1M9.500 5.500V7M14.500 5.500V7M18 10v1", "pets dog friendly"),
    "parking": ("Parking", "M4.500 4.500h15v15h-15zM10 16.500v-9h3a2.800 2.800 0 010 5.600h-3",
                "car lot getting there"),

    # tide and weather
    "tide-rising": ("Tide rising", WAVES + "M12 11.500v-8M8.500 7L12 3.500 15.500 7",
                    "tide flood coming in up"),
    "tide-falling": ("Tide falling", WAVES + "M12 3.500v8M8.500 8l3.500 3.500L15.500 8",
                     "tide ebb going out down"),
    "tide-slack": ("Slack tide", WAVES + "M8 5.500h8M8 9.500h8", "tide slack still turn"),
    "high-water": ("High water", STAFF + "M11.500 7.500c1.500-1.500 3-1.500 4.500 0s3 1.500 4.500 0",
                   "tide high staff gauge"),
    "low-water": ("Low water", STAFF + "M11.500 17.500c1.500-1.500 3-1.500 4.500 0s3 1.500 4.500 0",
                  "tide low staff gauge"),
    "north": ("North", "M12 3l5.500 16L12 15.500 6.500 19z", "compass map direction"),
    "sun": ("Sun", "M12 8a4 4 0 100 8 4 4 0 000-8zM12 2.500V5M12 19v2.500M2.500 12H5M19 12h2.500"
            "M5.300 5.300L7 7M17 17l1.700 1.700M5.300 18.700L7 17M17 7l1.700-1.700", "weather fair day"),
    "moon": ("Moon", "M19.500 14.500A8.500 8.500 0 119.500 4.500a7 7 0 0010 10z", "night evening weather"),
    "cloud": ("Cloud", "M7 18.500" + CLOUD, "weather overcast"),
    "rain": ("Rain date", "M7 15" + CLOUD + "M8.500 18.500l-1 2.500M12.500 18.500l-1 2.500"
             "M16.500 18.500l-1 2.500", "weather rain or shine"),
    "wind": ("Wind", "M3 9h10.500a2.500 2.500 0 10-2.500-2.500M3 13.500h14.500a2.500 2.500 0 11-2.500 2.500"
             "M3 18h6", "weather breeze"),
    "snow": ("Snow", "M12 3v18M4.200 7.500l15.600 9M4.200 16.500l15.600-9", "weather winter cold"),
}

GROUPS = [
    ("Controls", ["pin", "calendar", "list", "search", "sliders", "chevron-down", "chevron-left",
                  "chevron-right", "arrow-left", "arrow-right", "plus", "close", "check",
                  "external", "link", "share", "download", "edit"]),
    ("Listing details", ["clock", "repeat", "tag", "ticket", "person", "people", "globe", "mail",
                         "info", "flag"]),
    ("States and access", ["verified", "eye", "canceled", "rescheduled", "accessible", "family",
                           "paw", "parking"]),
    ("Tide and weather", ["tide-rising", "tide-falling", "tide-slack", "high-water", "low-water",
                          "north", "sun", "moon", "cloud", "rain", "wind", "snow"]),
]


def body(name, colour="currentColor"):
    return (f'<path d="{SYMBOLS[name][1]}" fill="none" stroke="{colour}" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def svg(name, size=24, standalone=False):
    label = SYMBOLS[name][0]
    ns = ' xmlns="http://www.w3.org/2000/svg"' if standalone else ""
    return (f'<svg{ns} width="{size}" height="{size}" viewBox="0 0 24 24" role="img" '
            f'aria-label="{label}">{body(name, INK if standalone else "currentColor")}</svg>')
