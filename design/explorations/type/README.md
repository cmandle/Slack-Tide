# Type exploration, 29 November 2026

Seven font pairings for the site, read against a Tubik Studio reference page ("Morning, mostly", a Risograph print series site): a heavy, tightly tracked grotesque for the headline and titles, a monospace for every label, the plain weight of the same grotesque for body copy, and one accent word in the headline in a warm red. Nothing else in the design changes: paper, grid, margin lines, rules, cards and the category colours are the current vocabulary from `design/DESIGN.md`.

Decision, 29 November 2026: option G, Bricolage Grotesque 800 over IBM Plex Mono, applied to the site the same day (`build.py` `FONT_URL`, `design/tokens.css` `--st-font-sans` and the heading weights, `--st-letterspacing-display` in the site CSS). The homepage copies here were generated before the switch and still show the override on top of the Archivo build; rerun the script for current ones.

## Files

- `specimen.html`: the five options stacked, each in a frame of its own. `?opt=b` shows one. Open it in a browser; fonts come from Google Fonts.
- `home-a.html` to `home-e.html`: the built homepage with each pairing swapped in by a CSS override. Generated from `site/index.html`, so they go stale with the site; rerun the script.
- `shots/`: 1280 px screenshots of each, from headless Edge. `specimen-all.png` is the whole specimen page.
- `make_previews.py`: regenerates the homepage copies and the screenshots.

## The options

All are on Google Fonts; weights listed are the ones the override loads.

| Key | Headline and titles | Labels | Notes |
| --- | --- | --- | --- |
| A | Archivo 900, tracking -0.045em | IBM Plex Mono | The current fonts. Only the headline tracking, size and the accent word are new. Closest to the reference already; the heavy weight is a touch wider and rounder than the reference's. |
| B | Inter Tight 800 | JetBrains Mono | Nearest match to the reference headline: narrow, tight, big x-height. Inter's body weight is very plain. JetBrains Mono is a little wider than Plex. |
| C | Instrument Sans 700 | Geist Mono | Compact and slightly quirky in the 'a' and 'g'; tops out at 700, so the headline is lighter than the others. Geist Mono is the most neutral mono here. |
| D | Schibsted Grotesk 800 | Space Mono | Warmer, with more character in the terminals; the 800 is as heavy as Archivo 900. Space Mono has the retro print feel of the reference's labels but is wide, which crowds the chips and the vertical bands. |
| E | Hanken Grotesk 800 | DM Mono | Softest of the five, a little condensed. DM Mono is small and quiet. |
| F | Inter 700, display optical size, tracking -0.03em, line height 1.08 | IBM Plex Mono | Added 29 November after the reference headline was identified as Inter Display. Inter is loaded with its `opsz` axis so the headline gets the display cut (tighter spacing, finer details) and titles the text cut. Only the sans changes; the mono is the current one. |
| G | Bricolage Grotesque 800, display optical size, tracking -0.03em, line height 1.05 | IBM Plex Mono | Added 29 November. A grotesque with contrast: thin horizontal curves, tapered joins, a tucked-in 'a' and 't'. The display cut at 96 opsz is used for the headline; titles fall back to the text cut. The most characterful of the seven; the headline carries a hint of the Risograph print look where Inter is neutral. |

## What changes if one is adopted

1. `pipeline/slacktide/build.py`: `FONT_URL`.
2. `design/tokens.css` and `site/assets/tokens.css` (the build copies it): `--st-font-sans`, `--st-font-mono`, and the headline weights if the family has no 900.
3. `site/assets/site.css`: headline tracking (`.hero h1`, `.wordmark`), and the accent word if kept (`<em>` inside the h1, coloured; it needs a line in the template in `build.py`).
4. `design/DESIGN.md`, "Type", and the canvas on the next reissue.
