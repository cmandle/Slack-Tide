"""Logo 6b with a live tide: what the stacked mark looks like at different water levels, and
three ways of letting the New Bedford Harbor tide move it.

    python design/explorations/logo/make_live.py

writes live.html beside this file, with the predictions from data/tide.json embedded (the same
NOAA figures the parked tide panel uses), so "now" on the page is the real tide for the two days
the file covers. The letters are live Inter text from Google Fonts. Nothing here is read by the
site build.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[2]

PAGE = r"""<!doctype html>
<html lang="en-US">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Slack Tide · logo 6b with a live tide</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@600;800&display=block">
<style>
  body { margin: 0; padding: 28px; background: #E9E5DF; color: #1A1A1A; font: 400 13px/1.5 ui-monospace, "IBM Plex Mono", Consolas, monospace; }
  h1 { font: 700 22px/1.2 Inter, system-ui, sans-serif; margin: 0 0 6px; }
  h2 { font: 700 15px/1.2 Inter, system-ui, sans-serif; margin: 0; padding: 14px 20px 4px; }
  p { margin: 0; }
  .lede { max-width: 80ch; margin: 0 0 24px; }
  .opt { background: #F6F1EE; border: 2px solid #1A1A1A; border-radius: 16px; overflow: hidden; margin: 0 0 24px; }
  .opt > p { padding: 0 20px 14px; max-width: 86ch; }
  .strip { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); border-top: 1px solid #1A1A1A;
           background: linear-gradient(#C7D6DE 1px, transparent 1px) 0 0 / 28px 28px, linear-gradient(90deg, #C7D6DE 1px, transparent 1px) 0 0 / 28px 28px, #F6F1EE; }
  .strip figure { margin: 0; padding: 20px 12px 12px; display: flex; flex-direction: column; align-items: center; gap: 8px; }
  .strip figure + figure { border-left: 1px dashed #A9C1CF; }
  figcaption { font-size: 10px; letter-spacing: 0.06em; text-transform: uppercase; text-align: center; }
  svg.logo { display: block; width: 100%%; max-width: 210px; height: auto; }
  .demo { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); border-top: 1px solid #1A1A1A; }
  .demo figure { margin: 0; padding: 22px 16px 14px; display: flex; flex-direction: column; align-items: center; gap: 8px; }
  .demo figure + figure { border-left: 1px dashed #A9C1CF; }
  .demo svg.logo { max-width: 260px; }
  .controls { display: flex; flex-wrap: wrap; gap: 14px; align-items: center; padding: 14px 20px; border-top: 1px solid #1A1A1A; }
  .controls input[type=range] { flex: 1 1 260px; accent-color: #1A1A1A; }
  .controls button { height: 36px; padding: 0 14px; border: 1px solid #1A1A1A; background: #F6F1EE; font: inherit; cursor: pointer; }
  .controls button:hover, .controls button[aria-pressed=true] { background: #FFEF6B; }
  #reading { min-width: 30ch; }
  .small { display: flex; gap: 22px; align-items: flex-end; padding: 14px 20px 18px; border-top: 1px solid #1A1A1A; flex-wrap: wrap; }
  .small .block { display: inline-flex; padding: 10px 14px; background: #FFEF6B; }
  .small svg.logo { width: auto; max-width: none; }
  .small span { font-size: 10px; letter-spacing: 0.06em; text-transform: uppercase; opacity: 0.7; display: block; margin-top: 6px; }
</style>
</head>
<body>
<h1>Logo 6b with a live tide</h1>
<p class="lede">The stem version of the stacked mark, drawn at five water levels on the %(station)s scale (%(lo)s to %(hi)s ft above mean lower low water; the two days on file run from %(dmin)s to %(dmax)s ft). First the behaviour the editors chose (D), then the three it was built from, then all four together on a slider and on the real predictions.</p>

<section class="opt"><h2>D. Chosen: the crossbar rides the water up to a t's height, then the water goes on alone</h2>
<p>At the lowest tides the coral bar sits on the water, down to tide's baseline, and rises with it. When it reaches the height where a t wears its crossbar, level with the tops of the i and the e, it stops and stays, and the blue carries on up the staff and into the l of slack by itself. On this scale the bar comes to rest at about %(cap)s ft, so it is in its t position for most of every tide and dips only around low water.</p>
<div class="strip" data-mode="D"></div></section>

<section class="opt"><h2>A. The crossbar is the water line</h2>
<p>The coral bar and the water rise and fall together along the whole of tide's side of the staff. The most literal reading of the idea. At a low tide the t becomes a stem with a foot; at the top of a spring tide the bar sits just under slack.</p>
<div class="strip" data-mode="A"></div></section>

<section class="opt"><h2>B. The crossbar stays, the water moves</h2>
<p>The coral bar holds the t's place at the x-height, as a fixed mark to read the water against. Only the blue moves, and it has the whole staff to move in, so a high tide climbs into the l of slack. The word never changes shape.</p>
<div class="strip" data-mode="B"></div></section>

<section class="opt"><h2>C. The crossbar moves, within a t's reach</h2>
<p>Bar and water together, as in A, but the travel is held to the band where a crossbar still makes a t. Less movement to see, no odd letters.</p>
<div class="strip" data-mode="C"></div></section>

<section class="opt"><h2>Try it</h2>
<p>Drag the level, play today's tide, or jump to the level at %(station)s right now.</p>
<div class="demo">
  <figure><svg class="logo" id="demo-D"></svg><figcaption>D. Combined</figcaption></figure>
  <figure><svg class="logo" id="demo-A"></svg><figcaption>A. Bar is the water line</figcaption></figure>
  <figure><svg class="logo" id="demo-B"></svg><figcaption>B. Bar stays, water moves</figcaption></figure>
  <figure><svg class="logo" id="demo-C"></svg><figcaption>C. Bar moves in a band</figcaption></figure>
</div>
<div class="controls">
  <input type="range" id="level" min="%(lo)s" max="%(hi)s" step="0.01" value="2" aria-label="Water level in feet">
  <span id="reading"></span>
  <button type="button" id="now">Now</button>
  <button type="button" id="play" aria-pressed="false">Play the two days</button>
</div>
<div class="small" id="small"></div>
</section>

<script>
(function () {
  "use strict";
  var TIDE = %(tide)s;
  var LO = %(lo)s, HI = %(hi)s;
  var INK = "#1A1A1A", PAPER = "#F6F1EE", BLUE = "#86B2CB", CORAL = "#FF6B6C";
  /* Inter's proportions in hundredths of an em, as in make_stacked.py. */
  var XH = 54.6, ASC = 75.6, LEAD = 13, BASE2 = ASC + LEAD, W = 14.5, BAR = 10.5, ARM_L = 13, ARM_R = 15;
  var TOP = -ASC, BOTTOM = BASE2, REST = BASE2 - XH;       /* REST: the bar where a t wears it */

  function lerp(a, b, k) { return a + (b - a) * k; }
  /* Where the top of the bar and the top of the water sit for a level between 0 and 1. */
  function place(mode, k) {
    if (mode === "A") { var y = lerp(BASE2 - BAR - 4, 5, k); return { bar: y, water: y + BAR / 2 }; }
    if (mode === "B") { return { bar: REST, water: lerp(BASE2 - 6, TOP + 14, k) }; }
    if (mode === "D") {
      /* The water has the whole staff; the bar is centred on it until its top edge meets the
         x-height, where a t wears its crossbar, and never drops below tide's baseline. */
      var w = lerp(BASE2 - BAR / 2, TOP + 14, k);
      return { bar: Math.max(REST, Math.min(BASE2 - BAR, w - BAR / 2)), water: w };
    }
    var c = lerp(REST + 13, REST - 13, k); return { bar: c, water: c + BAR / 2 };
  }
  function logo(mode, ft) {
    var k = Math.max(0, Math.min(1, (ft - LO) / (HI - LO))), p = place(mode, k);
    var font = 'font-family="Inter, sans-serif" font-weight="800" font-size="100" letter-spacing="-2" fill="' + INK + '"';
    var s = '<text x="-2.5" y="0" text-anchor="end" ' + font + '>s</text>' +
            '<text x="' + (W + 1.5) + '" y="0" ' + font + '>ack</text>' +
            '<text x="' + (W + ARM_R - 3) + '" y="' + BASE2 + '" ' + font + '>ide</text>' +
            '<rect x="0" y="' + TOP + '" width="' + W + '" height="' + (BOTTOM - TOP) + '" fill="' + INK + '"/>' +
            '<rect x="0" y="' + p.water.toFixed(2) + '" width="' + W + '" height="' + (BOTTOM - p.water).toFixed(2) + '" fill="' + BLUE + '"/>';
    var d = "";
    for (var i = 1; i < 12; i++) {
      var y = TOP + (BOTTOM - TOP) * i / 12;
      if (y < Math.min(p.water, p.bar) - 3) d += "M0 " + y.toFixed(2) + "h" + (W * (i %% 2 === 0 ? 0.6 : 0.38)).toFixed(2);
    }
    if (d) s += '<path d="' + d + '" fill="none" stroke="' + PAPER + '" stroke-width="2.1"/>';
    return s + '<rect x="' + (-ARM_L) + '" y="' + p.bar.toFixed(2) + '" width="' + (ARM_L + W + ARM_R) + '" height="' + BAR + '" fill="' + CORAL + '"/>';
  }
  function fill(svg, mode, ft) {
    svg.setAttribute("viewBox", "-66 -82 262 176");
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", "slack tide, water at " + ft.toFixed(1) + " feet");
    svg.innerHTML = logo(mode, ft);
  }

  /* The strips: five levels each. */
  var samples = [[0, "0.0 ft · a low tide"], [1, "1.0 ft"], [2, "2.0 ft · half tide"], [3, "3.0 ft"], [4.2, "4.2 ft · a high tide"]];
  Array.prototype.forEach.call(document.querySelectorAll(".strip"), function (strip) {
    var mode = strip.getAttribute("data-mode");
    /* D does its moving around low water, so its strip looks closer there. */
    (mode === "D" ? [[0, "0.0 ft · a low tide"], [0.6, "0.6 ft"], [1.2, "1.2 ft · the bar comes to rest"], [2.5, "2.5 ft"], [4.2, "4.2 ft · a high tide"]] : samples).forEach(function (smp) {
      var fig = document.createElement("figure"), svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
      svg.setAttribute("class", "logo"); fill(svg, mode, smp[0]);
      var cap = document.createElement("figcaption"); cap.textContent = smp[1];
      fig.appendChild(svg); fig.appendChild(cap); strip.appendChild(fig);
    });
  });

  /* The demo: slider, the real level now, and the two days on file played through. */
  var slider = document.getElementById("level"), reading = document.getElementById("reading"), small = document.getElementById("small");
  [["D", 64], ["D", 36], ["A", 64], ["B", 64], ["C", 64]].forEach(function (m, i) {
    var cell = document.createElement("div"), block = document.createElement("div"), svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    block.className = "block"; svg.setAttribute("class", "logo"); svg.setAttribute("data-mode", m[0]); svg.setAttribute("height", m[1]);
    svg.setAttribute("width", m[1] * 262 / 176);
    var cap = document.createElement("span"); cap.textContent = m[0] + " at " + m[1] + " px";
    block.appendChild(svg); cell.appendChild(block); cell.appendChild(cap); small.appendChild(cell);
  });
  function show(ft, label) {
    ["D", "A", "B", "C"].forEach(function (m) { fill(document.getElementById("demo-" + m), m, ft); });
    Array.prototype.forEach.call(small.querySelectorAll("svg"), function (s) { fill(s, s.getAttribute("data-mode"), ft); });
    slider.value = ft;
    reading.textContent = ft.toFixed(1) + " ft" + (label ? " · " + label : "");
  }
  function minutes(t) { return Date.parse(t.replace(" ", "T") + ":00Z") / 60000; }
  function levelAt(min) {
    var L = TIDE.levels;
    for (var i = 0; i < L.length - 1; i++) {
      var a = minutes(L[i].t), b = minutes(L[i + 1].t);
      if (min >= a && min <= b) return lerp(L[i].v, L[i + 1].v, (min - a) / (b - a));
    }
    return null;
  }
  function clock(min) {
    var d = new Date(min * 60000), h = d.getUTCHours(), m = d.getUTCMinutes(), ap = h >= 12 ? "PM" : "AM";
    h = h %% 12 || 12;
    return ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"][d.getUTCDay()] + " " + h + ":" + (m < 10 ? "0" : "") + m + " " + ap;
  }
  var timer = null, play = document.getElementById("play");
  function stop() { if (timer) { clearInterval(timer); timer = null; play.setAttribute("aria-pressed", "false"); } }
  slider.addEventListener("input", function () { stop(); show(+slider.value, ""); });
  document.getElementById("now").addEventListener("click", function () {
    stop();
    var min = (Date.now() + TIDE.utc_offset_minutes * 60000) / 60000, v = levelAt(min);
    if (v === null) { reading.textContent = "The predictions on file do not cover this moment; rerun the script."; return; }
    show(v, "%(station)s, " + clock(min));
  });
  play.addEventListener("click", function () {
    if (timer) { stop(); return; }
    play.setAttribute("aria-pressed", "true");
    var a = minutes(TIDE.levels[0].t), b = minutes(TIDE.levels[TIDE.levels.length - 1].t), min = a;
    timer = setInterval(function () { min += 6; if (min > b) min = a; show(levelAt(min), clock(min)); }, 40);
  });
  var first = levelAt((Date.now() + TIDE.utc_offset_minutes * 60000) / 60000);
  show(first === null ? 2 : first, first === null ? "" : "%(station)s, now");
})();
</script>
</body>
</html>
"""


def main():
    from datetime import datetime
    from zoneinfo import ZoneInfo
    tide = json.loads((ROOT / "data" / "tide.json").read_text(encoding="utf-8"))
    vals = [l["v"] for l in tide["levels"]]
    try:
        offset = int(datetime.now(ZoneInfo(tide.get("time_zone") or "America/New_York")).utcoffset().total_seconds() // 60)
    except Exception:   # no time zone data on this Python (Windows without tzdata): Eastern standard time
        offset = -300
    # Where D's bar stops: the water is linear from tide's baseline (less half a bar) to 14 under the staff's top.
    asc, xh, lead, bar, lo, hi = 75.6, 54.6, 13.0, 10.5, -0.5, 5.0
    base2 = asc + lead
    y0, y1 = base2 - bar / 2, -asc + 14
    cap = lo + (hi - lo) * ((base2 - xh + bar / 2) - y0) / (y1 - y0)
    data = {"levels": tide["levels"], "utc_offset_minutes": offset}
    page = PAGE % {"station": tide["station_name"], "lo": "-0.5", "hi": "5", "dmin": f"{min(vals):.1f}", "dmax": f"{max(vals):.1f}", "cap": f"{cap:.1f}",
                   "tide": json.dumps(data, separators=(",", ":"))}
    (HERE / "live.html").write_text(page, encoding="utf-8", newline="\n")
    print(f"wrote {HERE / 'live.html'} with {len(vals)} predictions, {min(vals)} to {max(vals)} ft")


if __name__ == "__main__":
    main()
