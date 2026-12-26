"""South Coast library (26 December 2026): icons, symbols and artwork to choose from.

Writes library/index.html (one self-contained page), library/catalog.json and a standalone
SVG for every piece under library/icons, library/symbols and library/art. Nothing here is
read by the site build. Run: python design/explorations/icons/make_library.py

The page loads nothing but its fonts: every drawing is in it, the card scenes of design/art
included, so the one file can be opened, sent, or published as it is. The editors' copy is
a private Claude artifact published from that file; the README says what that asks of it.

The drawings live in three files beside this one: lib_marks.py (the icons, which start
from the 24 in make_icons.py), lib_symbols.py and lib_art.py. The page's styles and
script are library.css and library.js, inlined here so the page is a single file.
"""
import base64
import html
import json
from pathlib import Path

import lib_art as art
import lib_marks as marks
import lib_symbols as symbols
from make_icons import CATS, TOWNS

HERE = Path(__file__).parent
OUT = HERE / "library"
CARDS = HERE.parent.parent / "art"
FONTS = ("https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,700;"
         "12..96,800&family=IBM+Plex+Mono:wght@400;500&display=swap")
SWATCHES = [("Yellow", marks.YELLOW), ("Green", marks.GREEN), ("Blue", marks.BLUE),
            ("Coral", marks.CORAL), ("Lavender", marks.LAV), ("Orange", marks.ORANGE),
            ("Grey", marks.GREY), ("Paper", marks.PAPER)]
FIRST_SHEET_ART = {"roundel-coast", "frieze-coast"}
esc = html.escape


def icon_items():
    for group, names in marks.GROUPS:
        for name in names:
            label, colour, parts, tags = marks.MARKS[name]
            yield dict(id=f"icon-{name}", kind="icon", group=group, label=label, tags=tags,
                       colour=colour, file=f"icons/{name}.svg", new=marks.is_new(name),
                       pic=marks.svg(name, 40, classes=True),
                       source=marks.svg(name, standalone=True))


def symbol_items():
    for group, names in symbols.GROUPS:
        for name in names:
            label, d, tags = symbols.SYMBOLS[name]
            yield dict(id=f"symbol-{name}", kind="symbol", group=group, label=label, tags=tags,
                       file=f"symbols/{name}.svg", new=True, pic=symbols.svg(name, 28),
                       source=symbols.svg(name, standalone=True))


def art_items():
    for it in art.ITEMS:
        yield dict(id=f"art-{it['id']}", kind="art", group=it["group"], label=it["label"],
                   tags=it["tags"], file=f"art/{it['id']}.svg",
                   new=it["id"] not in FIRST_SHEET_ART, pic=art.svg(it),
                   source=art.svg(it, standalone=True, width=it["w"]))
    for path in sorted(CARDS.glob("*.svg")):
        family, number = path.stem.rsplit("-", 1)
        yield dict(id=f"art-card-{path.stem}", kind="art", group="Card scenes",
                   label=f"{family.capitalize()} {number}",
                   tags=f"card scene illustration image site {family}",
                   file=f"../../../art/{path.name}", new=False, source=None,
                   pic=f'<img src="{data_uri(path)}" width="225" height="160" alt="">')


def data_uri(path):
    """A card scene carried in the page. An image, not inline markup: all 24 scenes name
    their grain filter the same, and an image keeps each one's ids to itself."""
    return "data:image/svg+xml;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def cell(it):
    search = " ".join([it["label"], it["id"].split("-", 1)[1], it["group"], it["tags"],
                       it["kind"], "artwork" if it["kind"] == "art" else ""]).lower()
    new = " data-new" if it["new"] else ""
    # no id attribute: the page keeps the chosen piece in the address as #<data-id>, and an
    # element of that name would make the browser jump to it on every choice
    return (f'<button type="button" class="cell" data-id="{it["id"]}" '
            f'data-kind="{it["kind"]}" data-group="{esc(it["group"])}" '
            f'data-label="{esc(it["label"])}" data-file="{it["file"]}" '
            f'data-search="{esc(search)}"{new}>'
            f'<span class="pic" aria-hidden="true">{it["pic"]}</span><span class="name">{esc(it["label"])}</span>'
            '</button>')


def section(kind, title, intro, items, groups):
    """groups: (title, grid class, note) in the order they are shown."""
    h = [f'<section class="kind" data-kind="{kind}"><h2>{title} <small>{len(items)}</small></h2>'
         f"<p>{intro}</p>"]
    for name, size, note in groups:
        of = [it for it in items if it["group"] == name]
        if not of:
            continue
        h.append(f'<div class="group"><h3>{esc(name)}<small>{len(of)}</small></h3>')
        if note:
            h.append(f"<p>{note}</p>")
        h.append(f'<div class="grid {size}">' + "".join(cell(it) for it in of) + "</div></div>")
    h.append("</section>")
    return "".join(h)


def use_options():
    h = ['<option value="">No particular place</option><optgroup label="Category tile">']
    for slug, label, colour, opts in CATS:
        h.append(f'<option value="tile-{slug}">{label} tile</option>')
    h.append('</optgroup><optgroup label="Town mark">')
    for town, mark, why in TOWNS:
        h.append(f'<option value="town-{town.lower().replace(" ", "-")}">{town}</option>')
    h.append('</optgroup><optgroup label="Elsewhere">')
    for value, label in (("hero", "Hero sticker"), ("empty", "Empty state"), ("footer", "Footer"),
                         ("pin", "Map pin"), ("provenance", "Provenance line"),
                         ("about", "About page"), ("social", "Social image"),
                         ("control", "Button or control")):
        h.append(f'<option value="{value}">{label}</option>')
    h.append("</optgroup>")
    return "".join(h)


def page(icons, syms, arts):
    total = len(icons) + len(syms) + len(arts)
    fresh = sum(1 for it in icons + syms + arts if it["new"])
    h = ['<h1>South Coast library</h1>',
         '<p class="intro">Icons, symbols and artwork to choose from, 26 December 2026. It starts '
         'from the 24 marks of the first contact sheet of 29 November and adds to them '
         'in the same hand. Choose a piece to see it large and in use, add it to the shortlist '
         'with the place you have in mind, then copy the list and send it back. Nothing here is '
         'on the site yet.</p>']

    h.append('<div class="bar">'
             '<label><span class="vh">Search the library</span><input id="q" type="search" '
             'placeholder="Search: whale, feast, nightlife" autocomplete="off"></label>'
             '<div class="seg" role="group" aria-label="Show">'
             f'<button type="button" data-show="all" aria-pressed="true">All<small>{total}</small></button>'
             f'<button type="button" data-show="icon" aria-pressed="false">Icons<small>{len(icons)}</small></button>'
             f'<button type="button" data-show="symbol" aria-pressed="false">Symbols<small>{len(syms)}</small></button>'
             f'<button type="button" data-show="art" aria-pressed="false">Artwork<small>{len(arts)}</small></button>'
             f'<button type="button" data-show="new" aria-pressed="false">New<small>{fresh}</small></button>'
             '<button type="button" data-show="short" aria-pressed="false">Shortlist'
             '<small data-short-n>0</small></button></div>'
             '<div class="swatches" role="group" aria-label="Icon colour">'
             '<span class="lbl">Icon colour</span>'
             '<button type="button" class="asdrawn" data-colour="" aria-pressed="true">As drawn</button>'
             + "".join(f'<button type="button" class="sw" data-colour="{c}" style="--sw:{c}" '
                       f'aria-label="{name}" title="{name}" aria-pressed="false"></button>'
                       for name, c in SWATCHES) +
             '</div><span class="count" id="count" aria-live="polite"></span></div>')

    h.append('<div class="cols"><main class="lib">')
    h.append(section(
        "icon", "Icons",
        "Marks on a 24 unit grid: flat fills from the palette, ink outlines at 1.4. Each is shown "
        "as drawn; the colour row above changes the main fill of every one, to try a mark in a "
        "category's colour.",
        icons, [(g, "", "") for g, names in marks.GROUPS]))
    h.append(section(
        "symbol", "Symbols",
        "Line glyphs for controls and listing details: one weight, no fill, the colour of the "
        "text beside them. They extend the three the site draws today (calendar, pin, list).",
        syms, [(g, "", "") for g, names in symbols.GROUPS]))
    h.append(section(
        "art", "Artwork",
        "Larger pieces composed from the icons, so a change to a mark carries into every piece "
        "that uses it.",
        arts, art.GROUPS + [("Card scenes", "l", "The 24 scenes already on the site as the card "
                             "image when a listing has no photo, from design/art. Here for "
                             "reference, to choose alongside the rest.")]))
    h.append('<div class="none" id="none" hidden><b>Nothing matches</b>Try a shorter word, or '
             'choose All.</div>')
    h.append('</main>')

    h.append('<aside class="side" id="side" aria-label="The chosen piece and the shortlist">'
             '<button type="button" class="btn side-close" id="side-close">Close</button>'
             '<div class="panel" id="insp" hidden>'
             '<div class="big" id="big"></div>'
             '<p class="i-title" id="i-title"></p><p class="meta" id="i-meta"></p>'
             '<div class="uses" id="i-uses"></div>'
             f'<label class="use">In mind for<select id="i-use">{use_options()}</select></label>'
             '<div class="row"><button type="button" class="btn" id="i-add">Add to shortlist</button>'
             '<button type="button" class="btn" id="i-copy">Copy SVG</button></div>'
             '<textarea id="i-source" readonly hidden aria-label="The drawing as SVG text">'
             '</textarea>'
             '<p class="file">File: <span id="i-file"></span></p></div>'
             '<div class="panel" id="insp-empty"><p class="hint">Choose any piece to see it large '
             'and in use, and to add it to the shortlist.</p></div>'
             '<div class="panel short"><h2>Shortlist <small data-short-n>0</small></h2>'
             '<p class="hint" id="short-empty">Nothing yet. Choose a piece, say where you have it '
             'in mind for, and add it.</p>'
             '<ul id="short-list"></ul>'
             '<div id="short-actions" hidden><div class="row">'
             '<button type="button" class="btn" id="short-copy">Copy the list</button>'
             '<button type="button" class="btn" id="short-clear">Clear</button></div>'
             '<textarea id="short-text" readonly hidden aria-label="The shortlist as text"></textarea>'
             '<p class="note">The shortlist is kept in this browser only. Copy it and paste it '
             'into an email or the issue.</p></div></div>'
             '</aside></div>')
    h.append('<button type="button" class="btn fab" id="fab">Shortlist <span data-short-n>0</span>'
             '</button>')

    css = (HERE / "library.css").read_text("utf-8")
    js = (HERE / "library.js").read_text("utf-8")
    # what the page is, for the search of the place it is published to; it names only what
    # the page itself shows
    about = (f"The South Coast library: a browsable set of {len(icons)} icons, {len(syms)} line "
             f"symbols and {len(arts)} pieces of artwork such as stickers, seals, town stamps, "
             "map pins, scenes and patterns. Search or filter the pieces, recolour the icons, "
             "open one to see it large and in use, and build a shortlist to copy as text. Flat "
             "palette colours with ink outlines on a paper grid. Also an icon set, a contact "
             "sheet or an asset picker.")
    return ("<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
            "<meta name='viewport' content='width=device-width,initial-scale=1'>"
            "<meta name='robots' content='noindex'><title>South Coast library</title>"
            f'<meta name="claude:search" content="{esc(about)}">'
            f"<link rel='stylesheet' href='{FONTS}'><style>{css}</style></head>"
            f"<body><div class='frame'>{''.join(h)}</div><script>{js}</script></body></html>")


def main():
    icons, syms, arts = list(icon_items()), list(symbol_items()), list(art_items())
    for folder in ("icons", "symbols", "art"):
        (OUT / folder).mkdir(parents=True, exist_ok=True)
    catalog = []
    for it in icons + syms + arts:
        if it["source"]:
            (OUT / it["file"]).write_text(it["source"] + "\n", "utf-8", newline="\n")
        entry = {k: it[k] for k in ("id", "kind", "group", "label", "tags", "file", "new")}
        if "colour" in it:
            entry["colour"] = it["colour"]
        catalog.append(entry)
    (OUT / "catalog.json").write_text(json.dumps(catalog, indent=1) + "\n", "utf-8", newline="\n")
    (OUT / "index.html").write_text(page(icons, syms, arts), "utf-8", newline="\n")
    print(f"{len(icons)} icons, {len(syms)} symbols, {len(arts)} artwork pieces: library/index.html")


if __name__ == "__main__":
    main()
