# Navigation options, 12 December 2026

The editors found the folder tabs out of keeping with the rest of the page: they are the one rounded, blue-outlined, green-filled thing among square ink outlines and yellow blocks. `index.html` shows thirteen other ways to carry the four destinations (Events, Groups, About, Add an event), with today's tabs as option 0 for comparison. These are options to react to, not finished work.

Open `index.html` through a local server (the `design` entry in `.claude/launch.json` serves this folder's parent on port 8766, so the page is `http://localhost:8766/explorations/nav/`). Everything is live: hover, use the Tab key, click an item to make it the current page, and switch between the desktop frame and the 390 px phone frame with the Width buttons (`?phone` opens at the phone width, `#o7` opens at option 7).

1. Index cards: the tabs, squared, 1 px ink, yellow when current.
2. Yellow slider: a second yellow block that slides behind the words.
3. Expanding tiles: icon squares; the current or hovered one opens to show its name.
4. Tile row: the category tiles' twin, icon over mono label.
5. Highlighter: numbered words, a marker stroke drawn under them.
6. Tide marks: each item a small tide staff, water rising on hover, coral crossbar on the current one.
7. Segmented box: one ink box of four mono cells, the yellow sliding between them.
8. Rolling labels: mono buttons, yellow rising from below as the label rolls over.
9. Coloured-in squares: items snapped to the 28 px grid, squares filled one at a time.
10. Yellow reach: the logo block stretches as far as the current page and stops at a coral line.
11. Brackets: lower-case mono words and a travelling pair of square brackets.
12. Margin tabs: sideways index tabs in the strip outside the right margin line.
13. Wave, with Add as a button: a running blue wave under the word, and Add an event split off as the one yellow button.

## Brackets, five ways

The editors asked for five versions of option 11. `brackets.html` shows that option as it was, then:

- 11a Home and away: two pairs. The ink pair stays on the current page, a coral pair follows the pointer and returns under it. Shown at three line weights, 2 px, 1.5 px and 1 px, after the editors asked to see it thinner.
- 11b Yellow between: heavier brackets holding the logo's yellow, words in the heading face.
- 11c Opening, with a note: nothing travels; each word's own pair springs open on hover and on the current page, and a short note unfolds inside (73 listed, 4 that meet; the counts are real for 12 December, the wording is a placeholder). No note on the phone.
- 11d Corner marks: four corners only, around small mono capitals.
- 11e Staff brackets: nearly the header's height, standing on the rule, at the weight of the logo's tide staff with its gauge marks.

In 11, 11b, 11d and 11e nothing marks the current page while the pair is away under the pointer; 11a's second pair is the answer to that and can be added to any of them. In the built site a click loads a new page, so the only travel a visitor sees is on hover and keyboard focus.

## Built

The editors chose 11a with 1.5 px brackets on 12 December 2026 and it went into the site header the same day: the rules are under "The navigation" in `pipeline/slacktide/site_assets/site.css`, the script that moves the coral pair is in `site.js`, and `design/DESIGN.md` (Section navigation) describes it. Two things differ from the preview. The ink pair is drawn on the current link by CSS alone, so it is there before any script runs and without one; only the coral pair is moved by script. And keyboard focus underlines the word in ink as well, because coral on paper is too faint to be the only sign of focus. Option 0 on `index.html`, "Today's tabs", is the header as it was until then.

## How the pages are made

Each page is one hand-written file: the shared header and frame at the top of the style block, one short group of rules per option (`.n1` to `.n13`), and a script that writes the fourteen headers from one list. It reads `../../tokens.css` and the Google fonts, so it needs a connection. Nothing in this folder is read by the site build.
