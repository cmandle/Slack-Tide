"""Generate the Phase 1 static site, Events section, from data/events.json and data/tide.json.

``slacktide build`` writes ``site/index.html``, the calendar, map, groups, add and admin pages
and ``site/assets/``.
Plain HTML, CSS and JavaScript; no framework (architecture decision 2). The look is
design/DESIGN.md (Revision B of the Claude Design canvas): the stylesheet is design/tokens.css
as the variable layer plus the component layer in ``site_assets/site.css``. When
``design/tokens.css`` or ``design/reference/icons/*.svg`` are missing the bundled copies in
``site_assets/`` stand in.

Towns and the category taxonomy come from ``config``; the template never lists them.
Today (the first section, called tonight in the code) shows series whose next occurrence is
today, at any hour; the badge and heading say "Today". Upcoming events lists every later series
as one card, on the day of its next occurrence, soonest first, with no horizon, so a quiet day or
week never leaves the page blank (29 November 2026; it replaced "The week ahead" and its seven
days). The markup keeps the week-* class names of the list it grew out of.
"""
from __future__ import annotations
import hashlib, html, json, os, re, shutil
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
from . import carryover, config, tide as tide_mod
from .normalize import venue_key

ROOT = Path(__file__).resolve().parents[2]
ASSETS = Path(__file__).with_name("site_assets")
# SLACKTIDE_DESIGN points the build at another checkout of design/, for building against a
# design/* branch before it is merged. Default: the design/ folder of this repository.
DESIGN = Path(os.environ.get("SLACKTIDE_DESIGN") or ROOT / "design")
ART = DESIGN / "art"
# The Slack Tide library: icons, symbols and artwork for the editors to choose from, one page that
# carries everything it shows, written by design/explorations/icons/make_library.py. The build
# copies it as it is to admin/library/, behind the same sign-in as the admin page, whose sign-in
# strip links to it (2026-12-26). Where the file is missing the link and the folder are left out.
LIBRARY = DESIGN / "explorations" / "icons" / "library" / "index.html"
SITE_NAME = "Slack Tide"
REGION = "Swansea to Little Compton"
UPCOMING_LIMIT = 60   # cards on the home page; the calendar carries the rest
FONT_URL = "https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400..800&family=IBM+Plex+Mono:wght@400;500&display=swap"
# The logo's eight letters (slack, tide and the m of time) in Inter Extra Bold, asked for as a
# subset of exactly those letters so the file is a few kilobytes. To be replaced by outlines drawn into the logo itself.
LOGO_FONT_URL = "https://fonts.googleapis.com/css2?family=Inter:wght@800&text=sackidem&display=swap"
CONTACT = "mailto:hello@slack-tide.org"
# The tide panel is parked (2026-11-29): taken off the Today page when the tide moved into the
# logo (see logo() below), whose staff now shows the level. Everything behind it stays in place and tested: tide.py and the ingest
# still write data/tide.json, tide_box() draws the panel, site.css styles it and site.js keeps it
# on the clock. Set this to True to put it back beside the heading.
SHOW_TIDE = False
SUMMARY_CUT = 290   # series.py keeps 300 characters; a summary this long was cut mid-sentence

SECTIONS = [  # tabs; Volunteer opportunities was removed on 8 November 2026
    ("events", "Events", "Events", ""),
    # The tab was "Community groups & meetups" until 2026-11-22 and "Groups & meetups" until 2026-11-29, when the tab and the page heading both became "Groups".
    ("groups", "Groups", "Groups", "groups/"),
    ("about", "About", "About", "about/"),                  # added 2026-11-29
    # Was the "Add your event" button under the lists until 2026-11-29. "Add" on the phone, where
    # the four tabs share the header's one line with the logo.
    ("add", "Add an event", "Add", "add/"),
]
FAVICONS = ("favicon.ico", "favicon.svg", "apple-touch-icon.png")
LISTING_KINDS = ("events", "groups")   # the sections that hold listings: the form's "Listing type" choices
RETIRED = ("volunteer",)  # pages an earlier build wrote; build() deletes them so the URL stops serving
STICKER = ("M12 2a3 3 0 013 3l-1 4 4-1a3 3 0 010 6l-4-1 1 4a3 3 0 01-6 0l1-4-4 1a3 3 0 010-6l4 1-1-4a3 3 0 013-3z")

def esc(s) -> str:
    return html.escape(str(s), quote=True)

def slug(s: str) -> str:
    s = s.lower().replace("&", "and")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

def fmt_time(dt: datetime) -> str:
    h = dt.hour % 12 or 12
    return f"{h}:{dt.minute:02d} {'PM' if dt.hour >= 12 else 'AM'}"

def fmt_time_short(dt: datetime) -> str:
    """'8A', '10:30A', '7P': the phone artboard's compact form."""
    h = dt.hour % 12 or 12
    m = f":{dt.minute:02d}" if dt.minute else ""
    return f"{h}{m}{'P' if dt.hour >= 12 else 'A'}"

def blurb(s: dict) -> str:
    """The card's description: the series summary (an approver's `description` edit lands
    there), without a leading repeat of the title, and ending on a whole word when series.py cut
    it at its length limit. "" when the source gave none."""
    text = " ".join((s.get("summary") or "").split())
    title = " ".join((s.get("title") or "").split())
    if title and text.lower().startswith(title.lower()):
        text = text[len(title):].lstrip(" -–:·.,")
    if len(text) >= SUMMARY_CUT and " " in text:
        text = text.rsplit(" ", 1)[0].rstrip(" ,;:-") + "…"
    return text

def family_of(cat: str) -> str:
    """The display family slug for a taxonomy category, or "" when unclassified."""
    return config.CATEGORY_FAMILY_OF.get(cat, "")

def fam_var(fam: str) -> str:
    return f"var(--st-cat-{fam})" if fam else "var(--st-rule)"   # unclassified: the light blue rule colour

def stock_var(cat: str) -> str:
    return fam_var(family_of(cat))

def short_label(cat: str) -> str:
    fam = family_of(cat)
    return config.CATEGORY_FAMILIES[fam][0] if fam else "Event"

def cats_of(s: dict) -> list[str]:
    """Every category of a series, primary first. A record with only the single `category` of
    an older events.json gives a one-item list."""
    cats = s.get("categories")
    if cats is None:
        cats = [s["category"]] if s.get("category") else []
    return [c for c in cats if c]

def primary_of(s: dict) -> str:
    cats = cats_of(s)
    return cats[0] if cats else ""

def cat_attrs(s: dict) -> str:
    """The category attributes on a listing: data-cat is the primary's slug (its colour and
    illustration), data-category the primary's name, data-cats every slug, which the tiles match
    on (site.js, map.js): a series shows under any of its categories."""
    cats = cats_of(s)
    fams = [family_of(c) for c in cats if family_of(c)]
    return (f'data-cat="{esc(fams[0] if fams else "")}" data-category="{esc(cats[0] if cats else "")}" '
            f'data-cats="{esc(" ".join(fams))}"')

def cat_labels(s: dict) -> str:
    """The category strip's text: the labels of every category, primary first."""
    cats = cats_of(s)
    return " · ".join(short_label(c) for c in cats) if cats else short_label("")

def cat_title(s: dict) -> str:
    return ", ".join(cats_of(s))

def art_scenes() -> dict[str, list[str]]:
    """The card illustration set, design/art/<family>-<n>.svg, grouped by family. Empty when the
    design package has no art yet."""
    out: dict[str, list[str]] = {}
    if ART.is_dir():
        for p in sorted(ART.glob("*.svg")):
            fam = p.stem.rsplit("-", 1)[0]
            out.setdefault(fam, []).append(p.name)
    return out

def art_for(series: dict, scenes: dict[str, list[str]]) -> str:
    """DESIGN.md, Images: a series without a photo shows a stock scene chosen by family, then by a
    stable hash of the series id across the family's scenes. "general" when unclassified. Returns
    the file name, or "" when the set has nothing to offer."""
    fam = family_of(primary_of(series)) or "general"
    files = scenes.get(fam) or scenes.get("general") or []
    if not files:
        return ""
    n = int(hashlib.sha1(series["id"].encode()).hexdigest(), 16)
    return files[n % len(files)]

def icon_svg(cat_slug: str) -> str:
    for base in (DESIGN / "reference" / "icons", ASSETS / "icons"):
        p = base / f"{cat_slug}.svg"
        if p.exists():
            return p.read_text(encoding="utf-8").strip()
    return ""

# ---------------------------------------------------------------- data

def load_events(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))

def published(series: list[dict]) -> list[dict]:
    """Decision 11: only approved series reach the public pages. A record with no approval
    field predates the approval step and is treated as approved, so an old events.json still
    builds."""
    return [s for s in series if s.get("approval", "approved") == "approved"]

def _parse(s: str) -> datetime:
    return datetime.fromisoformat(s)

def next_occurrence(s: dict, now: datetime) -> tuple[datetime, dict] | None:
    """The series' first occurrence that has not finished: (start, occurrence), or None when
    every date is past. An untimed end is two hours after the start; an all-day date lasts
    until midnight."""
    for o in s["occurrences"]:
        start = _parse(o["start"])
        end = _parse(o["end"]) if o.get("end") else start + timedelta(hours=2)
        if o.get("all_day"):
            end = max(end, start.replace(hour=23, minute=59))
        if end >= now:
            return start, o
    return None

def select(series: list[dict], now: datetime) -> tuple[list[dict], list[dict]]:
    """Return (tonight, upcoming), each a list of {series, start, occ}: tonight for today,
    upcoming for every later date, soonest first. One row per series, on its next occurrence."""
    today = now.date()
    tonight, upcoming = [], []
    for s in series:
        nxt = next_occurrence(s, now)
        if not nxt:
            continue
        start, o = nxt
        d = start.date()
        row = {"series": s, "start": start, "occ": o}
        if d == today:
            tonight.append(row)
        elif d > today:
            upcoming.append(row)
    tonight.sort(key=lambda r: (not r["occ"].get("all_day"), r["start"], r["series"]["title"]))
    upcoming.sort(key=lambda r: (r["start"], not r["occ"].get("all_day"), r["series"]["title"]))
    return tonight, upcoming

def source_index() -> dict[str, dict]:
    return {s["id"]: s for s in config.load_sources()}

def provenance(s: dict, sources: dict[str, dict]) -> str:
    src = sources.get(s["source_id"], {})
    return src.get("provenance") or config.PROVENANCE_DEFAULT

def source_name(s: dict, sources: dict[str, dict]) -> str:
    return sources.get(s["source_id"], {}).get("name") or s["source_id"]

# ---------------------------------------------------------------- tide

def tide_box(tide: dict | None, now: datetime) -> str:
    station = esc(tide["station_name"] if tide else config.TIDE_STATION_NAME)
    top, bottom = 1.0, 83.0
    if not tide or not tide.get("levels"):
        # DESIGN.md: the staff unfilled, the words, no numbers.
        empty_staff = ('<svg class="tide-staff" viewBox="0 0 22 84" role="img" aria-label="Tide staff, no reading">'
                       '<rect class="staff" x="7" y="1" width="8" height="82"/>'
                       '<path class="tick" d="M7 11h4M7 21h6M7 31h4M7 41h6M7 51h4M7 61h6M7 71h4" fill="none"/></svg>')
        return (f'<aside class="tide" id="tide" data-state="unavailable" aria-label="Tide">{empty_staff}'
                f'<div class="tide-readings"><span class="tide-unavailable">Tide data unavailable</span>'
                f'<span class="tide-source">NOAA CO-OPS · {station}</span></div></aside>')
    local_now = now.strftime("%Y-%m-%d %H:%M")
    levels = tide["levels"]
    cur = max((l for l in levels if l["t"] <= local_now), key=lambda l: l["t"], default=levels[0])
    after = [l for l in levels if l["t"] > cur["t"]]
    trend = ""
    if after:
        trend = "rising" if after[0]["v"] > cur["v"] else "falling" if after[0]["v"] < cur["v"] else "slack"
    arrow = {"rising": "↑", "falling": "↓", "slack": "→"}.get(trend, "")
    upcoming = [h for h in tide["hilo"] if h["t"] > local_now][:2]
    vals = [l["v"] for l in levels] + [h["v"] for h in tide["hilo"]]
    lo, hi = min(vals + [0.0]), max(vals)
    smin, smax = float(int(lo) - (1 if lo < 0 else 0)), float(int(hi) + 1)
    # The design's staff: a 22 x 84 viewBox, the column from y=1 to y=83, ticks every foot
    # alternating short and long, water in blue, a coral line at the reading.
    def y_of(v): return bottom - (bottom - top) * (v - smin) / (smax - smin)
    ticks = []
    f = smin
    while f <= smax + 1e-9:
        if smin < f < smax:
            w = 6 if int(round(f)) % 2 == 0 else 4
            ticks.append(f'M7 {y_of(f):.1f}h{w}')
        f += 1.0
    ycur = y_of(cur["v"])
    staff = (f'<svg class="tide-staff" viewBox="0 0 22 84" data-min="{smin}" data-max="{smax}" data-top="{top}" '
             f'data-bottom="{bottom}" role="img" aria-label="Tide staff, {cur["v"]:.1f} feet{" and " + trend if trend else ""}">'
             f'<rect class="staff" x="7" y="1" width="8" height="82"/>'
             f'<rect class="tide-water" x="7.75" y="{ycur:.1f}" width="6.5" height="{bottom - ycur:.1f}"/>'
             f'<path class="tick" d="{" ".join(ticks)}" fill="none"/>'
             f'<g class="tide-mark" transform="translate(0 {ycur:.1f})"><path d="M1 0h20" fill="none"/></g>'
             '</svg>')
    hilo = ('<span class="sep"> · </span>'.join(
        f'<span>{"High" if h["type"] == "H" else "Low"} {esc(fmt_time(datetime.strptime(h["t"], "%Y-%m-%d %H:%M")))}</span>'
        for h in upcoming) or '<span>Next turn after midnight</span>')
    readings = (f'<div class="tide-readings"><span class="tide-now">{cur["v"]:.1f} ft {arrow}'
                f'{"<span class=long> " + trend + "</span>" if trend else ""}</span>'
                f'<span class="tide-hilo">{hilo}</span>'
                f'<span class="tide-source"><span class="short">NOAA · {station}</span>'
                f'<span class="long">NOAA CO-OPS predictions · {station}</span></span></div>')
    data = {"fetched_at": tide["fetched_at"], "max_age_hours": config.TIDE_MAX_AGE_HOURS,
            "utc_offset_minutes": int(now.utcoffset().total_seconds() // 60),
            "levels": levels, "hilo": tide["hilo"]}
    return (f'<aside class="tide" id="tide" data-state="ok" aria-label="Tide">{staff}{readings}'
            '<p class="tide-unavailable" hidden>Tide data unavailable</p>'
            '<script type="application/json" id="tide-data">' + json.dumps(data).replace("</", "<\\/") + '</script>'
            '</aside>')

# ---------------------------------------------------------------- markup

def page(title: str, body: str, rel: str, description: str, generated: datetime,
         noindex: bool = False, scripts: tuple[str, ...] = ("site.js",), styles: tuple[str, ...] = ()) -> str:
    """`styles` are extra stylesheets under assets/, linked before site.css so the site's rules
    win over a library's (the map page adds Leaflet's)."""
    v = generated.strftime('%Y%m%d%H%M')
    robots = '<meta name="robots" content="noindex, nofollow">\n' if noindex else ""
    script_tags = "\n".join(f'<script src="{rel}assets/{s}?v={v}" defer></script>' for s in scripts)
    style_tags = "".join(f'<link rel="stylesheet" href="{rel}assets/{s}?v={v}">\n' for s in styles)
    return f"""<!doctype html>
<html lang="en-US">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
{robots}<link rel="icon" href="{rel}favicon.ico" sizes="48x48">
<link rel="icon" href="{rel}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{rel}apple-touch-icon.png">
<meta name="generator" content="slacktide build {esc(generated.isoformat(timespec='minutes'))}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONT_URL}">
<link rel="stylesheet" href="{LOGO_FONT_URL}">
<link rel="stylesheet" href="{rel}assets/tokens.css?v={v}">
{style_tags}<link rel="stylesheet" href="{rel}assets/site.css?v={v}">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="frame">
{body}
</div>
{script_tags}
</body>
</html>
"""

# ---------------------------------------------------------------- logo

# The logo (chosen 29 November 2026 from design/explorations/logo, option 6b with behaviour D):
# slack over tide in Inter Extra Bold, one long tide staff standing as the l of slack and the stem
# of the t of tide. The staff is a gauge for TIDE_STATION: the blue is the water, the coral bar
# is the t's crossbar. At the lowest tides the bar rides the water, down to tide's baseline; once
# it reaches the height where a t wears its crossbar it stays, and the water goes on up the staff
# alone. site.js keeps the level on the clock from the predictions embedded beside the drawing.
# Units are hundredths of the font size; slack's baseline is y = 0.
LOGO_XH, LOGO_ASC, LOGO_LEAD = 54.6, 75.6, 13.0      # Inter's x-height and ascender; the air between the lines
LOGO_STEM, LOGO_BAR, LOGO_ARM_L, LOGO_ARM_R = 14.5, 10.5, 13.0, 15.0
LOGO_BASE2 = LOGO_ASC + LOGO_LEAD                     # tide's baseline
LOGO_TOP, LOGO_BOTTOM = -LOGO_ASC, LOGO_BASE2         # the staff
LOGO_BAR_REST = LOGO_BASE2 - LOGO_XH                  # the crossbar where a t wears it
LOGO_MARKS = 12
LOGO_VIEWBOX = "-63 -78 270 169"
# On hover tide dissolves into time: slack time. Both words are set at Inter's own spacing. The
# i is drawn once and stays put; after it the letters "de" and "me" are two pieces of text in the
# same place, one shown at a time (site.css). time is the longer word, so the drawing is as wide
# as time needs. LOGO_ADV_I is the i's advance width in Inter Extra Bold, in hundredths of an em
# (measured 2026-11-29); LOGO_TRACK is the tracking.
LOGO_ADV_I = 28.32
LOGO_TRACK = -2.0
LOGO_X_I = LOGO_STEM + LOGO_ARM_R - 3
LOGO_X_REST = LOGO_X_I + LOGO_ADV_I + LOGO_TRACK       # where "de" and "me" both start
_HEADER = {"tide": None, "now": None}                 # set by build(); head() draws the logo from it

def logo_place(ft: float) -> tuple[float, float]:
    """(top of the crossbar, top of the water) for a level in feet. site.js mirrors this."""
    lo, hi = config.TIDE_LOGO_RANGE
    k = max(0.0, min(1.0, (ft - lo) / (hi - lo)))
    water = (LOGO_BASE2 - LOGO_BAR / 2) + ((LOGO_TOP + 14) - (LOGO_BASE2 - LOGO_BAR / 2)) * k
    bar = max(LOGO_BAR_REST, min(LOGO_BASE2 - LOGO_BAR, water - LOGO_BAR / 2))
    return bar, water

def logo_marks(bar: float, water: float) -> str:
    """Path data for the foot marks cut into the dry part of the staff."""
    d = []
    for i in range(1, LOGO_MARKS):
        y = LOGO_TOP + (LOGO_BOTTOM - LOGO_TOP) * i / LOGO_MARKS
        if y < min(bar, water) - 3:
            d.append(f'M0 {y:.2f}h{LOGO_STEM * (0.6 if i % 2 == 0 else 0.38):.2f}')
    return "".join(d)

def tide_level_at(tide: dict | None, now: datetime | None) -> float | None:
    """The predicted height at `now`, between the two half-hour predictions around it, or None
    when there is no prediction for the moment."""
    if not tide or not tide.get("levels") or now is None:
        return None
    local = now.replace(tzinfo=None)
    pts = [(datetime.strptime(l["t"], "%Y-%m-%d %H:%M"), l["v"]) for l in tide["levels"]]
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t0 <= local <= t1 and t1 > t0:
            return v0 + (v1 - v0) * ((local - t0) / (t1 - t0))
    return None

def logo() -> str:
    tide, now = _HEADER["tide"], _HEADER["now"]
    ft = tide_level_at(tide, now)
    bar, water = logo_place(config.TIDE_LOGO_REST if ft is None else ft)
    data = ""
    if tide and tide.get("levels") and now is not None:
        first = datetime.strptime(tide["levels"][0]["t"], "%Y-%m-%d %H:%M")
        lo, hi = config.TIDE_LOGO_RANGE
        payload = {"t0": first.strftime("%Y-%m-%dT%H:%M"), "utc_offset_minutes": int(now.utcoffset().total_seconds() // 60),
                   "levels": [[int((datetime.strptime(l["t"], "%Y-%m-%d %H:%M") - first).total_seconds() // 60), l["v"]] for l in tide["levels"]],
                   "hilo": [[int((datetime.strptime(h["t"], "%Y-%m-%d %H:%M") - first).total_seconds() // 60), h["type"]] for h in tide.get("hilo") or []],
                   "lo": lo, "hi": hi, "rest": config.TIDE_LOGO_REST, "station": tide.get("station_name") or config.TIDE_STATION_NAME,
                   "geom": {"top": LOGO_TOP, "bottom": LOGO_BOTTOM, "base2": LOGO_BASE2, "stem": LOGO_STEM, "bar": LOGO_BAR,
                            "bar_rest": LOGO_BAR_REST, "marks": LOGO_MARKS}}
        data = '<script type="application/json" id="logo-tide">' + json.dumps(payload, separators=(",", ":")).replace("</", "<\\/") + '</script>'
    text = 'class="logo-text" font-family="Inter, Arial, sans-serif" font-weight="800" font-size="100" letter-spacing="-2"'
    return (f'<svg class="logo" viewBox="{LOGO_VIEWBOX}" role="img" aria-label="Slack Tide"><title>Slack Tide</title>'
            f'<text x="-2.5" y="0" text-anchor="end" {text}>s</text>'
            f'<text x="{LOGO_STEM + 1.5}" y="0" {text}>ack</text>'
            f'<text x="{LOGO_X_I:.2f}" y="{LOGO_BASE2}" {text}>i</text>'
            f'<text x="{LOGO_X_REST:.2f}" y="{LOGO_BASE2}" {text.replace("logo-text", "logo-text logo-de")}>de</text>'
            f'<text x="{LOGO_X_REST:.2f}" y="{LOGO_BASE2}" {text.replace("logo-text", "logo-text logo-me")} aria-hidden="true">me</text>'
            f'<rect class="logo-staff" x="0" y="{LOGO_TOP}" width="{LOGO_STEM}" height="{LOGO_BOTTOM - LOGO_TOP:.2f}"/>'
            f'<rect class="logo-water" x="0" y="{water:.2f}" width="{LOGO_STEM}" height="{LOGO_BOTTOM - water:.2f}"/>'
            f'<path class="logo-marks" d="{logo_marks(bar, water)}" fill="none"/>'
            f'<rect class="logo-bar" x="{-LOGO_ARM_L}" y="{bar:.2f}" width="{LOGO_ARM_L + LOGO_STEM + LOGO_ARM_R}" height="{LOGO_BAR}"/>'
            f'</svg>{data}')

def tide_reading() -> str:
    """The tide of the moment in words, for the About page's note: "Right now it is 1.9 ft and
    falling; low water is at 6:35 PM." Empty when there is no prediction for the moment. site.js
    writes the same sentence every minute from the predictions embedded with the logo."""
    tide, now = _HEADER["tide"], _HEADER["now"]
    ft = tide_level_at(tide, now)
    if ft is None:
        return ""
    local = now.replace(tzinfo=None)
    later = [l for l in tide["levels"] if datetime.strptime(l["t"], "%Y-%m-%d %H:%M") > local]
    earlier = [l for l in tide["levels"] if datetime.strptime(l["t"], "%Y-%m-%d %H:%M") <= local]
    trend = "slack"
    if later and earlier and later[0]["v"] != earlier[-1]["v"]:
        trend = "rising" if later[0]["v"] > earlier[-1]["v"] else "falling"
    out = f"Right now it is {ft:.1f} ft and {trend}"
    turn = next((h for h in tide.get("hilo") or [] if datetime.strptime(h["t"], "%Y-%m-%d %H:%M") > local), None)
    if turn:
        out += f'; {"high" if turn["type"] == "H" else "low"} water is at {fmt_time(datetime.strptime(turn["t"], "%Y-%m-%d %H:%M"))}'
    return out + "."

def tide_note(cls: str) -> str:
    """The About page's aside about the logo. It is written twice: beside the logo in the header
    where the header has room, and as the first line of the page, directly under the logo, where
    it has not. site.css shows one of them."""
    station = esc((_HEADER["tide"] or {}).get("station_name") or config.TIDE_STATION_NAME)
    return (f'<p class="{cls}">By the way, our logo reports the live tide at {station}. '
            f'<span class="tide-reading">{esc(tide_reading())}</span></p>')

def head(active: str, rel: str) -> str:
    tabs = []
    for key, long, short, href in SECTIONS:
        cur = ' aria-current="page"' if key == active else ""
        tabs.append(f'<a class="tab" href="{rel}{href}"{cur}><span class="long">{esc(long)}</span><span class="short">{esc(short)}</span></a>')
    note = tide_note("head-note") if active == "about" else ""
    return (f'<header class="head"><div class="brandbar"><a class="wordmark" href="{rel}" aria-label="Slack Tide, home">{logo()}</a></div>'
            f'{note}<nav class="tabs" aria-label="Sections">{"".join(tabs)}</nav></header>')

def stickers() -> str:
    """Three splats in the empty space after the heading. They are laid out after the h1, so they
    land past the end of whatever the heading says on each page, and site.js nudges them while a
    section tab is hovered or focused."""
    return '<span class="stickers" aria-hidden="true">' + "".join(
        f'<svg class="sticker sticker-{i}" viewBox="0 0 24 24"><path d="{STICKER}" fill="{c}" stroke="#1A1A1A" stroke-width="1.2"/></svg>'
        for i, c in ((1, "var(--st-coral)"), (2, "var(--st-green)"), (3, "var(--st-yellow)"))) + '</span>'

def footer(rel: str) -> str:
    towns = ", ".join(config.TOWNS[:-1]) + " and " + config.TOWNS[-1]
    return (f'<footer class="footer"><div class="lead">Every listing is read by a person before it lands here. '
            f'<span class="towns">{esc(towns)}.</span></div>'
            f'<div>Spotted something wrong? <a href="{CONTACT}">Let us know</a></div></footer>')

def chevron() -> str:
    return '<svg width="12" height="8" viewBox="0 0 12 8" aria-hidden="true"><path d="M1 1l5 5 5-5" fill="none" stroke="#1A1A1A" stroke-width="2"/></svg>'

def filters(towns_with: Counter, rel: str, view: str = "list") -> str:
    """The control block of the three Events views: the town select, the category tiles, then the
    view switch (List, Calendar, Map) under them on the left, the current view pressed in. site.js
    carries the town and the category from one view to the next."""
    opts = ['<option value="">All towns</option>']
    for t in config.TOWNS:
        dis = "" if towns_with.get(t) else " disabled"
        opts.append(f'<option value="{esc(t)}"{dis}>{esc(t)}</option>')
    # The category and section selects were removed on 8 November 2026: the tiles are the only
    # category control (they are buttons, so keyboards reach them), and the tabs are the only
    # section navigation.
    tiles = [f'<button class="tile" type="button" data-cat="" aria-pressed="true">{icon_svg("all")}<span>All</span></button>']
    for fam, (label, cats) in config.CATEGORY_FAMILIES.items():
        tiles.append(f'<button class="tile" type="button" data-cat="{esc(fam)}" aria-pressed="false" title="{esc(", ".join(cats))}">'
                     f'{icon_svg(fam)}<span>{esc(label)}</span></button>')
    cal = ('<svg width="14" height="14" viewBox="0 0 20 20" aria-hidden="true"><rect x="2" y="4" width="16" height="14" fill="none" stroke="currentColor" stroke-width="2"/>'
           '<path d="M2 8h16M6 2v4M14 2v4" stroke="currentColor" stroke-width="2"/></svg>')
    pin = ('<svg width="14" height="14" viewBox="0 0 20 20" aria-hidden="true"><path d="M10 18s-6-5.5-6-10a6 6 0 0112 0c0 4.5-6 10-6 10z" fill="none" stroke="currentColor" stroke-width="2"/>'
           '<circle cx="10" cy="8" r="2" fill="currentColor"/></svg>')
    lst = ('<svg width="14" height="14" viewBox="0 0 20 20" aria-hidden="true"><path d="M2 5h16M2 10h16M2 15h16" fill="none" stroke="currentColor" stroke-width="2"/></svg>')
    cur = {k: ' aria-current="page"' if k == view else "" for k in ("list", "calendar", "map")}
    return (f'<div class="filters"><div class="select"><label class="visually-hidden" for="town">Town</label>'
            f'<select id="town" name="town" autocomplete="off">{"".join(opts)}</select>{chevron()}</div>'
            f'<div class="tiles" role="group" aria-label="Categories">{"".join(tiles)}</div>'
            f'<nav class="links" aria-label="Views"><a class="btn" href="{rel or "./"}"{cur["list"]}>{lst}List</a>'
            f'<a class="btn btn-calendar" href="{rel}calendar/"{cur["calendar"]}>{cal}Calendar</a>'
            f'<a class="btn" href="{rel}map/"{cur["map"]}>{pin}Map</a></nav></div>')

def card(row: dict, sources: dict, scenes: dict[str, list[str]], rel: str = "") -> str:
    s, start, o = row["series"], row["start"], row["occ"]
    cat = primary_of(s)
    when = f'{start.strftime("%a").upper()} {"ALL DAY" if o.get("all_day") else fmt_time(start)}'
    where = ", ".join(x for x in (s.get("venue"), s.get("town")) if x)
    # Photographs take the halftone (.ht); illustrations render as drawn (.ill). No photo field
    # exists in events.json yet, so every card shows a scene from the set.
    photo = s.get("image_url") or ""
    if photo:
        art = f'<div class="card-art ht" aria-hidden="true"><img src="{esc(photo)}" alt="" loading="lazy">'
    else:
        scene = art_for(s, scenes)
        art = (f'<div class="card-art ill" aria-hidden="true"><img src="{rel}assets/art/{esc(scene)}" alt="" loading="lazy">'
               if scene else '<div class="card-art ht" aria-hidden="true">')
    return (f'<a class="card" href="{esc(s["url"] or "#")}" data-town="{esc(s["town"])}" {cat_attrs(s)} '
            f'data-source="{esc(s["source_id"])}" data-series="{esc(s["id"])}" style="--cat: {stock_var(cat)}">'
            f'<div class="card-title">{esc(s["title"])}</div>'
            f'<div class="card-media">{art}<span class="card-badge">Today</span></div>'
            f'<div class="card-strip" title="{esc(cat_title(s))}">{esc(cat_labels(s))}</div></div>'
            f'<div class="card-when"><span>{esc(when)}</span><span>{esc(s.get("cost") or "")}</span></div>'
            f'<div class="card-where">{esc(where)}</div>'
            f'<div class="card-prov" title="{esc(source_name(s, sources))}">{esc(provenance(s, sources))}</div></a>')

def week_card(row: dict, sources: dict) -> str:
    """DESIGN.md, Upcoming events (the card is option 5A, 25 October 2026): three parts. Yellow
    date cell, body with title, place, description and one town chip, category band on the right
    edge reading bottom to top. The date cell always names the month: the list has no horizon."""
    s, start, o = row["series"], row["start"], row["occ"]
    cat = primary_of(s)
    # Two spans: one line on the desktop, weekday over date in the phone's narrow cell (site.css).
    day = f'<span>{start.strftime("%a").upper()}</span> <span>{start.strftime("%b").upper()} {start.day}</span>'
    when = "All day" if o.get("all_day") else fmt_time(start)
    place =f'<span class="wk-place">{esc(s["venue"])}</span>' if s.get("venue") else ""
    chip = f'<span class="wk-chips"><span class="wk-chip">{esc(s["town"])}</span></span>' if s.get("town") else ""
    text = blurb(s)
    desc = f'<span class="wk-desc">{esc(text)}</span>' if text else ""
    return (f'<a class="week-card" href="{esc(s["url"] or "#")}" data-town="{esc(s["town"])}" {cat_attrs(s)} '
            f'data-source="{esc(s["source_id"])}" data-series="{esc(s["id"])}" style="--cat: {stock_var(cat)}" '
            f'title="{esc(provenance(s, sources))} · {esc(source_name(s, sources))}">'
            f'<span class="wk-date"><span class="wk-day">{day}</span><span class="wk-time">{esc(when)}</span></span>'
            f'<span class="wk-body"><span class="wk-title">{esc(s["title"])}</span>{place}{desc}{chip}</span>'
            f'<span class="wk-band" title="{esc(cat_title(s))}">{esc(cat_labels(s))}</span></a>')

def events_page(events: dict, tide: dict | None, now: datetime) -> str:
    sources = source_index()
    tonight, upcoming = select(published(events["series"]), now)
    upcoming = upcoming[:UPCOMING_LIMIT]
    towns = Counter(r["series"]["town"] for r in tonight + upcoming)
    n_towns = len([t for t in towns if t])
    dateline = f'{now.strftime("%a")} {now.strftime("%b")} {now.day} · {REGION}'
    scenes = art_scenes()
    cards_html = "".join(card(r, sources, scenes) for r in tonight)
    # One grid, ordered by start time; no day grouping and no date range (DESIGN.md).
    rows_html = "".join(week_card(r, sources) for r in upcoming)
    description = (f"Gigs, markets, walks, talks and town meetings from {REGION}, gathered from the calendars "
                   "local organizations already keep. Every listing is read by a person.")
    body = (head("events", "") +
            '<main class="content" id="main">'
            # The controls lead every Events view (2026-11-29); the heading names what they produced.
            + filters(towns, "") +
            f'<div class="hero{" has-tide" if SHOW_TIDE else ""}"><div class="hero-text"><div class="hero-title"><h1>Today</h1>{stickers()}</div>'
            f'<div class="dateline">{esc(dateline)}<span class="long"> · {n_towns} town{"" if n_towns == 1 else "s"}</span></div></div>'
            + (tide_box(tide, now) if SHOW_TIDE else "") + '</div>' +
            f'<div class="cards" aria-label="Today">{cards_html}</div>'
            f'<p class="empty" id="tonight-empty"{"" if not tonight else " hidden"}>Nothing listed for today in this view.</p>'
            f'<section class="week" aria-labelledby="week-h"><h2 id="week-h">Upcoming events</h2>'
            f'<div class="week-grid">{rows_html}</div>'
            f'<p class="empty" id="week-empty"{" hidden" if upcoming else ""}>Nothing upcoming in this view.</p>'
            '<button class="week-show" id="week-show" type="button" hidden>Show more</button>'
            '<a class="week-more" href="calendar/">See the calendar →</a></section>'
            '</main>' + footer(""))
    return page(f"{SITE_NAME} · Events, {REGION}", body, "", description, now)

# ---------------------------------------------------------------- add your event

ADD_INTRO = ("Tell us about an event in one of our towns. A person reads every submission before it "
             "goes on the site, usually on Sunday. If your organization already keeps a public calendar "
             "online, say so in the details and we will read it from there every day instead.")

def form_config(sources: dict[str, dict]) -> dict:
    """The `form` block on the submissions source: a Google Form address and its entry ids.
    Empty until the form exists; the page then falls back to email."""
    cfg = (sources.get("submissions") or {}).get("form") or {}
    return {"action": cfg.get("action") or "", "fields": {k: v for k, v in (cfg.get("fields") or {}).items() if v}}

def submission_form(rel: str, sources: dict[str, dict], form_id: str) -> str:
    cfg = form_config(sources)
    towns = "".join(f'<option value="{esc(t)}">{esc(t)}</option>' for t in config.TOWNS)
    # The three sections as listing types, and our taxonomy as the category; both are the
    # organiser's suggestion and still pass through the approver.
    kinds = "".join(f'<option value="{esc(long)}">{esc(long)}</option>' for key, long, _, _ in SECTIONS if key in LISTING_KINDS)
    cats = "".join(f'<option value="{esc(c)}">{esc(c)}</option>' for c in config.CATEGORIES)
    fields = json.dumps(cfg["fields"]).replace('"', "&quot;")
    def field(name, label, control):
        return f'<div class="field"><label for="{form_id}-{name}">{label}</label>{control}</div>'
    def inp(name, type_="text", required=False, extra=""):
        req = " required" if required else ""
        return f'<input id="{form_id}-{name}" name="{name}" type="{type_}"{req}{extra}>'
    return (f'<form class="add-form" id="{form_id}" method="post" action="{esc(cfg["action"] or CONTACT)}" '
            f'data-action="{esc(cfg["action"])}" data-fields="{fields}" data-contact="{esc(CONTACT)}" novalidate>'
            + field("title", "Event title", inp("title", required=True, extra=' maxlength="120"'))
            + '<div class="field-row">'
            + field("date", "Date", inp("date", "date", required=True))
            + field("start", "Start time", inp("start", "time", required=True))
            + field("end", "End time", inp("end", "time"))
            + '</div>'
            + field("venue", "Venue", inp("venue", required=True, extra=' maxlength="120" placeholder="Where it happens"'))
            + field("town", "Town", f'<select id="{form_id}-town" name="town" required><option value="">Choose a town</option>{towns}</select>')
            + '<div class="field-row">'
            + field("kind", "Listing type", f'<select id="{form_id}-kind" name="kind">{kinds}</select>')
            + field("category", "Category", f'<select id="{form_id}-category" name="category"><option value="">Not sure, you choose</option>{cats}</select>')
            + '</div>'
            + field("url", "Link", inp("url", "url", extra=' placeholder="https://"'))
            + field("cost", "Cost", inp("cost", extra=' maxlength="60" placeholder="Free, $10, suggested donation"'))
            + field("description", "Details", f'<textarea id="{form_id}-description" name="description" rows="4" maxlength="1200"></textarea>')
            + '<div class="field-row">'
            + field("name", "Your name", inp("name", required=True, extra=' maxlength="80" autocomplete="name"'))
            + field("email", "Your email", inp("email", "email", required=True, extra=' autocomplete="email"'))
            + '</div>'
            + f'<div class="field hp" aria-hidden="true"><label for="{form_id}-website">Website</label>'
              f'<input id="{form_id}-website" name="website" type="text" tabindex="-1" autocomplete="off"></div>'
            + f'<label class="check"><input type="checkbox" name="consent" required> I organize this event or have permission to list it.</label>'
            + '<p class="form-note">Your name and email stay with us; they are never shown on the site.</p>'
            + '<div class="form-actions"><button class="submit" type="submit">Send it in</button>'
              '<span class="form-status" role="status" aria-live="polite"></span></div>'
            '</form>')

def add_page(now: datetime, sources: dict[str, dict]) -> str:
    rel = "../"
    body = (head("add", rel) +
            f'<main class="content add" id="main"><div class="hero-text"><div class="hero-title"><h1>Add an event</h1>{stickers()}</div>'
            f'<div class="dateline">Free listing · {esc(REGION)}</div></div>'
            f'<p class="add-intro">{esc(ADD_INTRO)}</p>'
            + submission_form(rel, sources, "add-form") +
            f'<a class="back" href="{rel}">Back to events →</a></main>' + footer(rel))
    return page(f"{SITE_NAME} · Add an event", body, rel,
                f"List a community event from {REGION} on Slack Tide. Free, read by a person.", now)

# ---------------------------------------------------------------- about

def about_page(now: datetime) -> str:
    """A short description of the site, for now: what it is, where the listings come from, who
    decides what goes up and how to take part. The copy is the editors' to rewrite."""
    rel = "../"
    towns = ", ".join(config.TOWNS[:-1]) + " and " + config.TOWNS[-1]
    mail = CONTACT.replace("mailto:", "")
    parts = [
        ("What this is",
         "Slack Tide is a community events calendar for the South Coast of Massachusetts and the Sakonnet "
         f"shore of Rhode Island, {esc(REGION)}. Gigs, markets, walks, talks and fundraisers in one place, "
         "run as a nonprofit."),
        ("Where the listings come from",
         "Towns, libraries, land trusts, venues and local groups already keep their own calendars. We read "
         f"those every day, fold repeating dates into one listing and sort everything into {len(config.CATEGORIES)} "
         "categories. Every listing links back to the people putting the event on."),
        ("Who decides what goes up",
         "A person reads every listing before it lands here. There are no accounts, no ratings and no comments."),
        ("Take part",
         f'Running something? <a href="{rel}add/">Add an event</a>, or tell us about a calendar we should be '
         f'reading. Standing clubs and meetups are listed under <a href="{rel}groups/">Groups</a>. '
         f'Spotted something wrong, or want to help? Write to <a href="{CONTACT}">{esc(mail)}</a>.'),
        ("The towns", f"{esc(towns)}."),
    ]
    prose = "".join(f'<section><h2>{esc(h)}</h2><p>{text}</p></section>' for h, text in parts)
    body = (head("about", rel) +
            f'<main class="content about" id="main">{tide_note("about-tide-note")}<div class="hero-text"><div class="hero-title"><h1>About</h1>{stickers()}</div>'
            f'<div class="dateline">{len(config.TOWNS)} towns · {esc(REGION)}</div></div>'
            f'<div class="about-prose">{prose}</div>'
            f'<a class="back" href="{rel}">Back to events →</a></main>' + footer(rel))
    return page(f"{SITE_NAME} · About", body, rel,
                f"Slack Tide is a community events calendar for {REGION}, gathered from the calendars local "
                "organizations already keep and read by a person.", now)

# ---------------------------------------------------------------- calendar

CAL_SHOW = 3   # events shown per day cell on the desktop before "+N more"
DOW = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"]

def month_span(now: datetime) -> list[tuple[int, int]]:
    """(year, month) for every month the 60-day window touches, this month first."""
    out, d, last = [], now.date().replace(day=1), (now + timedelta(days=config.WINDOW_DAYS)).date()
    while d <= last:
        out.append((d.year, d.month))
        d = (d.replace(day=28) + timedelta(days=4)).replace(day=1)
    return out

def month_label(year: int, month: int) -> str:
    return date(year, month, 1).strftime("%B %Y")

def month_href(year: int, month: int, now: datetime, rel: str) -> str:
    """This month lives at calendar/, the others at calendar/YYYY-MM/."""
    if (year, month) == (now.year, now.month):
        return f"{rel}calendar/"
    return f"{rel}calendar/{year:04d}-{month:02d}/"

def month_entries(series: list[dict], year: int, month: int) -> dict[date, list[dict]]:
    """Every occurrence in the month, by day, all-day first then by time. Every series shows
    on each of its dates here; the collapse is for the lists, not the calendar."""
    days: dict[date, list[dict]] = {}
    for s in series:
        for o in s["occurrences"]:
            start = _parse(o["start"])
            if (start.year, start.month) == (year, month):
                days.setdefault(start.date(), []).append({"series": s, "start": start, "occ": o})
    for rows in days.values():
        rows.sort(key=lambda r: (not r["occ"].get("all_day"), r["start"], r["series"]["title"]))
    return days

def cal_event(row: dict, sources: dict) -> str:
    s, start, o = row["series"], row["start"], row["occ"]
    cat = primary_of(s)
    when = "All day" if o.get("all_day") else fmt_time_short(start)
    where = ", ".join(x for x in (s.get("venue"), s.get("town")) if x)
    return (f'<a class="cal-ev" href="{esc(s["url"] or "#")}" data-town="{esc(s["town"])}" {cat_attrs(s)} '
            f'data-series="{esc(s["id"])}" style="--cat: {stock_var(cat)}" '
            f'title="{esc(s["title"])} · {esc(where)} · {esc(source_name(s, sources))}">'
            f'<span class="cal-sw" aria-hidden="true"></span><span class="cal-time">{esc(when)}</span>'
            f'<span class="cal-title">{esc(s["title"])}</span><span class="cal-where">{esc(where)}</span></a>')

def calendar_page(events: dict, now: datetime, year: int, month: int, rel: str) -> str:
    sources = source_index()
    live = published(events["series"])
    days = month_entries(live, year, month)
    months = month_span(now)
    first = date(year, month, 1)
    last = (first.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
    # Sunday-first grid, padded to whole weeks with the neighbouring months' days.
    lead = (first.weekday() + 1) % 7
    cursor = first - timedelta(days=lead)
    cells = []
    today = now.date()
    while cursor <= last or len(cells) % 7:
        rows = days.get(cursor, []) if first <= cursor <= last else []
        flags = ""
        if cursor < first or cursor > last:
            flags += " data-outside"
        if cursor == today:
            flags += " data-today"
        if cursor < today:
            flags += " data-past"
        if not rows:
            flags += " data-empty"
        evs = "".join(cal_event(r, sources) for r in rows)
        more = len(rows) - CAL_SHOW
        cells.append(f'<div class="cal-day" data-date="{cursor.isoformat()}"{flags}>'
                     f'<span class="cal-num"><span class="cal-dow">{DOW[(cursor.weekday() + 1) % 7]}</span> {cursor.day}</span>'
                     f'<div class="cal-list">{evs}</div>'
                     f'<button class="cal-more" type="button"{"" if more > 0 else " hidden"}>+{max(more, 0)} more</button></div>')
        cursor += timedelta(days=1)
    i = months.index((year, month)) if (year, month) in months else -1
    prev_m = months[i - 1] if i > 0 else None
    next_m = months[i + 1] if 0 <= i < len(months) - 1 else None
    # Month stepper: one joined pair of square arrow buttons beside the month heading. The arrows
    # carry the month they lead to as their label; the end of the window shows the arrow greyed.
    def step(m, arrow, word):
        if not m:
            return f'<span class="cal-step is-off" aria-hidden="true">{arrow}</span>'
        label = esc(month_label(*m))
        return (f'<a class="cal-step" href="{month_href(*m, now, rel)}" rel="{word}" aria-label="{label}" title="{label}">'
                f'<span aria-hidden="true">{arrow}</span></a>')
    nav = f'<nav class="cal-nav" aria-label="Months">{step(prev_m, "←", "prev")}{step(next_m, "→", "next")}</nav>'
    n_rows = sum(len(r) for r in days.values())
    towns = Counter(r["series"]["town"] for rows in days.values() for r in rows)
    n_towns = len([t for t in towns if t])
    head_row = "".join(f'<span>{d}</span>' for d in DOW)
    body = (head("events", rel) +
            f'<main class="content cal" id="main">'
            + filters(towns, rel, view="calendar") +
            f'<div class="hero-text"><div class="hero-title"><h1>{esc(month_label(year, month))}</h1>{nav}{stickers()}</div>'
            f'<div class="dateline">{n_rows} listing{"" if n_rows == 1 else "s"} · {n_towns} town{"" if n_towns == 1 else "s"} · {esc(REGION)}</div></div>'
            f'<div class="cal-head" aria-hidden="true">{head_row}</div>'
            f'<div class="cal-grid">{"".join(cells)}</div>'
            f'<p class="empty" id="cal-empty"{" hidden" if n_rows else ""}>Nothing listed this month in this view.</p>'
            f'<a class="back" href="{rel}">Back to events →</a></main>' + footer(rel))
    return page(f"{SITE_NAME} · {month_label(year, month)}", body, rel,
                f"Every listing from {REGION} for {month_label(year, month)}, a month at a time. Every listing is read by a person.", now)

# ---------------------------------------------------------------- review queue

REPO = "cmandle/Slack-Tide"
APPROVALS_PATH = "approvals.yaml"
INGEST_WORKFLOW = "ingest.yml"

def fmt_when_long(start: datetime) -> str:
    return f'{start.strftime("%a %b")} {start.day} · {fmt_time(start)}'

def review_redirect(now: datetime) -> str:
    """/review/ was the queue's first home and is the address in the Sunday issues; it now lives
    on the admin page's Queue tab. Behind the same Access gate, so the redirect is safe."""
    return ('<!doctype html>\n<html lang="en-US"><head><meta charset="utf-8"><meta name="robots" content="noindex, nofollow">'
            '<meta http-equiv="refresh" content="0; url=../admin/#queue"><title>Slack Tide · Review queue</title></head>'
            '<body><p>The review queue has moved to <a href="../admin/#queue">the admin page</a>.</p></body></html>\n')

# ---------------------------------------------------------------- admin

TRACKER_PATH = "docs/sources-tracker.csv"
APPROVERS_PATH = "approvers.yaml"
ACTIONS = ["Add now", "Enable", "Build connector", "Write selectors", "Email for feed address", "Ask for export",
           "Offer the form", "Confirm domain", "Retry probe", "Keep as check", "Declined", "Done"]
TRACKER_SHOWN = ("Organisation", "Town", "Route", "Priority", "Wave", "Action", "Notes")

def load_tracker(root: Path = ROOT) -> list[dict]:
    p = root / TRACKER_PATH
    if not p.exists():
        return []
    import csv
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

def load_approvers(root: Path = ROOT) -> list[dict]:
    p = root / APPROVERS_PATH
    if not p.exists():
        return []
    import yaml
    return [a for a in (yaml.safe_load(p.read_text(encoding="utf-8")) or []) if isinstance(a, dict) and a.get("email")]

def tag(text: str, cls: str = "") -> str:
    return f'<span class="tag {cls}">{esc(text)}</span>'

def chevron_select(id_: str, label: str, options: list[tuple[str, str]], selected: str = "") -> str:
    opts = "".join(f'<option value="{esc(v)}"{" selected" if v == selected else ""}>{esc(t)}</option>' for v, t in options)
    return (f'<div class="select"><label class="visually-hidden" for="{id_}">{esc(label)}</label>'
            f'<select id="{id_}">{opts}</select>{chevron()}</div>')

def category_select(id_: str, current: str, original: str | None = None) -> str:
    """The approver's primary category control: the seven from config.CATEGORIES, the series'
    current primary selected, "Unclassified" when it has none. data-original is the classifier's
    own call, which admin.js compares against: only a difference becomes an override."""
    original = current if original is None else original
    opts = [f'<option value=""{" selected" if not current else ""}>Unclassified</option>']
    opts += [f'<option value="{esc(c)}"{" selected" if c == current else ""}>{esc(c)}</option>' for c in config.CATEGORIES]
    return (f'<div class="select rev-cat-select"><label class="visually-hidden" for="{id_}">Category</label>'
            f'<select id="{id_}" data-category-select data-original="{esc(original)}">{"".join(opts)}</select>{chevron()}</div>')

def edit_form(s: dict, prefix: str) -> str:
    """The approver's edit of a series, on a queue item and on a published one: the editable
    fields of config.EDITABLE_FIELDS prefilled with what the site shows, each carrying the
    pipeline's own value as data-original. admin.js sends a field only where the value differs
    from that, so the entry carries every override in force and nothing else; the primary
    category is the select beside the item, the boxes here add further categories."""
    orig = s.get("original") or {}
    def cur(key):
        return str(s.get(config.EDITABLE_FIELDS[key]) or "")
    def base(key):
        return str(orig[key] if key in orig else cur(key))
    def text(key, label, type_="text", extra=""):
        return (f'<div class="field"><label for="{prefix}-{key}">{label}</label>'
                f'<input id="{prefix}-{key}" type="{type_}" data-field="{key}" data-original="{esc(base(key))}" '
                f'value="{esc(cur(key))}" maxlength="{config.EDIT_MAX_LENGTH[key]}"{extra}></div>')
    towns = [f'<option value=""{" selected" if not cur("town") else ""}>No town</option>']
    towns += [f'<option value="{esc(t)}"{" selected" if t == cur("town") else ""}>{esc(t)}</option>' for t in config.TOWNS]
    cats = cats_of(s)
    also = "".join(f'<label class="check"><input type="checkbox" data-also value="{esc(c)}"{" checked" if c in cats[1:] else ""}> {esc(c)}</label>'
                   for c in config.CATEGORIES)
    return (f'<form class="rev-edit" id="{prefix}" data-edit-form hidden>'
            '<div class="field-row">' + text("title", "Title") + text("venue", "Venue") + '</div>'
            '<div class="field-row">'
            f'<div class="field"><label for="{prefix}-town">Town</label><select id="{prefix}-town" data-field="town" '
            f'data-original="{esc(base("town"))}">{"".join(towns)}</select></div>'
            + text("cost", "Cost", extra=' placeholder="Free, $10, suggested donation"')
            + text("url", "Link", "url", ' placeholder="https://"') + '</div>'
            f'<div class="field"><label for="{prefix}-description">Details</label>'
            f'<textarea id="{prefix}-description" data-field="description" data-original="{esc(base("description"))}" rows="3" '
            f'maxlength="{config.EDIT_MAX_LENGTH["description"]}">{esc(cur("description"))}</textarea></div>'
            f'<fieldset class="rev-also"><legend>Also in</legend>{also}</fieldset>'
            '<div class="rev-edit-bar"><button type="reset" class="rev-btn">Undo edits</button>'
            '<span class="form-note">Edits change what the site shows. The series keeps its id, so it stays approved and the edits are kept on every run.</span></div>'
            '</form>')

def edited_line(s: dict) -> str:
    if not s.get("edited_by"):
        return ""
    on = f' on {esc(s["edited_on"])}' if s.get("edited_on") else ""
    return f'<span class="rev-edited">Edited by {esc(s["edited_by"])}{on}</span>'

def queue_item(s: dict, sources: dict[str, dict]) -> str:
    """One pending series. A submission through the site shows its organiser details here and
    nowhere else, so the approver can judge it; they never reach a published record."""
    cat = primary_of(s)
    orig = s.get("original") or {}
    base_cats = orig["categories"] if "categories" in orig else cats_of(s)
    nxt = _parse(s["next_start"]) if s.get("next_start") else _parse(s["first_start"])
    occ = next((o for o in s["occurrences"] if o["start"] == s.get("next_start")), s["occurrences"][0])
    when = f'{nxt.strftime("%a %b")} {nxt.day}' + ("" if occ.get("all_day") else f" · {fmt_time(nxt)}")
    cadence = s.get("cadence", "once")
    if cadence != "once":
        when += f' · {cadence}, {s.get("count")} dates'
    where = ", ".join(x for x in (s.get("venue"), s.get("town")) if x) or "No venue or town"
    soon = '<span class="rev-soon">Within 7 days</span>' if s.get("soon") else ""
    summary = esc(s.get("summary") or "")
    src_name = source_name(s, sources)
    submitted = s["source_id"] == "submissions"
    link = f'<a href="{esc(s["url"])}" target="_blank" rel="noopener">View on {esc(src_name)} ↗</a>' if s.get("url") else ""
    badge = tag("Submitted", "sub") if submitted else tag(src_name, "src")
    extra = ('<button type="button" class="rev-btn" data-ask>Ask the sender</button>' if submitted else "")
    # data-title and data-venue are the pipeline's own spellings (the entry's reader fields);
    # data-categories the classifier's list, which admin.js compares the controls against.
    return (f'<article class="rev" data-id="{esc(s["id"])}" data-title="{esc(orig.get("title", s["title"]))}" data-venue="{esc(orig.get("venue", s.get("venue") or ""))}" '
            f'data-categories="{esc("|".join(base_cats))}" '
            f'data-source="{esc(s["source_id"])}" data-town="{esc(s.get("town") or "")}" data-start="{esc(s.get("next_start") or s["first_start"])}" '
            f'data-decision="" style="--cat: {stock_var(cat)}">'
            f'<div class="rev-main"><div class="rev-top"><span class="rev-swatch" aria-hidden="true"></span>'
            f'<span class="rev-cat">{esc(cat_title(s) or "Unclassified")}</span>{soon}{edited_line(s)}</div>'
            f'<h3 class="rev-title">{esc(s["title"])}</h3>'
            f'<div class="rev-meta">{esc(when)}</div><div class="rev-meta">{esc(where)}</div>'
            f'{"<p class=rev-summary>" + summary + "</p>" if summary else ""}'
            f'<div class="rev-source">{badge}{" · " + link if link else ""} · <code>{esc(s["id"])}</code></div>'
            f'{edit_form(s, "edit-" + s["id"])}</div>'
            '<div class="rev-actions">'
            '<button type="button" class="rev-btn rev-approve" data-decide="approved">Approve</button>'
            '<button type="button" class="rev-btn rev-reject" data-decide="rejected">Reject</button>'
            f'{category_select("cat-" + s["id"], cat, base_cats[0] if base_cats else "")}'
            '<button type="button" class="rev-btn" data-edit aria-expanded="false">Edit</button>'
            f'{extra}</div></article>')

def published_item(s: dict, sources: dict[str, dict], now: datetime) -> str:
    """One live series on the Queue tab's Published list: enough to recognise it, the primary
    category select and an Edit control. A change saves as a new approved entry carrying every
    override in force, so the series stays live and the edits are kept on every run."""
    cat = primary_of(s)
    orig = s.get("original") or {}
    base_cats = orig["categories"] if "categories" in orig else cats_of(s)
    nxt = next((_parse(o["start"]) for o in s["occurrences"] if _parse(o["start"]) >= now), _parse(s["last_start"]))
    when = f'{nxt.strftime("%a %b")} {nxt.day}'
    cadence = s.get("cadence", "once")
    if cadence != "once":
        when += f" · {cadence}"
    where = ", ".join(x for x in (s.get("venue"), s.get("town")) if x)
    edited = " · " + edited_line(s) if s.get("edited_by") else ""
    return (f'<div class="pub" data-id="{esc(s["id"])}" data-title="{esc(orig.get("title", s["title"]))}" data-venue="{esc(orig.get("venue", s.get("venue") or ""))}" '
            f'data-categories="{esc("|".join(base_cats))}" '
            f'data-source="{esc(s["source_id"])}" data-town="{esc(s.get("town") or "")}" style="--cat: {stock_var(cat)}">'
            f'<span class="rev-swatch" aria-hidden="true"></span>'
            f'<span class="pub-main"><span class="pub-title">{esc(s["title"])}</span>'
            f'<span class="pub-meta">{esc(when)} · {esc(where)} · {esc(source_name(s, sources))}{edited}</span></span>'
            f'{category_select("pubcat-" + s["id"], cat, base_cats[0] if base_cats else "")}'
            '<button type="button" class="rev-btn" data-edit aria-expanded="false">Edit</button>'
            f'{edit_form(s, "pubedit-" + s["id"])}</div>')

def admin_queue(pending: dict, sources: dict[str, dict], live: list[dict], now: datetime) -> str:
    rows = pending.get("series", [])
    items = "".join(queue_item(s, sources) for s in rows)
    present = sorted({r["source_id"] for r in rows})
    src_opts = [("", "All sources")] + [(sid, sources.get(sid, {}).get("name", sid)) for sid in present]
    n, soon = pending.get("pending_count", len(rows)), pending.get("soon_count", 0)
    live_sorted = sorted(live, key=lambda s: (s.get("town") or "~", s["title"].lower()))
    pubs = "".join(published_item(s, sources, now) for s in live_sorted)
    return (f'<section class="adm-section" id="queue"><h2><span>Review queue</span><span>{n} waiting · {soon} within 7 days</span></h2>'
            '<p class="add-intro">Approve what should publish, reject what should not, then save. New dates on an approved '
            'series publish on their own; a series the source retitles or moves comes back here. The site changes on the next pipeline run. '
            'The category on each item is the classifier\'s call; change it, or open Edit to fix the title, place, cost, link or details '
            'and add further categories, and the changes are kept on every run.</p>'
            '<div class="adm-filters">' + chevron_select("q-source", "Source", src_opts)
            + chevron_select("q-sort", "Order", [("soon", "Soonest first"), ("town", "By town"), ("source", "By source")]) + '</div>'
            f'<div class="rev-list" id="rev-list">{items}</div>'
            f'<p class="empty" id="rev-empty"{"" if not rows else " hidden"}>Nothing is waiting. Enjoy the evening.</p>'
            f'<details class="pub-list" id="pub-list"><summary>Published series · {len(live_sorted)} live · edit a live listing here</summary>'
            '<p class="add-intro">Everything approved and in the window, by town. Pick a different category, or open Edit to change '
            'what the site shows, then save; the series stays live and keeps the edits on every run. Pick Unclassified with no '
            'other edits to hand it back to the classifier.</p>'
            f'<div class="pub-rows">{pubs}</div></details>'
            '<div class="rev-bar"><span class="rev-count" id="rev-count">0 decisions</span>'
            '<button type="button" class="submit" id="rev-save" disabled>Save decisions</button>'
            '<button type="button" class="rev-btn" data-run>Run the pipeline now</button>'
            '<span class="form-status" data-status role="status" aria-live="polite"></span></div></section>')

def admin_sources(report: dict, sources: dict[str, dict], tracker: list[dict]) -> str:
    rows = ""
    for sid, s in sources.items():
        run = (report.get("sources") or {}).get(sid)
        err = (report.get("errors") or {}).get(sid)
        if err:
            state = tag("error", "warn")
        elif not s.get("enabled", True):
            state = tag("off", "off")
        else:
            state = tag(s.get("role", "primary"), "ok" if s.get("role", "primary") == "primary" else "src")
        rows += (f'<tr><td class="t">{esc(s["name"])}</td><td>{esc(s.get("town") or "any")}</td><td>{esc(s["kind"])}</td><td>{state}</td>'
                 f'<td>{run["rows"] if run else "·"}</td><td>{str(run["seconds"]) + " s" if run else "·"}</td>'
                 f'<td class="note">{esc(err or (s.get("note") or ""))}</td></tr>')
    towns = sorted({r.get("Town", "") for r in tracker if r.get("Town")})
    trs = ""
    for i, r in enumerate(tracker):
        if r.get("Status") not in ("Candidate", "Disabled"):
            continue
        opts = "".join(f'<option{" selected" if a == r.get("Action") else ""}>{a}</option>' for a in ACTIONS)
        trs += (f'<tr class="trk" data-row="{i}" data-town="{esc(r.get("Town", ""))}" data-wave="{esc(r.get("Wave", ""))}" data-action="{esc(r.get("Action", ""))}">'
                f'<td class="t">{esc(r.get("Organisation", ""))}<span class="sub">{esc(r.get("Domain", ""))}</span></td>'
                f'<td>{esc(r.get("Town", ""))}</td><td>{esc(r.get("Route", ""))}<span class="sub">{esc(r.get("Platform found", ""))}</span></td>'
                f'<td>{esc(r.get("Priority", ""))}</td><td>{esc(r.get("Wave", ""))}</td>'
                f'<td><select data-field="Action">{opts}</select></td>'
                f'<td><input type="text" data-field="Notes" value="{esc(r.get("Notes", ""))}" placeholder="who, when, what they said"></td></tr>')
    town_opts = [("", "All towns")] + [(t, t) for t in towns]
    return ('<section class="adm-section" id="sources" hidden><h2><span>Sources in the registry</span>'
            f'<span>last run: weekend of {esc((report.get("weekend_gate") or {}).get("saturday", ""))}</span></h2>'
            '<table class="tbl"><thead><tr><th>Source</th><th>Town</th><th>Kind</th><th>State</th><th>Rows</th><th>Time</th><th>Note or error</th></tr></thead>'
            f'<tbody>{rows}</tbody></table>'
            '<h2><span>Candidates and outreach</span><span>docs/sources-tracker.csv</span></h2>'
            '<div class="adm-filters">' + chevron_select("t-town", "Town", town_opts)
            + chevron_select("t-wave", "Wave", [("", "Any wave"), ("1", "Wave 1"), ("2", "Wave 2"), ("3", "Wave 3"), ("4", "Wave 4")])
            + chevron_select("t-action", "Action", [("", "Any action")] + [(a, a) for a in ACTIONS]) + '</div>'
            '<table class="tbl" id="trk"><thead><tr><th>Organisation</th><th>Town</th><th>Route found</th><th>Priority</th><th>Wave</th><th>Action</th><th>Notes and contact log</th></tr></thead>'
            f'<tbody>{trs}</tbody></table>'
            '<div class="rev-bar"><span class="rev-count" id="trk-count">0 changes</span>'
            '<button type="button" class="submit" id="trk-save" disabled>Save the tracker</button>'
            '<span class="form-status" data-status role="status" aria-live="polite"></span></div></section>')

def run_stamp(iso) -> str:
    """'Sat Dec 26, 11:55 AM' in the site's time zone for one of the run report's timestamps;
    '' for a missing or unreadable one."""
    try:
        d = datetime.fromisoformat(str(iso)).astimezone(ZoneInfo(config.TZ))
    except ValueError:
        return ""
    return f'{d.strftime("%a %b")} {d.day}, {fmt_time(d)}'

def carried_note(f: dict) -> str:
    """What became of a failing source's listings, for the Runs tab: one of the report's
    `failing` entries (carryover.py) as a sentence. '' for a report from before the carry-over."""
    if not f:
        return ""
    good = run_stamp(f.get("last_good"))
    n = f.get("carried_over") or 0
    if n:
        live = f.get("carried_approved") or 0
        until = run_stamp(f.get("carried_until"))
        return (f'{n} series carried over from the last good run{", " + good if good else ""}; {live} of them published. '
                + (f'Kept until {until} if it keeps failing.' if until else ""))
    why = str(f.get("not_carried") or "")
    if why == carryover.CHECK:
        return ("A check source, so nothing to carry over: its rows are never published. "
                "The coverage check below covers only the check sources that answered.")
    if why == carryover.EXPIRED:
        return (f'Not carried over: last read {good or "too long ago"}, more than {config.CARRY_OVER_DAYS} days ago. '
                'Its listings are off the site.')
    if why == carryover.NOTHING:
        return "Nothing to carry over: it had no listings in the last good run."
    if why == carryover.ALL_PAST:
        return "Nothing to carry over: every date it had has passed."
    return f"Not carried over: {why}." if why else ""

def admin_runs(report: dict) -> str:
    g = report.get("weekend_gate") or {}
    ap = report.get("approval") or {}
    rc = report.get("reconcile") or {}
    errors = report.get("errors") or {}
    failing = report.get("failing") or {}
    retried = report.get("retried") or {}
    missed = rc.get("check_missed") or []
    by_venue: Counter = Counter()
    for m in missed:
        by_venue[m.get("venue") or "(no venue)"] += 1
    top = ", ".join(f"{v} ({n})" for v, n in by_venue.most_common(5))
    def stat(value, label, cls=""):
        return f'<div class="stat {cls}"><b>{esc(value)}</b><span>{esc(label)}</span></div>'
    err_rows = ""
    for k, v in errors.items():
        f = failing.get(k) or {}
        runs = f.get("runs") or 0
        since = run_stamp(f.get("since")) or "·"
        streak = f'<span class="sub">{runs} failed runs in a row</span>' if runs > 1 else ""
        err_rows += (f'<tr><td class="t">{esc(k)}</td><td class="note">{esc(v)}</td><td>{esc(since)}{streak}</td>'
                     f'<td class="note">{esc(carried_note(f)) or "·"}</td></tr>')
    second = ("" if not retried else
              '<p class="add-intro">Answered on the second try this run, so nothing of theirs was lost: '
              + esc("; ".join(f"{k} (the first try said {v})" for k, v in retried.items())) + '.</p>')
    return ('<section class="adm-section" id="runs" hidden><h2><span>Last run</span><span>twice daily · 10:17 and 22:17 UTC</span></h2>'
            '<div class="stat-row">'
            + stat(report.get("primary_rows", 0), "rows read") + stat(report.get("series", 0), "series")
            + stat(ap.get("approved", 0), "published", "ok") + stat(ap.get("pending", 0), "waiting")
            + stat(len(errors), "source errors", "bad" if errors else "ok")
            + stat(f'{g.get("series", 0)} / {len(g.get("towns") or {})}', "weekend gate: series / towns (50 / 5)", "ok" if g.get("passes") else "bad")
            + '</div>'
            + ('<table class="tbl"><thead><tr><th>Source with an error</th><th>What it said</th><th>Failing since</th>'
               f'<th>Its listings</th></tr></thead><tbody>{err_rows}</tbody></table>' if errors else "")
            + second
            + '<table class="tbl"><thead><tr><th>Check sources</th><th>Rows matched</th><th>Series we miss</th><th>Top missed venues</th></tr></thead><tbody>'
            f'<tr><td class="t">{esc(", ".join(rc.get("check_towns") or []))}</td><td>{rc.get("check_matched", 0)} of {rc.get("check_total", 0)}</td>'
            f'<td>{rc.get("check_missed_series", 0)}</td><td class="note">{esc(top)}</td></tr></tbody></table>'
            '<div class="rev-bar"><button type="button" class="rev-btn" data-run>Run the pipeline now</button>'
            f'<a class="rev-btn" href="https://github.com/{REPO}/issues?q=is%3Aissue+label%3Areview" target="_blank" rel="noopener">Open the Sunday issue ↗</a>'
            f'<a class="rev-btn" href="https://github.com/{REPO}/actions/workflows/{INGEST_WORKFLOW}" target="_blank" rel="noopener">Run history ↗</a>'
            '<span class="form-status" data-status role="status" aria-live="polite"></span>'
            '<span class="form-note">Each run commits data/ and site/ and starts the deploy.</span></div></section>')

def admin_people(approvers: list[dict]) -> str:
    rows = ""
    for a in approvers:
        role = a.get("role", "approver")
        rows += (f'<tr data-email="{esc(a["email"])}"><td class="t">{esc(a.get("name") or "")}</td><td>{esc(a["email"])}</td>'
                 f'<td>{tag(role, "ok" if role == "admin" else "src")}</td><td>{esc(str(a.get("added") or ""))}</td>'
                 '<td><button type="button" class="rev-btn" data-remove>Remove</button></td></tr>')
    return ('<section class="adm-section" id="people" hidden><h2><span>Approvers</span><span>approvers.yaml and the Access policy</span></h2>'
            '<p class="add-intro">Anyone listed here can sign in to this page with an email code, and their address goes on every decision '
            'they save. This list is the record; the gate itself is the Cloudflare Access policy, which must carry the same addresses '
            'until the admin service keeps the two in step.</p>'
            '<table class="tbl" id="ppl"><thead><tr><th>Name</th><th>Email</th><th>Role</th><th>Added</th><th></th></tr></thead>'
            f'<tbody>{rows}</tbody></table>'
            '<h2><span>Add an approver</span><span></span></h2>'
            '<form class="add-form" id="ppl-form" novalidate><div class="field-row">'
            '<div class="field"><label for="ap-name">Name</label><input id="ap-name" type="text" maxlength="60" required></div>'
            '<div class="field"><label for="ap-email">Email</label><input id="ap-email" type="email" required></div>'
            '<div class="field"><label for="ap-role">Role</label><select id="ap-role"><option value="approver">Approver</option><option value="admin">Admin</option></select></div></div>'
            '<p class="form-note">Approvers decide on listings. Admins also edit sources, run the pipeline and manage this list. '
            'The person gets no email from us; they sign in with a code the first time they open the page.</p>'
            '<div class="form-actions"><button class="submit" type="submit">Add approver</button>'
            '<span class="form-status" data-status role="status" aria-live="polite"></span></div></form>'
            f'<div class="rev-bar"><span class="form-note">Then add the same address to the Access policy: Zero Trust, Access controls, Applications, Slack-Tide Admin, Approvers. '
            f'<a href="https://one.dash.cloudflare.com/" target="_blank" rel="noopener">Open Cloudflare ↗</a></span></div></section>')

def admin_page(now: datetime, pending: dict, report: dict, sources: dict[str, dict], tracker: list[dict], approvers: list[dict],
               live: list[dict] | None = None, library: bool = False) -> str:
    rel = "../"
    live = live or []
    gen = pending.get("generated_at", "")
    gen_txt = _parse(gen).astimezone(now.tzinfo).strftime("%a %b %d, %I:%M %p").replace(" 0", " ") if gen else "unknown"
    n_cand = sum(1 for r in tracker if r.get("Status") in ("Candidate", "Disabled"))
    tabs = (f'<nav class="adm-tabs" aria-label="Admin sections">'
            f'<a class="adm-tab" href="#queue" aria-current="page">Queue<span class="n">{pending.get("pending_count", 0)}</span></a>'
            f'<a class="adm-tab" href="#sources">Sources<span class="n">{len(sources)} · {n_cand}</span></a>'
            '<a class="adm-tab" href="#runs">Runs</a>'
            f'<a class="adm-tab" href="#people">People<span class="n">{len(approvers)}</span></a></nav>')
    # Who is signed in, from Cloudflare Access. Saves go to the admin service on /admin/api/ (worker/),
    # which takes the approver's name from the same sign-in; there is nothing to set up on the page.
    # The strip also carries the way to the library (LIBRARY above) when the build copied it:
    # admin.js rewrites the who span only, so the link stands whatever the sign-in says.
    lib = '<a class="gate-link" href="library/">Icon and artwork library →</a>' if library else ""
    gate = f'<div class="gate" id="gate"><span class="who" id="who">Checking who is signed in…</span>{lib}</div>'
    body = (head("events", rel) +
            f'<main class="content admin" id="main" data-repo="{REPO}" data-approvals="{APPROVALS_PATH}" data-tracker="{TRACKER_PATH}" '
            f'data-approvers="{APPROVERS_PATH}" data-workflow="{INGEST_WORKFLOW}">'
            f'<div class="hero-text"><div class="hero-title"><h1>Admin</h1>{stickers()}</div>'
            f'<div class="dateline">Not public · queue as of {esc(gen_txt)}</div></div>'
            + gate + tabs + admin_queue(pending, sources, live, now) + admin_sources(report, sources, tracker) + admin_runs(report) + admin_people(approvers) +
            f'<a class="back" href="{rel}">Back to events →</a></main>' + footer(rel))
    return page(f"{SITE_NAME} · Admin", body, rel, "The approvers' page. Not for the public.", now,
                noindex=True, scripts=("site.js", "admin.js"))

# ---------------------------------------------------------------- map

# One pin per place with a listing still to come, from venues.yaml; a listing whose venue has
# no coordinates sits on its town's pin at the town centre (config.TOWN_CENTERS), marked
# approximate. Leaflet is vendored in site_assets/vendor/leaflet (BSD 2-clause). The basemap is
# the OpenStreetMap Foundation's standard tiles, which need no key and allow light use with
# attribution (a community site at this traffic is light use; CARTO's free basemaps started
# demanding a key on 2026-11-08, which is why they are not used); a CSS filter in site.css
# quietens them toward the paper. Changing provider is this constant and the attribution.
MAP_SHOW = 3   # listings shown per place before "+N more"
MAP_TILES = "https://tile.openstreetmap.org/{z}/{x}/{y}.png"
MAP_SUBDOMAINS = ""
MAP_ATTRIBUTION = '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
MAP_BOUNDS = ((41.45, -71.30), (41.85, -70.55))   # Little Compton to Wareham, when nothing is pinned
MAP_INTRO = ("Every place with a listing coming up. Click a pin or a place for its dates. A dashed pin is a town "
             "center standing in for venues we have not pinned yet.")

def venue_index(venues: list[dict]) -> dict[str, dict]:
    """venue_key of every name and alias in venues.yaml, to its entry."""
    out: dict[str, dict] = {}
    for v in venues:
        for raw in [v["name"]] + list(v.get("aliases") or []):
            k = venue_key(str(raw))
            if k:
                out[k] = v
    return out

def map_places(series: list[dict], venues: list[dict], now: datetime) -> tuple[list[dict], int]:
    """Published series with a date still to come, grouped into places. A series at a venue the
    file knows, with coordinates, gets that pin. One at a venue without coordinates, or at a venue
    the file does not know, joins its town's approximate pin. One with neither venue nor town is
    left off and counted. Returns (places in town order, left off)."""
    index = venue_index(venues)
    places: dict[str, dict] = {}
    unplaced = 0
    for s in series:
        nxt = next_occurrence(s, now)
        if not nxt:
            continue
        start, occ = nxt
        raw = s.get("venue") or ""
        v = index.get(venue_key(raw)) if raw else None
        if v and v.get("lat") is not None and v.get("lon") is not None:
            p = places.setdefault("v:" + v["id"], {
                "id": v["id"], "name": v["name"], "town": v.get("town") or s.get("town") or "",
                "lat": float(v["lat"]), "lon": float(v["lon"]), "address": v.get("address") or "",
                "url": v.get("url") or "", "approx": False, "rows": []})
        else:
            town = (v.get("town") if v else "") or s.get("town") or ""
            if town not in config.TOWN_CENTERS:
                unplaced += 1
                continue
            lat, lon = config.TOWN_CENTERS[town]
            p = places.setdefault("t:" + town, {
                "id": "town-" + slug(town), "name": town, "town": town, "lat": lat, "lon": lon,
                "address": "", "url": "", "approx": True, "rows": []})
        p["rows"].append({"series": s, "start": start, "occ": occ})
    order = {t: i for i, t in enumerate(config.TOWNS)}
    for p in places.values():
        p["rows"].sort(key=lambda r: (r["start"], r["series"]["title"]))
        fams = Counter(family_of(primary_of(r["series"])) for r in p["rows"])
        p["family"] = fams.most_common(1)[0][0] if fams else ""
    out = sorted(places.values(), key=lambda p: (order.get(p["town"], len(order)), p["approx"], p["name"].lower()))
    return out, unplaced

def place_event(row: dict, show_venue: bool) -> str:
    s, start, o = row["series"], row["start"], row["occ"]
    cat = primary_of(s)
    day = f'{start.strftime("%a").upper()} {start.strftime("%b").upper()} {start.day}'
    when = "All day" if o.get("all_day") else fmt_time(start)
    cadence = s.get("cadence") or "once"
    if cadence != "once":
        when += f" · {cadence}"
    venue = f'<span class="pe-venue">{esc(s["venue"])}</span>' if show_venue and s.get("venue") else ""
    return (f'<a class="place-ev" href="{esc(s["url"] or "#")}" data-town="{esc(s["town"])}" {cat_attrs(s)} '
            f'data-series="{esc(s["id"])}" style="--cat: {stock_var(cat)}">'
            f'<span class="cal-sw" aria-hidden="true"></span><span class="pe-when">{esc(day)} · {esc(when)}</span>'
            f'<span class="pe-title">{esc(s["title"])}</span>{venue}</a>')

def place_card(p: dict) -> str:
    fams = sorted({family_of(c) for r in p["rows"] for c in cats_of(r["series"])} - {""})
    rows = "".join(place_event(r, show_venue=p["approx"]) for r in p["rows"])
    more = len(p["rows"]) - MAP_SHOW
    if p["approx"]:
        name = f'{esc(p["name"])}<span class="place-approx">Town center, exact places to come</span>'
    elif p["url"]:
        name = f'<a href="{esc(p["url"])}" rel="noopener" target="_blank">{esc(p["name"])}</a>'
    else:
        name = esc(p["name"])
    addr = f'<div class="place-addr">{esc(p["address"])}</div>' if p["address"] else ""
    return (f'<article class="place" id="place-{esc(p["id"])}" data-place="{esc(p["id"])}" data-town="{esc(p["town"])}" '
            f'data-cats="{esc(" ".join(fams))}" data-family="{esc(p["family"])}" data-lat="{p["lat"]:.5f}" data-lon="{p["lon"]:.5f}" '
            f'data-approx="{1 if p["approx"] else 0}" style="--cat: {fam_var(p["family"])}">'
            f'<div class="place-head"><span class="place-pin" aria-hidden="true"></span><h3 class="place-name">{name}</h3>'
            f'<span class="wk-chip">{esc(p["town"])}</span></div>{addr}'
            f'<div class="place-events">{rows}</div>'
            f'<button class="place-more" type="button"{"" if more > 0 else " hidden"}>+{max(more, 0)} more</button></article>')

def map_page(events: dict, venues: list[dict], now: datetime) -> str:
    """The Map view of Events. Built from the DESIGN.md vocabulary without a canvas artboard
    (like the calendar and the groups directory): the control row with Map pressed, the map in
    a 1 px ink frame, the places as outlined cards beside it on the desktop and below it on the
    phone. map.js draws the pins from the cards' data attributes; nothing is listed twice."""
    rel = "../"
    live = published(events["series"])
    places, unplaced = map_places(live, venues, now)
    towns: Counter = Counter()
    for p in places:
        towns.update(r["series"]["town"] for r in p["rows"])
    n_series = sum(len(p["rows"]) for p in places)
    n_pinned = sum(1 for p in places if not p["approx"])
    n_towns = len([t for t in towns if t])
    cards = "".join(place_card(p) for p in places)
    note = MAP_INTRO
    if unplaced:
        note += f" {unplaced} listing{'' if unplaced == 1 else 's'} with no venue or town {'is' if unplaced == 1 else 'are'} not on the map."
    body = (head("events", rel) +
            '<main class="content map-page" id="main">'
            + filters(towns, rel, view="map") +
            f'<div class="hero-text"><div class="hero-title"><h1>Map</h1>{stickers()}</div>'
            f'<div class="dateline">{n_pinned} place{"" if n_pinned == 1 else "s"} · {n_series} listing{"" if n_series == 1 else "s"} · '
            f'{n_towns} town{"" if n_towns == 1 else "s"} · {esc(REGION)}</div></div>' +
            '<div class="map-layout">'
            f'<div class="map-stage"><div class="map" id="map" role="region" aria-label="Map of places with listings" tabindex="0" '
            f'data-tiles="{esc(MAP_TILES)}" data-subdomains="{MAP_SUBDOMAINS}" data-attribution="{esc(MAP_ATTRIBUTION)}" '
            f'data-bounds="{MAP_BOUNDS[0][0]},{MAP_BOUNDS[0][1]},{MAP_BOUNDS[1][0]},{MAP_BOUNDS[1][1]}" data-show="{MAP_SHOW}"></div>'
            '<noscript><p class="empty">The map needs JavaScript; the places are listed here.</p></noscript></div>'
            f'<section class="places" aria-labelledby="places-h"><h2 id="places-h"><span>Places</span>'
            f'<span class="range" id="places-count">{len(places)} place{"" if len(places) == 1 else "s"}</span></h2>'
            f'<div class="place-list" id="place-list">{cards}</div>'
            f'<p class="empty" id="map-empty"{" hidden" if places else ""}>Nothing on the map in this view.</p></section>'
            '</div>'
            f'<p class="map-note">{esc(note)}</p>'
            f'<a class="back" href="{rel}">Back to events →</a></main>' + footer(rel))
    return page(f"{SITE_NAME} · Map", body, rel,
                f"Every venue with a listing coming up, from {REGION}, on one map. Every listing is read by a person.",
                now, scripts=("vendor/leaflet/leaflet.js", "site.js", "map.js"), styles=("vendor/leaflet/leaflet.css",))

# ---------------------------------------------------------------- groups & meetups

GROUPS_PATH = "groups.yaml"
GROUP_LINKS = [("website", "Website"), ("luma", "Luma"), ("meetup", "Meetup"), ("instagram", "Instagram"),
               ("facebook", "Facebook"), ("email", "Email")]
GROUPS_INTRO = ("Standing groups along the coast: who they are, what they are for and where to find them. "
                "When a group publishes dates, they are on the Events page too.")

def load_groups(root: Path = ROOT) -> list[dict]:
    """groups.yaml at the repository root: the directory behind /groups/. A missing file is an
    empty directory, not an error, so the site still builds."""
    import yaml
    p = root / GROUPS_PATH
    if not p.exists():
        return []
    rows = yaml.safe_load(p.read_text(encoding="utf-8")) or []
    return [g for g in rows if isinstance(g, dict) and g.get("id") and g.get("name")]

def next_dates(series: list[dict], source_id: str, now: datetime, limit: int = 2) -> list[tuple[datetime, dict, dict]]:
    """The next `limit` published occurrences from one registry source, soonest first: what a
    group's card shows under "Next" when the group's events come through the pipeline."""
    rows = []
    for s in published(series):
        if s.get("source_id") != source_id:
            continue
        for o in s.get("occurrences", []):
            start = _parse(o["start"])
            if start >= now - timedelta(hours=3):
                rows.append((start, o, s))
    rows.sort(key=lambda r: r[0])
    return rows[:limit]

def group_card(g: dict, series: list[dict], now: datetime) -> str:
    links = []
    if g.get("website"):
        links.append(("website", g["website"]))
    for key, _ in GROUP_LINKS[1:]:
        u = (g.get("links") or {}).get(key)
        if u and u != g.get("website"):
            links.append((key, u))
    labels = dict(GROUP_LINKS)
    links_html = "".join(
        f'<a class="btn" href="mailto:{esc(u)}">{labels[k]}</a>' if k == "email" else
        f'<a class="btn" href="{esc(u)}" rel="noopener" target="_blank">{labels[k]} ↗</a>'
        for k, u in links)
    meta = ""
    if g.get("area"):
        meta += f'<span class="wk-chip">{esc(g["area"])}</span>'
    if g.get("meets"):
        meta += f'<span class="gc-meets">{esc(g["meets"])}</span>'
    join = f'<p class="gc-join">{esc(g["join"])}</p>' if g.get("join") else ""
    nxt = ""
    if g.get("source_id"):
        items = "".join(
            f'<span class="gc-next-item"><a href="{esc(s["url"] or "#")}">{esc(s["title"])}</a> <span class="gc-when">{esc(fmt_when_long(start))}</span></span>'
            for start, o, s in next_dates(series, g["source_id"], now))
        if items:
            nxt = f'<div class="gc-next"><span class="gc-label">Next</span>{items}</div>'
    return (f'<article class="group-card" id="{esc(slug(g["id"]))}" data-group="{esc(g["id"])}">'
            f'<h2 class="gc-name">{esc(g["name"])}</h2>'
            + (f'<div class="gc-meta">{meta}</div>' if meta else "")
            + (f'<p class="gc-purpose">{esc(g["purpose"])}</p>' if g.get("purpose") else "")
            + join
            + (f'<div class="gc-links">{links_html}</div>' if links_html else "")
            + nxt + '</article>')

def groups_page(groups: list[dict], events: dict, now: datetime) -> str:
    """The directory. DESIGN.md names Groups as a directory with its layout to follow; this page
    uses the Events vocabulary (outlined cards, mono labels, .btn links) until the canvas draws one."""
    rel = "../"
    n = len(groups)
    cards = "".join(group_card(g, events["series"], now) for g in groups)
    empty = '' if n else '<p class="empty">No groups listed yet.</p>'
    body = (head("groups", rel) +
            f'<main class="content groups" id="main"><div class="hero-text"><div class="hero-title"><h1>Groups</h1>{stickers()}</div>'
            f'<div class="dateline">{n} group{"" if n == 1 else "s"} · {esc(REGION)}</div></div>'
            f'<p class="intro">{esc(GROUPS_INTRO)}</p>'
            f'<div class="groups-grid">{cards}</div>{empty}'
            f'<a class="cta" href="{rel}add/">Tell us about a group</a>'
            f'<a class="back" href="{rel}">Back to events →</a></main>' + footer(rel))
    return page(f"{SITE_NAME} · Groups", body, rel,
                f"Standing groups, clubs and meetups from {REGION}: what they are for and where to find them.", now)

# ---------------------------------------------------------------- build

def write_assets(out: Path) -> dict:
    assets = out / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    tokens = DESIGN / "tokens.css"
    used = {"tokens": tokens if tokens.exists() else ASSETS / "tokens.css"}
    shutil.copyfile(used["tokens"], assets / "tokens.css")
    shutil.copyfile(ASSETS / "site.css", assets / "site.css")
    shutil.copyfile(ASSETS / "site.js", assets / "site.js")
    shutil.copyfile(ASSETS / "map.js", assets / "map.js")
    shutil.copyfile(ASSETS / "admin.js", assets / "admin.js")
    # The favicon (design/tools/make_favicon.py draws it) lives at the site's root, where browsers look.
    for f in FAVICONS:
        shutil.copyfile(ASSETS / f, out / f)
    (assets / "review.js").unlink(missing_ok=True)
    vendor = assets / "vendor" / "leaflet"
    vendor.mkdir(parents=True, exist_ok=True)
    for f in (ASSETS / "vendor" / "leaflet").iterdir():
        shutil.copyfile(f, vendor / f.name)
    used["icons"] = DESIGN / "reference" / "icons" if (DESIGN / "reference" / "icons").is_dir() else ASSETS / "icons"
    art_out = assets / "art"
    if art_out.is_dir():
        shutil.rmtree(art_out)
    scenes = art_scenes()
    if scenes:
        art_out.mkdir()
        for files in scenes.values():
            for f in files:
                shutil.copyfile(ART / f, art_out / f)
    used["art"] = sum(len(v) for v in scenes.values())
    return used

def build(data_dir: Path, out: Path, now: datetime | None = None) -> dict:
    now = now or datetime.now(ZoneInfo(config.TZ))
    events = load_events(data_dir / "events.json")
    tide = tide_mod.load(data_dir / "tide.json", now=now.astimezone(timezone.utc))
    out.mkdir(parents=True, exist_ok=True)
    used = write_assets(out)
    _HEADER.update(tide=tide, now=now)   # every page's header draws the logo at this moment's tide
    sources = source_index()
    (out / "index.html").write_text(events_page(events, tide, now), encoding="utf-8")
    groups = load_groups()
    (out / "groups").mkdir(parents=True, exist_ok=True)
    (out / "groups" / "index.html").write_text(groups_page(groups, events, now), encoding="utf-8")
    for key in RETIRED:
        if (out / key).is_dir():
            shutil.rmtree(out / key)
    (out / "map").mkdir(parents=True, exist_ok=True)
    (out / "map" / "index.html").write_text(map_page(events, config.load_venues(), now), encoding="utf-8")
    (out / "add").mkdir(parents=True, exist_ok=True)
    (out / "add" / "index.html").write_text(add_page(now, sources), encoding="utf-8")
    (out / "about").mkdir(parents=True, exist_ok=True)
    (out / "about" / "index.html").write_text(about_page(now), encoding="utf-8")
    # The calendar: this month at calendar/, each further month the window touches at calendar/YYYY-MM/.
    cal_dir = out / "calendar"
    if cal_dir.is_dir():
        shutil.rmtree(cal_dir)
    for year, month in month_span(now):
        if (year, month) == (now.year, now.month):
            d, rel = cal_dir, "../"
        else:
            d, rel = cal_dir / f"{year:04d}-{month:02d}", "../../"
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(calendar_page(events, now, year, month, rel), encoding="utf-8")
    pending_path = data_dir / "pending.json"
    if pending_path.exists():
        pending = json.loads(pending_path.read_text(encoding="utf-8"))
    else:
        from .approval import pending_payload
        pending = pending_payload(events["series"], now)
    report_path = data_dir / "run-report.json"
    report = json.loads(report_path.read_text(encoding="utf-8")) if report_path.exists() else {}
    (out / "admin").mkdir(parents=True, exist_ok=True)
    # The library rides along under admin/, so the Access gate on /admin/* covers it too.
    lib_dir = out / "admin" / "library"
    has_library = LIBRARY.is_file()
    if has_library:
        lib_dir.mkdir(exist_ok=True)
        shutil.copyfile(LIBRARY, lib_dir / "index.html")
    elif lib_dir.is_dir():
        shutil.rmtree(lib_dir)
    (out / "admin" / "index.html").write_text(
        admin_page(now, pending, report, sources, load_tracker(), load_approvers(), published(events["series"]),
                   library=has_library), encoding="utf-8")
    (out / "review").mkdir(parents=True, exist_ok=True)
    (out / "review" / "index.html").write_text(review_redirect(now), encoding="utf-8")
    live = published(events["series"])
    tonight, upcoming = select(live, now)
    return {"out": out, "tonight": len(tonight), "upcoming": len(upcoming),
            "published": len(live), "pending": pending.get("pending_count", 0),
            "tide": "ok" if tide else "unavailable", "tokens": used["tokens"], "icons": used["icons"],
            "art": used["art"]}
