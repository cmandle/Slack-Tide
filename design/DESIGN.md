# Slack Tide: design brief for the site

Revision B, 18 October 2026. This supersedes the look of `preview/` (cream, sage, Plus Jakarta Sans); keep `preview/` online until `site/` replaces it, then delete it.

The design is developed on the canvas "Slack Tide design proposals" in the Claude Project "Coco's Project", row 4. Two artboards, a 390 px phone screen and a 1280 px desktop page, both showing the Events section. Their sources are committed under `design/canvas/`, flattened reference pages under `design/reference/`, tokens in `design/tokens.css`, the card illustration set under `design/art/`. When the canvas changes, the package is reissued on a `design/*` branch; the branch is the handoff, the canvas is the source.

Mood boards: analog and retro details with flat primary colours. The direct reference is a children's bookshop site (Fumayo): cream paper with a light blue square grid, thin red margin lines down both sides, a yellow wordmark block, monospace metadata, flat two-colour stickers, thick black device frame with rounded corners.

## Structure

Two sections, equal in the navigation: **Events** and **Groups & meetups** (named "Community groups & meetups" until 22 November 2026; the canvas artboards still carry the long name). They are tabs (drawn as folder tabs until 12 December 2026, as bracketed words since; see Section navigation). (Volunteer opportunities was a third tab until 8 November 2026, when it was removed; volunteer events list under Community.) Events is the landing section. Calendar and Map are views of Events, reached from controls inside the section, not top-level navigation. Groups is a directory. Only the Events section is designed so far.

Phase 1 scope on every page: listings, filters, the provenance line, the report link, the organiser call to action. No accounts, no going or saved markers, no calendar subscription, no ratings, no comments.

## Page frame

- Canvas behind the frame: `--st-canvas`. The frame is `--st-paper` with a 2 px ink border, rounded 20 px (phone) or 24 px (desktop), max width 1200 px on desktop, 8 px in from the viewport on the phone. The frame holds everything including the footer.
- A 1 px light blue square grid (`--st-grid`) at 28 px covers the whole inside of the frame. 28 px is also the vertical leading for lists.
- Two vertical margin lines (`--st-margin`) run the full height of the frame, 20 px in from each edge on the phone and 48 px on desktop. They are drawn in front of everything: they cross the wordmark block and the search button. Implementation: a background gradient for the lines plus a positioned overlay with `pointer-events: none` so the lines paint above content.
- The design preview strip above the frame is for mockups only; the production site has no banner.

## Header

- The wordmark is the words "Slack Tide" alone, Bricolage Grotesque 800, on a yellow block with no outline. The block's left edge registers on the left margin line; its top edge sits against the frame border, below the rounded corner. No mark or icon beside the words.
- The header's bottom edge is a 2 px rule in `--st-rule`, drawn in front of the header content, full frame width.
- Phone header: wordmark block left, a 44 px square search button (1 px ink outline) at right, set 12 px inboard of the right margin line.
- Desktop header is 81 px tall and holds the wordmark block and the section navigation. Search and the organiser call to action are not in the desktop header (removed in review); see Open items.

## Section navigation

Since 12 December 2026. Until then these were folder tabs (rounded tops, a 1.5 px blue outline, a green fill on the active one, Bricolage Grotesque 700), which the editors found out of keeping with a page of square ink outlines and yellow blocks. The markup and the class names (`.tabs`, `.tab`) still say tabs.

- Four words: Events, Groups, About, Add an event ("Add" on the phone). Set lower case in IBM Plex Mono 400 with CSS `text-transform` (`--st-tab-phone` 11 px, `--st-tab-desktop` 13 px), right justified in the header and centred on its height. The current page's word is 500.
- The current page stands between a pair of square brackets in ink: 1.5 px lines (`--st-border-tab`), 32 px tall, 8 px arms.
- A second pair in `--st-coral` rests unseen on the current page. It leaves from under the ink pair to follow the pointer or the keyboard focus, widening or narrowing to fit the word (0.38 s, a slight overshoot), and travels back and fades when they go. Ink is where you are, coral is where you are pointing. Keyboard focus also underlines the word in ink, because coral on paper is too faint to be the only sign.
- With reduced motion the coral pair appears on the word without travelling. Without JavaScript the ink pair is still there (it is CSS on the current link) and a coral pair stands on the hovered word.
- No fill, no box and no rounded corner: the frame is the only rounded thing left on the page.
- Chosen from thirteen options, then five versions of the brackets, then three line weights, all in `design/explorations/nav/` (this is 11a at 1.5 px).

## Controls (Events section)

Seven tappable elements above the first listing on the phone; nothing else.

- **Town**: a native `<select>` styled as a 44 px (phone) or 40 px (desktop) square field, 1 px ink outline, mono 12 px, custom chevron. Options: All towns, then the fourteen towns from the pipeline configuration (New Bedford, Fall River, Dartmouth, Westport, Fairhaven, Acushnet, Mattapoisett, Marion, Rochester, Wareham, Somerset, Swansea, Tiverton, Little Compton). Read the list from configuration, never hardcode it in templates.
- **Map**: 1 px outlined button with a pin icon and the word, paper fill. On the phone it sits beside the town select. On desktop, **Calendar** and **Map** are two identical outlined buttons at the right of the control row. Neither carries colour: fill denotes selection, and these are links to views.
- **Category tiles**: All plus the seven categories, each a 66 px square tile with a 1 px ink outline, a 28 px two-colour icon and a mono 9 px uppercase label. Four columns on the phone (two rows), one row on desktop. The selected tile (All by default) has a yellow fill. The seven are the pipeline's taxonomy (`config.CATEGORIES`, settled 22 November 2026): Nightlife, Active, Arts, Learn, Seasonal, Fundraisers, Community, in that order, each with a colour token `--st-cat-<slug>` and an icon `design/reference/icons/<slug>.svg`: splat (All), note (Nightlife), tree (Active), palette (Arts), open book (Learn), tomato (Seasonal), heart (Fundraisers), town hall (Community). They are original drawings; fill is the category colour, outlines are ink at 1.4 px. The heart is a placeholder drawn with the rename; the tomato and the note were drawn for Markets and Music, and a redraw for Seasonal and Nightlife is open with the canvas.
- Calendar on the phone is reached through the "See the whole month" link under the week-ahead list.

## Listings

**Today cards** (the canvas calls them Tonight; relabelled 2026-11-22 because the section holds every same-day event, a 10 AM brunch included). Two across on the phone, four across on desktop, 1 px ink outline, square. Cells top to bottom, divided by 1 px ink rules:

1. Title cell, Bricolage Grotesque 700, minimum height 34 px (40 desktop).
2. Image cell with a vertical category label block at its right, 26 px wide (34 desktop), filled in the category colour, mono uppercase, `writing-mode: vertical-rl`. The image is 76 px tall (120 desktop).
3. Date and price strip, yellow fill, mono: "SAT 7:00 PM" left, price or "Free" right.
4. Place line, mono.
5. Provenance line, mono 8 px (9 desktop) uppercase at 75% opacity: "Posted by the venue", "Read by a person", "Verified organizer". Cancelled and rescheduled states use the same slot.

On desktop a "Today" badge sits top-left on the image for same-day events: paper fill, 1.5 px ink outline, mono uppercase.

**The week ahead.** A grid of cards, two across on desktop (`minmax(420px, 1fr)`) and one across on the phone, 16 px column gap and 14 px row gap on desktop, 10 px on the phone. The canvas sources are `design/canvas/Week-A-*.dc.html`; the flattened pages are `design/reference/week-desktop.html` and `week-phone.html`, with screenshots. Each card is a 1 px ink outline, square, minimum height 96 px (84 on the phone), three parts left to right:

1. Date cell, 104 px wide (76 on the phone), yellow fill, no border on its right edge: day in Bricolage Grotesque 700 15 px (13) as "MON 26", time in mono 11 px (10) beneath, both centred.
2. Body, 12 px by 14 px padding (9 by 10): title in Bricolage Grotesque 700 15 px (14) on one line with ellipsis, place in mono 11 px (10), then a single outlined town chip in mono 10 px (9) uppercase, 1 px ink border, no fill.
3. Category band, 28 px wide (24), filled in the category colour, no border on its left edge, mono 10 px (9) uppercase label running vertically and reading bottom to top (`writing-mode: vertical-rl` plus `transform: rotate(180deg)`). Same device as the Today card's category block; note the Today block reads top to bottom.

Revised 29 November 2026, built without a canvas artboard: the list is "Upcoming events", every series after today on the day of its next occurrence, soonest first, with no seven-day horizon, so a quiet day or week never leaves the page blank. The heading carries no date range, and the date cell always names the month ("FRI DEC 4"). The body gains a description between the place and the town chip, mono 11 px (10) at 85% opacity, three lines at most on desktop and two on the phone, then an ellipsis; a card whose source gave no description leaves the line out. The first twelve cards that match the filters show, and an outlined "Show more" button (mono uppercase, yellow on hover) adds twelve at a time; the page carries sixty at most, and "See the calendar" follows. The paragraphs around this one describe the card and the list as first decided.

Heading "The week ahead" with the date range at the right is mono uppercase with a 2 px ink underline, as before, and "See the whole month" follows the grid. Cards replace the earlier transparent rows on the ruling; the 28 px rhythm no longer governs this list. Listings are ordered by start time across the week; no day grouping, and the date repeats on every card. Decided 25 October 2026 from option 5A on the canvas.

**Images.** Every card carries a picture; the image cell is never an empty colour block. Two kinds, treated differently so they read as different things:

- An organiser photograph, when the record has one: greyscale, contrast 1.2, `mix-blend-mode: multiply` over a block of the category colour, with a 4 px radial dot screen at 30% multiplied on top (the `.ht` rules in the reference pages). Full colour is reserved for the event page. `design/reference/assets/harbor.jpg` is the stand-in for this case.
- Otherwise a stock illustration from `design/art/`, shown exactly as drawn, no halftone, no tint (the `.ill` rules). Twenty-four flat-shape scenes in the Fumayo palette with a grain filter inside each SVG: three per category (`nightlife`, `active`, `arts`, `learn`, `seasonal`, `fundraisers`, `community`) plus three `general` scenes for records with no category. Choose by category, then pick one of the three from a stable hash of the series id, so the same series always shows the same scene and neighbouring cards vary. (The set was drawn for the first taxonomy's families and renamed on 22 November 2026: music became nightlife, outdoors active, library learn, markets seasonal, civic community; the three family scenes were replaced by three fundraisers scenes.) The scenes are generated by `design/tools/make_art.py`; add scenes there, never by hand-editing the SVGs.

## Tide panel

A 1 px outlined panel in the hero, paper fill: the tide staff on the left (a ruled gauge with blue water fill and a coral marker line at the current level), readings on the right in mono uppercase: height and trend ("3.8 FT ↑", "rising" on desktop), next high and low with times, and a source line.

Data: NOAA CO-OPS tide predictions for a station configured per town (default New Bedford Harbor, Marine Terminal, station 8447636, a reference station; the other towns' subordinate stations are listed in `config.py`). Show predicted height now, direction, next high and low. Cache predictions for the day; the pipeline can fetch them in the scheduled run and write them beside `events.json`. If the data is missing or stale, show the staff unfilled with "Tide data unavailable" and no numbers. The staff is also the only brand mark; it does not appear beside the wordmark.

## Organiser call to action and footer

Since 29 November 2026 the organiser call to action is the tab "Add an event", beside a tab "About" (a short description of the site); the tab row is Events, Groups (the page heading too), About, Add an event. The yellow block below the list and the pop-up form it opened are gone. The same day the controls moved to the top of the three Events views, above the heading: the town select, the category tiles, then the view switch under the tiles, left aligned, as three buttons: List (the Today page), Calendar and Map, the current one pressed in. The town and the category carry from one view to the next. On the calendar the month heading follows the controls, with the month stepper beside it: two joined 36 px square arrow buttons, the unavailable direction greyed; the stickers give up their place to it on the phone.

Also 29 November 2026: the header is one line at every width. The tabs stand on the same blue rule as the logo block, to its right, right justified; there is no second rule and no tab row of their own. On the phone they are set small (11 px, the last one reading "Add") so the four fit beside the logo down to 360 px, and scroll below that. (Since 12 December 2026 they are bracketed words centred on the header's height rather than tabs standing on the rule, and they fit down to 320 px; see Section navigation.) The tide panel is off the Today page and parked (`SHOW_TIDE` in `build.py` restores it) because the tide moved into the logo. The wordmark is now a drawn logo (explorations and the reasoning in `design/explorations/logo/`, option 6b with behaviour D): slack over tide in Inter Extra Bold on the yellow block, one long ink staff as the l of slack and the stem of the t of tide, foot marks cut in the block's yellow, the water in `--st-blue` at the New Bedford Harbor level of the moment, and the t's crossbar in `--st-coral`. The crossbar rides the water at the lowest tides and rests at a t's normal height from about 1.2 ft up. 46 px tall on the phone, 63 px in the 81 px desktop header. This replaces the statements below that the wordmark is words alone in Bricolage Grotesque and that the staff does not appear beside it.

Phone, as first drawn: "Add your event" as a full-width 48 px yellow block with ink text and no outline, below the week-ahead list. Footer: two mono lines, "Every listing is read by a person before it lands here." and "Spotted something wrong? Let us know" (link).

Desktop: footer inside the frame above a 2 px blue rule, with the provenance sentence, the town list and the report link. The organiser call to action has no home on the desktop page yet (Open items).

## Type

- Bricolage Grotesque 700 and 800 for the wordmark, headings, card and row titles, buttons (chosen 29 November 2026 from the seven pairings in `design/explorations/type/`; Archivo 700 and 900 until then). It is loaded with its optical size axis (`opsz` 12 to 96), so the page heading and the wordmark take the display cut with its thin horizontal curves and tapered joins, and titles at card size fall back to the text cut. The page heading, the wordmark and dialog headings are tracked at `--st-letterspacing-display` (-0.03em) with a line height of about 1.05. The canvas artboards still show Archivo until the next reissue.
- IBM Plex Mono 400 and 500 for dates, times, places, prices, labels, controls, section headings, footer, and since 12 December 2026 the section navigation.
- Both from Google Fonts. Load with `display=swap`. Uppercase is applied with CSS `text-transform` on mono labels; source copy stays sentence case per the repository convention.
- Sizes are in `design/tokens.css`.

## Colour

All text is ink `#1A1A1A` on every fill; no white text anywhere. Contrast of ink on the four Fumayo fills is above 6:1. Fills and their jobs are in `design/tokens.css`. Category colours are also the swatch and tint colours for images.

## Line weights and corners

- 2 px: outer frame (ink), header and footer rules (blue), week-ahead heading underline (ink).
- 1.5 px: the navigation brackets (ink and coral), margin lines on the phone, swatch outlines.
- 1 px: all controls, all cards and their internal dividers (the week card's date cell and category band have no inner edge).
- Rounded: frame corners only. Everything else is square. No rotation, no dashed rules, no drop shadows.

## Copy

Public copy is American English (harbor, organizer, canceled). Sentence case in source; CSS handles uppercase. No em dashes. Event titles in reference pages are placeholders; venue names are real.

## Open items

- Organiser call to action on the desktop page: settled 29 November 2026, a tab ("Add an event").
- About page copy: a first summary is in `build.py` (`about_page`); the editors' text replaces it.
- Event page: not yet designed in this direction. Carry the event page's provenance line and report link from `preview/event.html`.
- Calendar view: built 25 October 2026 straight from the vocabulary above, without a canvas artboard. Desktop is a Sunday-first month grid with 1 px ink rules, mono day numbers (today on a yellow block, past days dimmed, neighbouring months hatched), three listings per cell then "+N more"; the phone is a list of day cards in the week card's shape (yellow date cell, listings beside it), empty days left out. One page per month the 60-day window touches, with month links as the outlined buttons. Build screenshots: `design/reference/calendar-build-1280.png` and `calendar-build-390.png`. If the canvas later draws a calendar, the build follows it.
- Groups section: built 8 November 2026 as a directory from `groups.yaml`, in the Events vocabulary without a canvas artboard: one outlined card per group with the name, an area chip and cadence in mono, a short purpose, `.btn` links to the website and social accounts, and the group's next dates when its events come through the pipeline. Two across on desktop, one on the phone. Build screenshots: `design/reference/groups-build-1280.png` and `groups-build-390.png`. If the canvas later draws the directory, the build follows it.
- Map view: built 8 November 2026 from the vocabulary above, without a canvas artboard. The control row with Map pressed, then the map in a 1 px ink frame (Leaflet, vendored; OpenStreetMap tiles quietened toward the paper by a CSS filter) and the places as outlined cards: a swatch in the place's category colour, the name in Bricolage Grotesque 700, a town chip, the address in mono, then up to three listings in the calendar's swatch-time-title form and a "+N more" button. Desktop: map and list side by side (3:2), the list scrolling within the map's height; phone: the map at 58vh, the list beneath. Pins are the view button's pin shape at 30 by 38, filled in the category colour with the count in mono and a 2 px ink offset behind, like the buttons; a town-centre stand-in pin has a dashed outline and a paper fill. The popup is a 1 px ink box with the 3 px offset, holding the same card. The town select and the category tiles filter pins and list together. Build screenshots: `design/reference/map-build-1280.png` and `map-build-390.png`. If the canvas later draws a map, the build follows it.
- Mascot: none. Illustration is the card scene set in `design/art/`; a character, if one ever comes, is a separate decision.
- Splat stickers in the hero are decoration; keep at most three, and drop them on narrow phones if they collide with the tide panel.

## Regenerating the reference pages

```
python3 design/tools/flatten.py design/canvas/Revision-Phone.dc.html design/reference/phone.html
python3 design/tools/flatten.py design/canvas/Revision-Desktop.dc.html design/reference/desktop.html
```

Needs python3 and node. Screenshots in `design/reference/` were rendered from those pages with headless Chromium at 2x. `python3 design/tools/make_art.py` regenerates `design/art/`.

## Filters, revised 8 November 2026

One control row: the town select on the left, the Calendar and Map buttons on the right, at every width. The category and section selects are gone; the tiles are the only category control and the tabs the only section navigation. The tiles form a grid spanning the full content width, one row of eight when the filters block is at least 540 px wide (a container query, since the frame margins change with the viewport) and four by two below that. Calendar and Map are view buttons: Bricolage Grotesque 700 13 px, a 2 px ink offset that presses in on click, the tile yellow on hover and focus, and yellow and pressed in when the button names the page you are on (`aria-current="page"`).
