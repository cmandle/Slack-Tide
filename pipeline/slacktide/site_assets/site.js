/* Slack Tide, Events section. Plain JavaScript: town and category filters over server-rendered
   markup, and a tide panel that follows the clock using the predictions embedded in the page. */
(function () {
  "use strict";

  var townSelect = document.getElementById("town");
  var tiles = Array.prototype.slice.call(document.querySelectorAll(".tile[data-cat]"));
  var cards = Array.prototype.slice.call(document.querySelectorAll(".card[data-town]"));
  var rows = Array.prototype.slice.call(document.querySelectorAll(".week-card[data-town]"));
  var calDays = Array.prototype.slice.call(document.querySelectorAll(".cal-day"));
  var CAL_SHOW = 3;
  /* Upcoming events: the first UP_STEP matches show, "Show more" adds UP_STEP at a time. Without
     JavaScript the whole list is on the page. Changing a filter starts the count again. */
  var UP_STEP = 12, upLimit = UP_STEP;
  var showMore = document.getElementById("week-show");
  var state = { town: "", cat: "" };

  /* The town and the category follow the visitor between the List, Calendar and Map views for as
     long as the browser tab is open (sessionStorage), so switching views keeps the selection. */
  var STORE = "st-filter";
  var isView = !!townSelect || tiles.length > 0;
  function restore() {
    try {
      var saved = JSON.parse(window.sessionStorage.getItem(STORE) || "{}");
      if (typeof saved.town === "string") state.town = saved.town;
      if (typeof saved.cat === "string") state.cat = saved.cat;
    } catch (e) {}
    if (townSelect) {
      townSelect.value = state.town;
      if (townSelect.value !== state.town) { state.town = ""; townSelect.value = ""; }   /* a town this page does not list */
    }
    if (state.cat && !tiles.some(function (t) { return t.getAttribute("data-cat") === state.cat; })) state.cat = "";
  }
  function remember() {
    try { window.sessionStorage.setItem(STORE, JSON.stringify(state)); } catch (e) {}
  }

  /* A listing carries every category it is in as data-cats (slugs, space-separated; the
     primary alone is data-cat), so a tile matches it under any of them. */
  function hasCat(el, cat) {
    var cats = el.getAttribute("data-cats");
    if (cats === null) cats = el.getAttribute("data-cat") || "";
    return (" " + cats + " ").indexOf(" " + cat + " ") >= 0;
  }
  function matches(el) {
    return (!state.town || el.getAttribute("data-town") === state.town) &&
           (!state.cat || hasCat(el, state.cat));
  }

  function applyFilters() {
    remember();
    var shown = 0, weekShown = 0;
    cards.forEach(function (c) { var on = matches(c); c.hidden = !on; if (on) shown++; });
    rows.forEach(function (r) { var on = matches(r); r.hidden = !on || weekShown >= upLimit; if (on) weekShown++; });
    if (showMore) showMore.hidden = weekShown <= upLimit;
    var tonightEmpty = document.getElementById("tonight-empty");
    if (tonightEmpty) tonightEmpty.hidden = shown > 0;
    var weekEmpty = document.getElementById("week-empty");
    if (weekEmpty) weekEmpty.hidden = weekShown > 0;
    /* Calendar cells: the first CAL_SHOW matches show, the rest sit behind "+N more" until the
       cell is expanded; on the phone a day with no match disappears. */
    var calShown = 0;
    calDays.forEach(function (day) {
      var evs = Array.prototype.slice.call(day.querySelectorAll(".cal-ev"));
      var expanded = day.hasAttribute("data-expanded"), n = 0;
      evs.forEach(function (ev) {
        var on = matches(ev);
        ev.hidden = !on || (!expanded && n >= CAL_SHOW && window.innerWidth >= 700);
        if (on) n++;
      });
      calShown += n;
      if (n) day.removeAttribute("data-hidden"); else if (!day.hasAttribute("data-outside")) day.setAttribute("data-hidden", "");
      var more = day.querySelector(".cal-more");
      if (more) {
        var extra = n - CAL_SHOW;
        more.hidden = expanded || extra <= 0 || window.innerWidth < 700;
        more.textContent = "+" + Math.max(extra, 0) + " more";
      }
    });
    var calEmpty = document.getElementById("cal-empty");
    if (calEmpty) calEmpty.hidden = calShown > 0;
    tiles.forEach(function (t) {
      t.setAttribute("aria-pressed", t.getAttribute("data-cat") === state.cat ? "true" : "false");
    });
    /* The map page listens (map.js) and filters its places and pins the same way. */
    if (typeof CustomEvent === "function") {
      document.dispatchEvent(new CustomEvent("st:filter", { detail: { town: state.town, cat: state.cat } }));
    }
  }

  if (townSelect) {
    townSelect.addEventListener("change", function () { state.town = townSelect.value; upLimit = UP_STEP; applyFilters(); });
  }
  if (showMore) {
    showMore.addEventListener("click", function () { upLimit += UP_STEP; applyFilters(); });
  }
  calDays.forEach(function (day) {
    var more = day.querySelector(".cal-more");
    if (more) more.addEventListener("click", function () { day.setAttribute("data-expanded", ""); applyFilters(); });
  });
  if (calDays.length) {
    var resized;
    window.addEventListener("resize", function () { clearTimeout(resized); resized = setTimeout(applyFilters, 150); });
  }
  tiles.forEach(function (t) {
    t.addEventListener("click", function () {
      var cat = t.getAttribute("data-cat");
      state.cat = (state.cat === cat) ? "" : cat;
      upLimit = UP_STEP;
      applyFilters();
    });
  });

  /* First pass, with the selection carried over from the last view. It waits for the other
     deferred scripts so that map.js is listening when the filter is announced. */
  if (isView) {
    restore();
    if (document.readyState !== "complete") document.addEventListener("DOMContentLoaded", applyFilters);
    else applyFilters();
    /* Again once the page is shown: Back and Forward bring a page back with the town it had when
       it was left (the browser refills the select, or revives the whole page from its cache);
       the selection made since wins. */
    window.addEventListener("pageshow", function (e) { restore(); if (e.persisted) upLimit = UP_STEP; applyFilters(); });
  }

  /* Stickers drift aside while a section tab is hovered or focused. */
  var stickers = document.querySelector(".stickers");
  if (stickers) {
    Array.prototype.forEach.call(document.querySelectorAll(".tab"), function (tab) {
      ["mouseenter", "focus"].forEach(function (ev) { tab.addEventListener(ev, function () { stickers.classList.add("is-nudged"); }); });
      ["mouseleave", "blur"].forEach(function (ev) { tab.addEventListener(ev, function () { stickers.classList.remove("is-nudged"); }); });
    });
  }

  /* The navigation's brackets. The ink pair around the current page is CSS; this moves the coral
     pair, which rests unseen on the current page, leaves for the link under the pointer or the
     keyboard focus, and goes back when they leave. site.css reads what is set here: --nav-x and
     --nav-w (the link's offset and width in the row), .is-away while the pair is out, .is-set to
     place it without travel, .is-live once this has taken over from the stylesheet's own hover. */
  var nav = document.querySelector(".tabs");
  if (nav) {
    var navHome = nav.querySelector('.tab[aria-current="page"]');
    var navTimer = 0;
    var navFind = function (state) { try { return nav.querySelector(".tab:" + state); } catch (e) { return null; } };
    var navPlace = function (link) {
      nav.style.setProperty("--nav-x", link.offsetLeft + "px");
      nav.style.setProperty("--nav-w", link.offsetWidth + "px");
    };
    var navPoint = function (link) {
      var to = link || navHome;
      window.clearTimeout(navTimer);
      if (!to) { nav.classList.remove("is-away"); return; }
      if (!nav.classList.contains("is-away")) {
        /* Setting out: start from the current page as it is laid out now (a font may have arrived
           since the last time), or appear in place on a page that has no current link. */
        nav.classList.add("is-set");
        navPlace(navHome || to);
        void nav.offsetWidth;
        nav.classList.remove("is-set");
      }
      navPlace(to);
      if (to === navHome) nav.classList.remove("is-away"); else nav.classList.add("is-away");
    };
    Array.prototype.forEach.call(nav.querySelectorAll(".tab"), function (link) {
      link.addEventListener("mouseenter", function () { navPoint(link); });
      /* A moment's grace on leaving, so crossing the gap to the next word is one journey, not two. */
      link.addEventListener("mouseleave", function () {
        window.clearTimeout(navTimer);
        navTimer = window.setTimeout(function () { navPoint(navFind("focus-visible")); }, 90);
      });
      link.addEventListener("focus", function () { navPoint(link); });
      link.addEventListener("blur", function () { navPoint(navFind("hover")); });
    });
    /* Back and Forward can revive the page as it was left, the pair still out on the link clicked. */
    window.addEventListener("pageshow", function (e) { if (e.persisted) navPoint(navFind("focus-visible")); });
    nav.classList.add("is-live");
  }

  /* The form posts to a Google Form when one is configured (data-action), else it opens the
     visitor's email client with the details filled in. The hidden "website" field catches bots. */
  function formData(form) {
    var d = {};
    ["title", "date", "start", "end", "venue", "town", "kind", "category", "url", "cost", "description", "name", "email"].forEach(function (k) {
      var el = form.elements[k]; d[k] = el ? String(el.value || "").trim() : "";
    });
    return d;
  }
  function mailtoFor(form, d) {
    var lines = ["Event: " + d.title, "Date: " + d.date, "Start: " + d.start, "End: " + d.end, "Venue: " + d.venue,
                 "Town: " + d.town, "Type: " + d.kind, "Category: " + d.category, "Link: " + d.url, "Cost: " + d.cost,
                 "", d.description, "", "From: " + d.name + " <" + d.email + ">"];
    return form.getAttribute("data-contact") + "?subject=" + encodeURIComponent("Event for Slack Tide: " + d.title) +
           "&body=" + encodeURIComponent(lines.join("\n"));
  }
  Array.prototype.forEach.call(document.querySelectorAll("form.add-form"), function (form) {
    var statusEl = form.querySelector(".form-status");
    function say(msg, bad) { if (statusEl) { statusEl.textContent = msg; statusEl.classList.toggle("is-bad", !!bad); } }
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (form.elements.website && form.elements.website.value) { say("Thank you. We will read it on Sunday."); form.reset(); return; }
      if (!form.checkValidity()) { form.reportValidity(); return; }
      var d = formData(form);
      var action = form.getAttribute("data-action");
      if (!action) { window.location.href = mailtoFor(form, d); say("Your email client should open with the details filled in."); return; }
      var fields = {};
      try { fields = JSON.parse(form.getAttribute("data-fields") || "{}"); } catch (err) {}
      var body = new FormData();
      Object.keys(fields).forEach(function (k) { if (d[k] !== undefined) body.append(fields[k], d[k]); });
      say("Sending…");
      fetch(action, { method: "POST", mode: "no-cors", body: body })
        .then(function () { say("Thank you. A person reads every submission, usually on Sunday."); form.reset(); })
        .catch(function () { say("That did not go through. Email us instead: " + form.getAttribute("data-contact").replace("mailto:", ""), true); });
    });
  });

  /* The logo's staff is a tide gauge. The build draws it at the level of the moment it ran and
     embeds the predictions; this keeps it on the clock. The water has the whole staff. The coral
     crossbar rides the water at the lowest tides and stops at the height where a t wears it.
     (build.logo_place() is the same arithmetic.) */
  (function () {
    var svg = document.querySelector(".wordmark .logo"), src = document.getElementById("logo-tide");
    if (!svg || !src) return;
    var T;
    try { T = JSON.parse(src.textContent); } catch (e) { return; }
    var g = T.geom, t0 = Date.parse(T.t0 + ":00Z") / 60000;
    var water = svg.querySelector(".logo-water"), bar = svg.querySelector(".logo-bar"), marks = svg.querySelector(".logo-marks");
    var link = svg.parentNode;
    if (!water || !bar || !marks) return;
    function levelNow() {
      var m = (Date.now() + T.utc_offset_minutes * 60000) / 60000 - t0, L = T.levels;
      for (var i = 0; i < L.length - 1; i++) {
        if (m >= L[i][0] && m <= L[i + 1][0]) return L[i][1] + (L[i + 1][1] - L[i][1]) * (m - L[i][0]) / (L[i + 1][0] - L[i][0]);
      }
      return null;   /* the predictions on the page do not reach this moment */
    }
    function clock(min) {
      var d = new Date((t0 + min) * 60000), h = d.getUTCHours(), mm = d.getUTCMinutes();
      return (h % 12 || 12) + ":" + (mm < 10 ? "0" : "") + mm + " " + (h >= 12 ? "PM" : "AM");
    }
    function reading(ft) {
      var m = (Date.now() + T.utc_offset_minutes * 60000) / 60000 - t0, L = T.levels, trend = "slack";
      for (var i = 0; i < L.length - 1; i++) {
        if (m >= L[i][0] && m < L[i + 1][0]) { if (L[i + 1][1] !== L[i][1]) trend = L[i + 1][1] > L[i][1] ? "rising" : "falling"; break; }
      }
      var out = "Right now it is " + ft.toFixed(1) + " ft and " + trend;
      var turn = (T.hilo || []).filter(function (h) { return h[0] > m; })[0];
      if (turn) out += "; " + (turn[1] === "H" ? "high" : "low") + " water is at " + clock(turn[0]);
      return out + ".";
    }
    function draw() {
      var ft = levelNow(), known = ft !== null;
      if (!known) ft = T.rest;
      var k = Math.max(0, Math.min(1, (ft - T.lo) / (T.hi - T.lo)));
      var low = g.base2 - g.bar / 2, w = low + (g.top + 14 - low) * k;
      var b = Math.max(g.bar_rest, Math.min(g.base2 - g.bar, w - g.bar / 2));
      water.setAttribute("y", w.toFixed(2)); water.setAttribute("height", (g.bottom - w).toFixed(2));
      bar.setAttribute("y", b.toFixed(2));
      var d = "";
      for (var i = 1; i < g.marks; i++) {
        var y = g.top + (g.bottom - g.top) * i / g.marks;
        if (y < Math.min(b, w) - 3) d += "M0 " + y.toFixed(2) + "h" + (g.stem * (i % 2 === 0 ? 0.6 : 0.38)).toFixed(2);
      }
      marks.setAttribute("d", d);
      if (known) link.setAttribute("title", "Tide at " + T.station + ": " + ft.toFixed(1) + " ft");
      else link.removeAttribute("title");
      /* The About page says the same in words (build.tide_reading() writes the first one). */
      var said = known ? reading(ft) : "";
      Array.prototype.forEach.call(document.querySelectorAll(".tide-reading"), function (el) { el.textContent = said; });
    }
    draw();
    setInterval(draw, 60000);
  })();

  /* Tide panel */
  var panel = document.getElementById("tide");
  var dataEl = document.getElementById("tide-data");
  if (!panel || !dataEl) return;
  var tide;
  try { tide = JSON.parse(dataEl.textContent); } catch (e) { return; }

  function unavailable() {
    panel.setAttribute("data-state", "unavailable");
    var msg = panel.querySelector(".tide-unavailable");
    if (msg) msg.hidden = false;
    Array.prototype.forEach.call(panel.querySelectorAll(".tide-staff, .tide-readings"), function (el) { el.hidden = true; });
  }

  var fetched = Date.parse(tide.fetched_at);
  if (!isFinite(fetched) || Date.now() - fetched > tide.max_age_hours * 3600 * 1000) { unavailable(); return; }

  /* Predictions are stamped in the station's local time without an offset; compare them
     against the clock as the station sees it, using the offset embedded at build time. */
  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function stationNow() {
    var local = new Date(Date.now() + tide.utc_offset_minutes * 60000);
    return local.getUTCFullYear() + "-" + pad(local.getUTCMonth() + 1) + "-" + pad(local.getUTCDate()) +
           " " + pad(local.getUTCHours()) + ":" + pad(local.getUTCMinutes());
  }
  function fmtTime(t) {
    var hm = t.slice(11).split(":"), h = +hm[0], m = hm[1];
    var ampm = h >= 12 ? "PM" : "AM"; h = h % 12; if (h === 0) h = 12;
    return h + ":" + m + " " + ampm;
  }

  function update() {
    var now = stationNow();
    var levels = tide.levels, cur = null, next = null;
    for (var i = 0; i < levels.length; i++) {
      if (levels[i].t <= now) cur = levels[i]; else { next = levels[i]; break; }
    }
    if (!cur) { unavailable(); return; }
    var v = cur.v;
    if (next) {
      var a = Date.parse(cur.t.replace(" ", "T") + "Z"), b = Date.parse(next.t.replace(" ", "T") + "Z");
      var n = Date.parse(now.replace(" ", "T") + ":00Z");
      if (b > a) v = cur.v + (next.v - cur.v) * Math.max(0, Math.min(1, (n - a) / (b - a)));
    }
    var trend = next ? (next.v > cur.v ? "rising" : next.v < cur.v ? "falling" : "slack") : "";
    var arrow = trend === "rising" ? "↑" : trend === "falling" ? "↓" : "→";
    var nowEl = panel.querySelector(".tide-now");
    if (nowEl) {
      nowEl.textContent = "";
      nowEl.appendChild(document.createTextNode(v.toFixed(1) + " ft " + arrow));
      if (trend) { var s = document.createElement("span"); s.className = "long"; s.textContent = " " + trend; nowEl.appendChild(s); }
    }

    var staff = panel.querySelector(".tide-staff");
    if (staff) {
      var min = +staff.getAttribute("data-min"), max = +staff.getAttribute("data-max");
      var top = +staff.getAttribute("data-top"), bottom = +staff.getAttribute("data-bottom");
      var y = bottom - (bottom - top) * Math.max(0, Math.min(1, (v - min) / (max - min)));
      var water = staff.querySelector(".tide-water");
      if (water) { water.setAttribute("y", y); water.setAttribute("height", bottom - y); }
      var mark = staff.querySelector(".tide-mark");
      if (mark) mark.setAttribute("transform", "translate(0 " + y + ")");
      staff.setAttribute("aria-label", "Tide staff, " + v.toFixed(1) + " feet" + (trend ? " and " + trend : ""));
    }

    var hilo = panel.querySelector(".tide-hilo");
    if (hilo) {
      var upcoming = tide.hilo.filter(function (h) { return h.t > now; }).slice(0, 2);
      if (upcoming.length) {
        hilo.textContent = "";
        upcoming.forEach(function (h, i) {
          if (i) { var sep = document.createElement("span"); sep.className = "sep"; sep.textContent = " · "; hilo.appendChild(sep); }
          var sp = document.createElement("span");
          sp.textContent = (h.type === "H" ? "High " : "Low ") + fmtTime(h.t);
          hilo.appendChild(sp);
        });
      }
    }
  }
  update();
  setInterval(update, 60000);
})();
