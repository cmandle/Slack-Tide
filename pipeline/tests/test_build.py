"""The site generator: selection rules, configuration-driven lists, the tide panel's three states
and the pages. Runs offline against a small events.json written by the test."""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
import pytest
from conftest import fixture_text
from slacktide import config, build, tide

TZ = ZoneInfo("America/New_York")
NOW = datetime(2098, 12, 31, 12, 0, tzinfo=TZ)   # a Wednesday

def series(title, starts, town="Fall River", category="Nightlife", cadence="once", source="viva-fall-river", all_day=False, sid=None,
           approval="approved", categories=None, **extra):
    occ = [{"start": s.isoformat(), "end": (s + timedelta(hours=2)).isoformat(), "all_day": all_day} for s in starts]
    row = {"id": sid or title.lower().replace(" ", "-"), "title": title, "venue": "Narrows Center for the Arts",
           "town": town, "category": category, "source_id": source, "url": "https://example.org/" + title,
           "cost": "", "first_start": occ[0]["start"], "last_start": occ[-1]["start"], "count": len(occ),
           "cadence": cadence, "weekday": None, "occurrences": occ, "summary": "", "approval": approval, "decided_by": ""}
    if categories is not None:   # otherwise the single-category shape of an older events.json, which must still build
        row["categories"] = categories
    row.update(extra)
    return row

@pytest.fixture
def data(tmp_path):
    today = NOW.replace(hour=0, minute=0)
    rows = [
        series("Tonight gig", [today.replace(hour=19, minute=30)]),
        series("Already over", [today.replace(hour=8)]),
        series("Weekly bingo", [today - timedelta(days=5), today + timedelta(days=2, hours=18), today + timedelta(days=9, hours=18)],
               town="Tiverton", category="Community", cadence="weekly", source="town-tiverton",
               summary="Weekly bingo: Cards and prizes at the senior center."),
        series("Next weekend fair", [today + timedelta(days=4)], town="Dartmouth", category="Seasonal", all_day=True, source="dnrt"),
        series("Too far out", [today + timedelta(days=8)]),
        series("Unclassified talk", [today + timedelta(days=1, hours=10)], category="", town="Little Compton", source="brownell-library"),
        series("Waiting for review", [today + timedelta(days=2, hours=20)], town="New Bedford", source="zeiterion", approval="pending",
               categories=["Nightlife"], summary="A late show."),
        series("Rejected gig", [today.replace(hour=21)], town="New Bedford", source="zeiterion", approval="rejected"),
        # An approver's edits in force: two categories (Arts primary), a retitled series with the pipeline's values in `original`.
        series("Gallery jazz", [today.replace(hour=20)], town="New Bedford", category="Arts", categories=["Arts", "Nightlife"], source="zeiterion",
               edits={"title": "Gallery jazz", "categories": ["Arts", "Nightlife"]}, original={"title": "Jazz @ Gallery X", "categories": ["Nightlife"]},
               edited_by="coco@example.org", edited_on="2026-11-22"),
    ]
    payload = {"generated_at": NOW.isoformat(), "series_count": len(rows), "occurrence_count": sum(r["count"] for r in rows), "series": rows}
    (tmp_path / "events.json").write_text(json.dumps(payload), encoding="utf-8")
    return tmp_path

def test_select_tonight_and_upcoming(data):
    events = build.load_events(data / "events.json")
    tonight, upcoming = build.select(build.published(events["series"]), NOW)
    assert [r["series"]["title"] for r in tonight] == ["Tonight gig", "Gallery jazz"]
    # Every later series, soonest first, with no horizon: the one eight days out is in the list.
    assert [r["series"]["title"] for r in upcoming] == ["Unclassified talk", "Weekly bingo", "Next weekend fair", "Too far out"]
    bingo = next(r for r in upcoming if r["series"]["title"] == "Weekly bingo")
    assert bingo["start"].date() == (NOW + timedelta(days=2)).date()   # the next occurrence, not the past one, and only once

def test_blurb_drops_the_repeated_title_and_ends_on_a_word():
    assert build.blurb({"title": "Open house", "summary": "Open house  -  Drop by the\nstudio."}) == "Drop by the studio."
    assert build.blurb({"title": "Open house", "summary": ""}) == "" and build.blurb({"title": "Open house"}) == ""
    cut = build.blurb({"title": "Talk", "summary": ("word " * 60)[:300]})   # series.py's 300-character cut
    assert cut.endswith("word…") and len(cut) < 300

def test_build_writes_pages_and_reads_config(data, tmp_path):
    out = tmp_path / "site"
    r = build.build(data, out, now=NOW)
    assert r["tonight"] == 2 and r["upcoming"] == 4 and r["tide"] == "unavailable"
    html = (out / "index.html").read_text(encoding="utf-8")
    for t in config.TOWNS:
        assert f'value="{t}"' in html
    for cat in config.CATEGORIES:                 # one tile per category, from configuration, in its order
        assert f'class="tile" type="button" data-cat="{cat.lower()}"' in html
    assert [t.split('"')[0] for t in html.split('class="tile" type="button" data-cat="')[2:]] == [c.lower() for c in config.CATEGORIES]
    assert set(config.CATEGORY_FAMILY_OF) == set(config.CATEGORIES)   # every taxonomy entry has a slug
    assert 'data-cat="community" data-category="Community" data-cats="community"' in html   # bingo is Community, and only that
    # Two categories: the primary gives the colour and data-cat, data-cats carries both for the tiles to match
    # on, and the strip names both. The tiles' own matching (site.js) reads data-cats.
    jazz = html.split('data-series="gallery-jazz"')[0].rsplit("<a ", 1)[1] + html.split('data-series="gallery-jazz"')[1].split("</a>")[0]
    assert 'data-cat="arts" data-category="Arts" data-cats="arts nightlife"' in jazz and 'style="--cat: var(--st-cat-arts)"' in jazz
    assert '<div class="card-strip" title="Arts, Nightlife">Arts · Nightlife</div>' in jazz and "Gallery jazz" in jazz and "Jazz @ Gallery X" not in html
    assert html.count('class="card"') == 2 and html.count('class="week-card"') == 4 and 'class="week-grid"' in html
    assert '<h2 id="week-h">Upcoming events</h2>' in html and "week ahead" not in html and 'class="range"' not in html
    assert '<span class="wk-desc">Cards and prizes at the senior center.</span>' in html and html.count('class="wk-desc"') == 1
    assert 'id="category"' not in html and 'id="section"' not in html   # removed 2026-11-08; tiles and tabs replace them
    assert '<a class="tab" href="groups/">' in html and "Volunteer opportunities" not in html
    assert 'data-source="viva-fall-river"' in html and 'class="card-prov" title="Viva Fall River">Read by a person' in html
    assert 'class="tide"' not in html and "Tide data unavailable" not in html and '<div class="hero">' in html   # the panel is parked (build.SHOW_TIDE)
    # The logo is the wordmark: drawn in the header of every page, at its resting level when there is no tide data.
    rest_bar, rest_water = build.logo_place(config.TIDE_LOGO_REST)
    assert '<a class="wordmark" href="" aria-label="Slack Tide, home"><svg class="logo"' in html and 'id="logo-tide"' not in html
    assert f'<rect class="logo-water" x="0" y="{rest_water:.2f}"' in html and f'y="{rest_bar:.2f}"' in html and "family=Inter" in html
    # tide dissolves into time on hover: the i is drawn once, and "de" and "me" start at the same place after it.
    assert f'<text x="{build.LOGO_X_REST:.2f}" y="{build.LOGO_BASE2}" class="logo-text logo-de"' in html and "text=sackidem" in html
    assert f'<text x="{build.LOGO_X_REST:.2f}" y="{build.LOGO_BASE2}" class="logo-text logo-me"' in html and ">me</text>" in html
    assert "Too far out" in html and "Already over" not in html   # no horizon on upcoming events
    assert "Waiting for review" not in html and "Rejected gig" not in html   # decision 11: only approved series publish
    assert r["published"] == 7 and r["pending"] == 1
    # The week card: date cell, time, place, town chip and the category band, in start order.
    assert '<span class="wk-day"><span>FRI</span> <span>JAN 2</span></span><span class="wk-time">6:00 PM</span>' in html   # the date cell always names the month
    assert '<span class="wk-chip">Tiverton</span>' in html and '<span class="wk-band" title="Community">Community</span>' in html
    assert '<span class="wk-time">All day</span>' in html
    assert '<span class="wk-day"><span>SUN</span> <span>JAN 4</span></span>' in html
    order = [m for m in ("Unclassified talk", "Weekly bingo", "Next weekend fair", "Too far out") if m in html]
    assert [html.index(t) for t in order] == sorted(html.index(t) for t in order)
    assert "Bricolage+Grotesque" in html and 'href="calendar/"' in html and 'href="map/"' in html
    assert 'id="week-empty" hidden' in html and 'id="tonight-empty" hidden' in html   # both lists have rows
    assert "<h1>Today</h1>" in html and '<span class="card-badge">Today</span>' in html   # same-day at any hour, relabelled 2026-11-22
    assert 'aria-label="Today"' in html and "Nothing listed for today" in html and 'aria-label="Tonight"' not in html
    p = out / "map" / "index.html"
    assert p.exists() and "is coming" not in p.read_text(encoding="utf-8")   # the Map view; test_map.py covers it
    assert not (out / "volunteer").exists() and "volunteer/" not in html   # section retired 2026-11-08
    assert 'id="category"' not in html and 'id="section"' not in html     # the tiles and tabs replace both selects
    assert (out / "groups" / "index.html").exists()   # the directory; test_groups.py covers it
    # The calendar: this month at calendar/, the next two months the window touches at calendar/YYYY-MM/.
    cal = (out / "calendar" / "index.html").read_text(encoding="utf-8")
    assert "<h1>December 2098</h1>" in cal and 'data-date="2098-12-31" data-today' in cal
    assert cal.count('class="cal-day"') == 35 and 'data-date="2098-11-30" data-outside' in cal   # Dec 1 2098 is a Monday; Sunday-first, padded to whole weeks
    # The month stepper sits in the heading row: a greyed arrow at the start of the window, the next month by name on the other.
    assert '<a class="cal-step" href="../calendar/2099-01/" rel="next" aria-label="January 2099"' in cal and '<span class="cal-step is-off" aria-hidden="true">←</span>' in cal
    assert cal.index('class="filters"') < cal.index("<h1>") < cal.index('class="cal-nav"') < cal.index('class="cal-head"')   # controls first, then the heading
    assert html.index('class="filters"') < html.index("<h1>Today</h1>")
    assert (out / "calendar" / "2099-01" / "index.html").exists() and (out / "calendar" / "2099-02" / "index.html").exists()
    jan = (out / "calendar" / "2099-01" / "index.html").read_text(encoding="utf-8")
    assert '<a class="cal-step" href="../../calendar/" rel="prev" aria-label="December 2098"' in jan
    today_cell = cal.split('data-date="2098-12-31"')[1].split('class="cal-day"')[0]
    assert "Tonight gig" in today_cell and "Already over" in today_cell and "Rejected gig" not in today_cell   # the day shows its whole day; rejected never
    assert 'data-cat="arts" data-category="Arts" data-cats="arts nightlife"' in today_cell   # the calendar entry matches on either category too
    assert 'data-date="2099-01-02"' in jan and "Weekly bingo" in jan and "Too far out" in jan   # every date of a series, 8 days out included
    assert "Waiting for review" not in jan and 'class="tile"' in cal and 'href="../calendar/" aria-current="page"' in cal and 'id="category"' not in cal
    # The view switch: List, Calendar, Map, after the tiles, the view you are on pressed in.
    views = html.split('class="links"')[1].split('</nav>')[0]
    assert html.index('class="tiles"') < html.index('class="links"')
    assert [views.index(v) for v in ("List</a>", "Calendar</a>", "Map</a>")] == sorted(views.index(v) for v in ("List</a>", "Calendar</a>", "Map</a>"))
    assert 'href="./" aria-current="page"' in views and views.count("aria-current") == 1
    cal_views = cal.split('class="links"')[1].split('</nav>')[0]
    assert '<a class="btn" href="../">' in cal_views and cal_views.count("aria-current") == 1
    for a in ("tokens.css", "site.css", "site.js", "admin.js"):
        assert (out / "assets" / a).exists()
    # The navigation's brackets (2026-12-12): the stylesheet reads what the script sets, and the
    # folder tabs' tokens went with the tabs.
    nav_css, nav_js = ((out / "assets" / a).read_text(encoding="utf-8") for a in ("site.css", "site.js"))
    for name in ("--nav-x", "--nav-w", "is-away", "is-set", "is-live"):
        assert name in nav_css and name in nav_js
    nav_tokens = (out / "assets" / "tokens.css").read_text(encoding="utf-8")
    assert "--st-border-tab: 1.5px" in nav_tokens and "--st-radius-tab" not in nav_tokens and "--st-tab-idle" not in nav_tokens
    # The favicon sits at the site's root and every page points at it with its own relative path.
    assert (out / "favicon.ico").read_bytes()[:4] == b"\x00\x00\x01\x00" and (out / "apple-touch-icon.png").read_bytes()[:4] == b"\x89PNG"
    assert "<svg" in (out / "favicon.svg").read_text(encoding="utf-8")
    assert '<link rel="icon" href="favicon.svg" type="image/svg+xml">' in html and '<link rel="icon" href="../favicon.svg"' in cal
    assert '<link rel="icon" href="../../favicon.ico" sizes="48x48">' in jan and '<link rel="apple-touch-icon" href="apple-touch-icon.png">' in html
    assert not (out / "assets" / "review.js").exists()
    assert "—" not in html   # no em dashes in public copy
    # Add an event is a tab (2026-11-29), not a button under the lists; the pop-up went with the button.
    tabs = html.split('class="tabs"')[1].split("</nav>")[0]
    assert tabs.count('class="tab"') == 4 and '<a class="tab" href="about/">' in tabs and '<a class="tab" href="add/">' in tabs
    assert "Add an event" in tabs and "Add your event" not in html and "<dialog" not in html and 'class="cta"' not in html
    add = (out / "add" / "index.html").read_text(encoding="utf-8")
    assert 'class="add-form"' in add and 'name="website"' in add and "robots" not in add
    assert '<a class="tab" href="../add/" aria-current="page">' in add and "<h1>Add an event</h1>" in add
    assert '<option value="Groups">' in add and '<option value="About">' not in add   # listing types are the two sections with listings
    about = (out / "about" / "index.html").read_text(encoding="utf-8")
    assert '<a class="tab" href="../about/" aria-current="page">' in about and "<h1>About</h1>" in about
    assert 'our logo reports the live tide at New Bedford Harbor. <span class="tide-reading"></span>' in about   # no tide data here: the note stands, the reading is empty
    assert "read by a person" in about.lower() and "—" not in about and "robots" not in about
    for t in config.TOWNS:
        assert f'<option value="{t}">{t}</option>' in add
    assert 'data-action=""' in add and 'action="mailto:hello@slack-tide.org"' in add   # no Google Form configured yet
    # The admin page: noindex, four tabs, one queue card per pending series with the decision
    # metadata on it, the registry table, the tracker rows, the approvers; /review/ redirects there.
    admin = (out / "admin" / "index.html").read_text(encoding="utf-8")
    assert 'name="robots" content="noindex' in admin and 'data-repo="cmandle/Slack-Tide"' in admin
    for tab in ("#queue", "#sources", "#runs", "#people"):
        assert f'href="{tab}"' in admin
    assert admin.count('class="rev"') == 1 and 'data-id="waiting-for-review"' in admin and 'data-decide="approved"' in admin
    assert 'data-source="zeiterion"' in admin and "Rejected gig" not in admin
    # The category select on the queue item carries the classifier's call and the seven to pick from;
    # the Edit form under it the editable fields, each prefilled and carrying the pipeline's value;
    # the Published list under the queue is where a live series is edited.
    rev = admin.split('class="rev"')[1].split("</article>")[0]
    assert 'data-category-select data-original="Nightlife"' in rev and '<option value="Nightlife" selected>Nightlife</option>' in rev
    cat_select = rev.split("data-category-select")[1].split("</select>")[0]
    assert cat_select.count("<option") == 1 + len(config.CATEGORIES) and "Arts &amp; Theatre" not in admin
    assert 'data-categories="Nightlife"' in rev and '<button type="button" class="rev-btn" data-edit aria-expanded="false">Edit</button>' in rev
    form = rev.split('<form class="rev-edit"')[1].split("</form>")[0]
    assert 'id="edit-waiting-for-review" data-edit-form hidden' in form
    assert 'data-field="title" data-original="Waiting for review" value="Waiting for review" maxlength="300"' in form
    assert 'data-field="venue" data-original="Narrows Center for the Arts" value="Narrows Center for the Arts"' in form
    assert 'data-field="town" data-original="New Bedford"' in form and '<option value="New Bedford" selected>New Bedford</option>' in form
    assert form.count("<option") == 1 + len(config.TOWNS) and 'data-field="cost"' in form and 'type="url" data-field="url"' in form
    assert 'data-field="description" data-original="A late show."' in form and ">A late show.</textarea>" in form
    assert form.count('type="checkbox" data-also') == len(config.CATEGORIES) and 'data-also value="Arts"' in form and "checked" not in form
    assert '<button type="reset" class="rev-btn">Undo edits</button>' in form
    assert 'id="pub-list"' in admin and admin.count('class="pub"') == 7 and "Published series · 7 live" in admin
    pub = admin.split('data-id="tonight-gig"')[1].split("</div></div>")[0]
    assert 'data-original="Nightlife"' in pub and "Viva Fall River" in pub
    # The edited live series: the form shows what the site shows, the pipeline's values as data-original, who edited it,
    # the classifier's list on the row, the second category ticked under "Also in".
    jazz = admin.split('<div class="pub" data-id="gallery-jazz"')[1].split("</form>")[0]
    assert 'data-title="Jazz @ Gallery X"' in jazz and 'data-categories="Nightlife"' in jazz   # the entry's reader fields are the pipeline's
    assert 'Edited by coco@example.org on 2026-11-22' in jazz and '<span class="pub-title">Gallery jazz</span>' in jazz
    assert 'data-category-select data-original="Nightlife"' in jazz and '<option value="Arts" selected>Arts</option>' in jazz
    assert 'data-field="title" data-original="Jazz @ Gallery X" value="Gallery jazz"' in jazz
    assert 'data-also value="Nightlife" checked' in jazz and 'data-also value="Arts" checked' not in jazz
    assert "Waiting for review" not in admin.split('id="pub-list"')[1] and "Rejected gig" not in admin
    assert 'id="trk"' in admin and 'id="ppl"' in admin and "admin.js" in admin and "—" not in admin
    assert 'data-approvals="approvals.yaml"' in admin and 'data-tracker="docs/sources-tracker.csv"' in admin
    review = (out / "review" / "index.html").read_text(encoding="utf-8")
    assert 'url=../admin/#queue' in review and "noindex" in review

def test_card_art_by_family_and_stable_hash(data, tmp_path, monkeypatch):
    art = tmp_path / "design" / "art"
    art.mkdir(parents=True)
    for name in ("nightlife-1", "nightlife-2", "nightlife-3", "active-1", "general-1", "general-2"):
        (art / f"{name}.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 9 6"/>', encoding="utf-8")
    monkeypatch.setattr(build, "DESIGN", tmp_path / "design")
    monkeypatch.setattr(build, "ART", art)
    scenes = build.art_scenes()
    assert set(scenes) == {"nightlife", "active", "general"} and len(scenes["nightlife"]) == 3
    gig = {"id": "tonight-gig", "category": "Nightlife"}
    assert build.art_for(gig, scenes).startswith("nightlife-")
    assert build.art_for(gig, scenes) == build.art_for(dict(gig), scenes)          # stable across builds
    assert build.art_for({"id": "x", "category": "Active"}, scenes) == "active-1.svg"       # by category slug
    assert build.art_for({"id": "x", "category": ""}, scenes).startswith("general-")        # unclassified
    assert build.art_for({"id": "x", "category": "Learn"}, scenes).startswith("general-")   # a category with no scenes in this set
    picks = {build.art_for({"id": f"series-{i}", "category": "Nightlife"}, scenes) for i in range(40)}
    assert picks == {"nightlife-1.svg", "nightlife-2.svg", "nightlife-3.svg"}     # the hash spreads neighbours
    out = tmp_path / "site"
    r = build.build(data, out, now=NOW)
    assert r["art"] == 6 and (out / "assets" / "art" / "nightlife-2.svg").exists()
    html = (out / "index.html").read_text(encoding="utf-8")
    assert 'class="card-art ill"' in html and 'src="assets/art/nightlife-' in html and 'class="card-art ht"' not in html

def test_repository_art_and_icons_cover_every_category():
    """design/art has three scenes per category plus three general; design/reference/icons and the
    bundled copies have an icon per category plus All."""
    scenes = build.art_scenes()
    assert set(scenes) == {c.lower() for c in config.CATEGORIES} | {"general"}
    assert all(len(v) == 3 for v in scenes.values())
    for base in (build.DESIGN / "reference" / "icons", build.ASSETS / "icons"):
        assert {p.stem for p in base.glob("*.svg")} == {c.lower() for c in config.CATEGORIES} | {"all"}

def test_admin_carries_the_library_when_the_design_folder_has_it(data, tmp_path, monkeypatch):
    """The Slack Tide library is copied to admin/library/ as it is, behind the admin page's gate,
    and linked from the sign-in strip. Without the file there is no link and no folder, and a copy
    an earlier build left is removed."""
    page = tmp_path / "library.html"
    page.write_text("<!DOCTYPE html><title>Slack Tide library</title>", encoding="utf-8")
    monkeypatch.setattr(build, "LIBRARY", page)
    out = tmp_path / "site"
    build.build(data, out, now=NOW)
    admin = (out / "admin" / "index.html").read_text(encoding="utf-8")
    gate = admin.split('id="gate"')[1].split("</div>")[0]
    assert 'id="who"' in gate and '<a class="gate-link" href="library/">Icon and artwork library →</a>' in gate
    assert (out / "admin" / "library" / "index.html").read_bytes() == page.read_bytes()
    assert ".gate-link" in (out / "assets" / "site.css").read_text(encoding="utf-8")
    monkeypatch.setattr(build, "LIBRARY", tmp_path / "missing.html")
    build.build(data, out, now=NOW)
    admin = (out / "admin" / "index.html").read_text(encoding="utf-8")
    assert "gate-link" not in admin and 'href="library/"' not in admin and 'id="who"' in admin
    assert not (out / "admin" / "library").exists()

def test_repository_library_is_one_page_that_carries_what_it_shows():
    """The build copies the one file, so the page must not reach for anything beside it: its
    fonts apart, every address in it is a data: URI or a #name inside the page."""
    import re
    html = build.LIBRARY.read_text(encoding="utf-8")
    assert "<title>Slack Tide library</title>" in html and "name='robots' content='noindex'" in html
    outside = [r for r in re.findall(r"""(?:src|href)=["']([^"'#][^"']*)""", html)
               if not r.startswith(("https://fonts.googleapis.com/", "data:"))]
    assert outside == []

def test_logo_crossbar_rides_low_water_then_rests():
    lo, hi = config.TIDE_LOGO_RANGE
    rest = build.LOGO_BAR_REST
    low_bar, low_water = build.logo_place(lo)
    assert low_bar == build.LOGO_BASE2 - build.LOGO_BAR and low_bar > rest       # at the foot of the staff, on tide's baseline
    a_bar, a_water = build.logo_place(0.3)
    b_bar, b_water = build.logo_place(0.8)
    assert rest < b_bar < a_bar and abs((a_water - a_bar) - build.LOGO_BAR / 2) < 1e-9   # rising with the water, centred on it
    for ft in (1.5, 3.0, hi, hi + 2):
        bar, water = build.logo_place(ft)
        assert bar == rest and water < rest                                       # the bar stays where a t wears it; the water goes on
    assert build.logo_place(hi)[1] == build.logo_place(hi + 2)[1] > build.LOGO_TOP   # and stops short of the staff's top
    assert "h" in build.logo_marks(*build.logo_place(lo)) and build.logo_marks(build.LOGO_TOP, build.LOGO_TOP) == ""
    levels = {"levels": [{"t": "2098-12-31 11:30", "v": 2.0}, {"t": "2098-12-31 12:30", "v": 3.0}]}
    assert build.tide_level_at(levels, NOW) == 2.5 and build.tide_level_at(levels, NOW + timedelta(hours=2)) is None

def test_tide_parse_and_freshness(tmp_path):
    hilo = tide.parse_predictions(fixture_text("coops_hilo.json"))
    assert hilo[0] == {"t": "2098-12-31 01:57", "v": 3.37, "type": "H"} and len(hilo) == 8
    with pytest.raises(RuntimeError):
        tide.parse_predictions('{"error": {"message": "No Predictions data was found."}}')
    fresh = datetime(2098, 12, 31, 16, 0, tzinfo=timezone.utc)
    payload = {"station": "8447386", "station_name": "Fall River", "datum": "MLLW", "units": "ft",
               "fetched_at": fresh.isoformat(), "hilo": hilo,
               "levels": [{"t": "2098-12-31 11:30", "v": 2.1}, {"t": "2098-12-31 12:00", "v": 2.6}, {"t": "2098-12-31 12:30", "v": 3.0}]}
    p = tide.write(payload, tmp_path)
    assert tide.load(p, now=fresh + timedelta(hours=23)) is not None
    assert tide.load(p, now=fresh + timedelta(hours=25)) is None
    assert tide.load(tmp_path / "missing.json") is None

def test_tide_panel_renders_staff_and_readings(data, tmp_path, monkeypatch):
    monkeypatch.setattr(build, "SHOW_TIDE", True)   # parked on the live site; the panel must still work when switched back on
    hilo = tide.parse_predictions(fixture_text("coops_hilo.json"))
    payload = {"station": "8447386", "station_name": "Fall River", "datum": "MLLW", "units": "ft",
               "fetched_at": NOW.astimezone(timezone.utc).isoformat(), "hilo": hilo,
               "levels": [{"t": "2098-12-31 11:30", "v": 2.1}, {"t": "2098-12-31 12:00", "v": 2.6}, {"t": "2098-12-31 12:30", "v": 3.0}]}
    tide.write(payload, data)
    r = build.build(data, tmp_path / "site", now=NOW)
    assert r["tide"] == "ok"
    html = (tmp_path / "site" / "index.html").read_text(encoding="utf-8")
    assert 'class="tide-staff"' in html and "2.6 ft ↑<span class=long> rising</span>" in html
    assert "High 2:21 PM" in html and "Low 8:01 PM" in html      # the next high and low after noon
    assert 'id="tide-data"' in html and '<div class="hero has-tide">' in html
    # The logo's staff stands at the same reading (2.6 ft at noon), and every page carries the predictions for site.js.
    bar, water = build.logo_place(2.6)
    assert f'<rect class="logo-water" x="0" y="{water:.2f}"' in html and '"levels":[[0,2.1],[30,2.6],[60,3.0]]' in html
    about = (tmp_path / "site" / "about" / "index.html").read_text(encoding="utf-8")
    assert 'id="logo-tide"' in about and '"utc_offset_minutes":-300' in about and '"station":"Fall River"' in about
    # The About page says what the logo is doing, beside the logo and again in its text; other pages do not.
    said = "By the way, our logo reports the live tide at Fall River. <span class=\"tide-reading\">Right now it is 2.6 ft and rising; high water is at 2:21 PM.</span>"
    assert f'<p class="head-note">{said}</p><nav class="tabs"' in about and f'<main class="content about" id="main"><p class="about-tide-note">{said}</p>' in about   # the page's first line on small screens
    assert "head-note" not in html and "By the way" not in html and '"hilo":[[' in about
    monkeypatch.setattr(build, "SHOW_TIDE", False)
    build.build(data, tmp_path / "site", now=NOW)
    assert 'class="tide' not in (tmp_path / "site" / "index.html").read_text(encoding="utf-8")
