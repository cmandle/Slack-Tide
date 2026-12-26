/* South Coast library page. Inlined into library/index.html by make_library.py.
   Filters the cells, shows the chosen piece large and in use, and keeps a shortlist in
   this browser's local storage. No framework and no network. The page is also published
   as a private Claude artifact for the editors, which is why it starts no download, opens
   no dialog and keeps the chosen piece in a plain #name. */
(function () {
  'use strict';
  var KEY = 'slack-tide-library-shortlist';
  var INK = '#1A1A1A', PAPER = '#F6F1EE', YELLOW = '#FFEF6B';
  var PIN = 'M15 37C9 28 2 22 2 14a13 13 0 0126 0c0 8-7 14-13 23z';
  var KIND = { icon: 'Icon', symbol: 'Symbol', art: 'Artwork' };
  var $ = function (id) { return document.getElementById(id); };
  var all = function (sel, root) { return [].slice.call((root || document).querySelectorAll(sel)); };

  var frame = document.querySelector('.frame');
  var cells = all('.cell');
  var byId = {};
  cells.forEach(function (c) { byId[c.dataset.id] = c; });
  var state = { show: 'all', q: '', colour: '', current: null, picks: load() };

  function load() {
    try {
      var v = JSON.parse(localStorage.getItem(KEY) || '[]');
      return Array.isArray(v) ? v.filter(function (p) { return p && byId[p.id]; }) : [];
    } catch (e) { return []; }
  }
  function save() {
    try { localStorage.setItem(KEY, JSON.stringify(state.picks)); } catch (e) { /* private mode */ }
  }
  function pickOf(id) {
    return state.picks.filter(function (p) { return p.id === id; })[0] || null;
  }
  function el(tag, cls, html) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html != null) e.innerHTML = html;
    return e;
  }
  function pic(cell) { return cell.querySelector('.pic').firstElementChild; }
  function isSvg(node) { return node.tagName.toLowerCase() === 'svg'; }
  function box(node) { return node.getAttribute('viewBox').split(' ').map(Number); }
  function sized(cell, w) {
    var p = pic(cell).cloneNode(true);
    p.setAttribute('width', w);
    if (isSvg(p)) {
      var vb = box(p);
      p.setAttribute('height', Math.round(w * vb[3] / vb[2] * 10) / 10);
    } else {
      p.setAttribute('height', Math.round(w * p.getAttribute('height') / pic(cell).getAttribute('width')));
    }
    return p;
  }

  // ------------------------------------------------------------ what is shown
  function applyFilter() {
    var words = state.q.toLowerCase().split(/\s+/).filter(Boolean);
    var shown = 0;
    cells.forEach(function (c) {
      var ok = true;
      if (state.show === 'new') ok = c.hasAttribute('data-new');
      else if (state.show === 'short') ok = !!pickOf(c.dataset.id);
      else if (state.show !== 'all') ok = c.dataset.kind === state.show;
      if (ok && words.length) {
        ok = words.every(function (w) { return c.dataset.search.indexOf(w) !== -1; });
      }
      c.hidden = !ok;
      if (ok) shown += 1;
    });
    all('.group').forEach(function (g) { g.hidden = !g.querySelector('.cell:not([hidden])'); });
    all('.kind').forEach(function (k) { k.hidden = !k.querySelector('.cell:not([hidden])'); });
    $('count').textContent = shown === cells.length ? cells.length + ' pieces'
      : shown + ' of ' + cells.length;
    $('none').hidden = shown !== 0;
    keep();
  }

  function setShow(value) {
    state.show = value;
    all('.seg [data-show]').forEach(function (b) {
      b.setAttribute('aria-pressed', String(b.dataset.show === value));
    });
    applyFilter();
  }

  function setColour(hex) {
    state.colour = hex;
    frame.classList.toggle('recolour', !!hex);
    if (hex) frame.style.setProperty('--c', hex); else frame.style.removeProperty('--c');
    all('[data-colour]').forEach(function (b) {
      b.setAttribute('aria-pressed', String(b.dataset.colour === hex));
    });
    keep();
  }

  // ------------------------------------------------------------ the chosen piece
  function captioned(text, node) {
    var wrap = el('div');
    wrap.appendChild(el('div', 'cap', text));
    wrap.appendChild(node);
    return wrap;
  }
  function inUse(cell) {
    var out = $('i-uses');
    out.innerHTML = '';
    var kind = cell.dataset.kind;
    if (kind === 'icon') {
      var inner = pic(cell).innerHTML;
      var sizes = el('div', 'u');
      [56, 28, 16].forEach(function (s) { sizes.appendChild(sized(cell, s)); });
      out.appendChild(captioned('At 56, 28 and 16 px', sizes));

      var tiles = el('div', 'u');
      [false, true].forEach(function (sel) {
        var t = el('span', sel ? 'tile sel' : 'tile');
        t.appendChild(sized(cell, 28));
        t.appendChild(el('span', '', 'Category'));
        tiles.appendChild(t);
      });
      out.appendChild(captioned('On a category tile, and chosen', tiles));

      var row = el('div', 'u u-row');
      var chip = el('span', 'chip');
      chip.appendChild(sized(cell, 16));
      chip.appendChild(document.createTextNode('Town'));
      row.appendChild(chip);
      row.appendChild(el('span', '', '<svg width="45" height="57" viewBox="0 0 30 38" aria-hidden="true">'
        + '<path d="' + PIN + '" fill="' + PAPER + '" stroke="' + INK + '" stroke-width="1.2" stroke-dasharray="3 2"/>'
        + '<g transform="translate(6.5 5.500) scale(.71)">' + inner + '</g></svg>'));
      row.appendChild(el('span', '', '<svg width="72" height="72" viewBox="0 0 96 96" aria-hidden="true">'
        + '<circle cx="50" cy="50" r="40" fill="' + INK + '"/>'
        + '<circle cx="46" cy="46" r="40" fill="' + YELLOW + '" stroke="' + INK + '" stroke-width="2"/>'
        + '<g transform="translate(21 21) scale(2.083)">' + inner + '</g></svg>'));
      out.appendChild(captioned('Town chip, town pin, sticker', row));
    } else if (kind === 'symbol') {
      var steps = el('div', 'u');
      [24, 20, 16, 14].forEach(function (s) { steps.appendChild(sized(cell, s)); });
      out.appendChild(captioned('At 24, 20, 16 and 14 px', steps));
      var demos = el('div', 'u u-row');
      var button = el('span', 'demo');
      button.appendChild(sized(cell, 14));
      button.appendChild(document.createTextNode(cell.dataset.label));
      demos.appendChild(button);
      var line = el('span', 'demo line');
      line.appendChild(sized(cell, 14));
      line.appendChild(document.createTextNode(cell.dataset.label.toUpperCase()));
      demos.appendChild(line);
      out.appendChild(captioned('In a button, and beside a mono label', demos));
    }
  }

  function show(id, fromUser) {
    var cell = byId[id];
    if (!cell) return;
    state.current = id;
    cells.forEach(function (c) {
      var on = c === cell;
      c.classList.toggle('is-current', on);
      if (on) c.setAttribute('aria-current', 'true'); else c.removeAttribute('aria-current');
    });
    var kind = cell.dataset.kind, big = $('big');
    big.innerHTML = '';
    big.className = 'big';
    var node = pic(cell), w = 120;
    if (kind === 'symbol') w = 96;
    if (kind === 'art') {
      var ratio = isSvg(node) ? box(node)[2] / box(node)[3] : 1.4;
      if (ratio > 6) { w = Number(node.getAttribute('width')); big.className = 'big long'; }
      else if (ratio > 1.15) { w = 280; big.className = 'big fit'; }
      else if (isSvg(node) && box(node)[2] < 40) w = 84;
      else w = 190;
    }
    big.appendChild(sized(cell, w));
    $('i-title').textContent = cell.dataset.label;
    $('i-meta').textContent = KIND[kind] + ' \u00b7 ' + cell.dataset.group;
    $('i-file').textContent = cell.dataset.file.replace(/^(\.\.\/)+/, 'design/');
    $('i-copy').hidden = !isSvg(node);
    $('i-source').hidden = true;
    inUse(cell);
    $('insp').hidden = false;
    $('insp-empty').hidden = true;
    syncAdd();
    if (fromUser) {
      $('side').classList.add('open');
      // replace, not assign: one history entry however many pieces are looked at
      try { location.replace('#' + id); } catch (e) { /* a frame that refuses it */ }
    }
    keep();
  }

  function syncAdd() {
    var p = state.current && pickOf(state.current);
    $('i-add').textContent = p ? 'Remove from shortlist' : 'Add to shortlist';
    $('i-add').classList.toggle('on', !!p);
    $('i-use').value = p ? p.use : '';
  }

  // ------------------------------------------------------------ the shortlist
  function useLabel(value) {
    if (!value) return '';
    var o = $('i-use').querySelector('option[value="' + value + '"]');
    return o ? o.textContent : value;
  }
  function renderShort() {
    var list = $('short-list');
    list.innerHTML = '';
    state.picks.forEach(function (p) {
      var cell = byId[p.id];
      var li = el('li');
      var thumb = el('span', 'thumb');
      var copy = pic(cell).cloneNode(true);
      thumb.appendChild(copy);
      li.appendChild(thumb);
      var what = el('button', 'what');
      what.type = 'button';
      what.dataset.show = p.id;
      what.appendChild(el('b', '', ''));
      what.firstChild.textContent = cell.dataset.label;
      var sub = el('span');
      sub.textContent = useLabel(p.use) || KIND[cell.dataset.kind];
      what.appendChild(sub);
      li.appendChild(what);
      var x = el('button', 'x', '\u00d7');
      x.type = 'button';
      x.dataset.remove = p.id;
      x.setAttribute('aria-label', 'Remove ' + cell.dataset.label);
      li.appendChild(x);
      list.appendChild(li);
    });
    var n = state.picks.length;
    all('[data-short-n]').forEach(function (e) { e.textContent = n; });
    $('short-empty').hidden = n !== 0;
    $('short-actions').hidden = n === 0;
    $('fab').classList.toggle('on', n !== 0);
    cells.forEach(function (c) { c.classList.toggle('picked', !!pickOf(c.dataset.id)); });
    if (state.show === 'short') applyFilter();
    if (!$('short-text').hidden) $('short-text').value = listText();
  }
  function toggle(id) {
    if (pickOf(id)) state.picks = state.picks.filter(function (p) { return p.id !== id; });
    else state.picks.push({ id: id, use: id === state.current ? $('i-use').value : '' });
    save();
    renderShort();
    syncAdd();
  }
  function listText() {
    var months = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August',
      'September', 'October', 'November', 'December'];
    var d = new Date();
    var lines = ['Slack Tide library shortlist, ' + d.getDate() + ' ' + months[d.getMonth()] + ' '
      + d.getFullYear(), ''];
    var placed = state.picks.filter(function (p) { return p.use; });
    var loose = state.picks.filter(function (p) { return !p.use; });
    function name(p, kind) {
      var c = byId[p.id];
      return c.dataset.label + ' (' + (kind ? KIND[c.dataset.kind].toLowerCase() + ', ' : '')
        + p.id.replace(/^[a-z]+-/, '') + ')';
    }
    placed.forEach(function (p) { lines.push(useLabel(p.use) + ': ' + name(p, true)); });
    if (placed.length && loose.length) lines.push('');
    ['icon', 'symbol', 'art'].forEach(function (kind) {
      var of = loose.filter(function (p) { return byId[p.id].dataset.kind === kind; });
      if (of.length) lines.push(KIND[kind] + (kind === 'art' ? '' : 's') + ': ' + of.map(function (p) { return name(p); }).join('; '));
    });
    return lines.join('\n');
  }

  // reveal: a read-only text box that takes the text when the browser refuses the clipboard,
  // so "Select and copy" has something to select
  function copyText(text, button, reveal) {
    var label = button.dataset.label || (button.dataset.label = button.textContent);
    function flash(msg) {
      button.textContent = msg;
      setTimeout(function () { button.textContent = label; }, 1400);
    }
    function fallback() {
      var t = el('textarea');
      t.value = text;
      t.setAttribute('readonly', '');
      t.style.position = 'fixed';
      t.style.opacity = '0';
      document.body.appendChild(t);
      t.select();
      var ok = false;
      try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
      document.body.removeChild(t);
      if (!ok && reveal) {
        reveal.hidden = false;
        reveal.value = text;
        reveal.focus();
        reveal.select();
      }
      flash(ok ? 'Copied' : 'Select and copy');
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { flash('Copied'); }, fallback);
    } else {
      fallback();
    }
  }

  function source(cell) {
    var s = pic(cell).cloneNode(true);
    var vb = box(s);
    s.setAttribute('xmlns', 'http://www.w3.org/2000/svg');
    s.setAttribute('width', vb[2]);
    s.setAttribute('height', vb[3]);
    all('.m', s).forEach(function (e) {
      if (state.colour) e.setAttribute('fill', state.colour);
      e.removeAttribute('class');
    });
    all('.ms', s).forEach(function (e) {
      if (state.colour) e.setAttribute('stroke', state.colour);
      e.removeAttribute('class');
    });
    return s.outerHTML.replace(/currentColor/g, INK);
  }

  // ------------------------------------------------------------ wiring
  document.querySelector('.lib').addEventListener('click', function (e) {
    var cell = e.target.closest('.cell');
    if (cell) show(cell.dataset.id, true);
  });
  $('q').addEventListener('input', function () { state.q = this.value; applyFilter(); });
  all('.seg [data-show]').forEach(function (b) {
    b.addEventListener('click', function () { setShow(b.dataset.show); });
  });
  all('[data-colour]').forEach(function (b) {
    b.addEventListener('click', function () { setColour(b.dataset.colour); });
  });
  $('i-add').addEventListener('click', function () { if (state.current) toggle(state.current); });
  $('i-use').addEventListener('change', function () {
    var p = state.current && pickOf(state.current);
    if (!p) { toggle(state.current); return; }  // choosing a place shortlists the piece
    p.use = this.value;
    save();
    renderShort();
  });
  $('i-copy').addEventListener('click', function () {
    if (state.current) copyText(source(byId[state.current]), this, $('i-source'));
  });
  $('short-list').addEventListener('click', function (e) {
    var rm = e.target.closest('[data-remove]');
    var go = e.target.closest('[data-show]');
    if (rm) toggle(rm.dataset.remove);
    else if (go) { show(go.dataset.show, true); byId[go.dataset.show].scrollIntoView({ block: 'center' }); }
  });
  $('short-copy').addEventListener('click', function () {
    var text = listText();
    $('short-text').hidden = false;
    $('short-text').value = text;
    copyText(text, this, $('short-text'));
  });
  var arming = null;
  $('short-clear').addEventListener('click', function () {
    var b = this;
    if (arming) {
      clearTimeout(arming);
      arming = null;
      b.textContent = 'Clear';
      state.picks = [];
      $('short-text').hidden = true;
      save();
      renderShort();
      syncAdd();
      return;
    }
    b.textContent = 'Clear all? Press again';
    arming = setTimeout(function () { arming = null; b.textContent = 'Clear'; }, 3000);
  });
  $('fab').addEventListener('click', function () { $('side').classList.toggle('open'); });
  $('side-close').addEventListener('click', function () { $('side').classList.remove('open'); });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') $('side').classList.remove('open');
  });

  // the side column stands clear of the bar, which wraps to two rows on a narrow window
  function clearBar() {
    frame.style.setProperty('--bar', document.querySelector('.bar').offsetHeight + 'px');
  }
  window.addEventListener('resize', clearBar);
  clearBar();

  // ------------------------------------------------------------ the published copy
  // Hosted as a Claude artifact, the page is reloaded for whoever has it open when a new
  // version is published. The host keeps what view() returns and hands it back to restore(),
  // so the search, the filter, the colour and the chosen piece come through. Anywhere else
  // window.claude is absent and none of this runs. The shortlist is in local storage already.
  var hot = window.claude && window.claude.hot;
  function view() {
    return { show: state.show, q: state.q, colour: state.colour, current: state.current };
  }
  function keep() {
    if (hot && hot.snapshot) { try { hot.snapshot(view); } catch (e) { /* not kept */ } }
  }
  function restore(v) {
    if (!v || typeof v !== 'object') return;
    if (typeof v.q === 'string') { state.q = v.q; $('q').value = v.q; }
    if (all('[data-colour]').some(function (b) { return b.dataset.colour === v.colour; })) {
      setColour(v.colour);
    }
    if (all('.seg [data-show]').some(function (b) { return b.dataset.show === v.show; })) {
      setShow(v.show);
    } else {
      applyFilter();
    }
    if (byId[v.current]) show(v.current, false);
  }

  function fromHash(scroll) {
    var id = location.hash.slice(1);
    if (!byId[id] || id === state.current) return;
    show(id, false);
    if (scroll) byId[id].scrollIntoView({ block: 'center' });
  }
  window.addEventListener('hashchange', function () { fromHash(true); });

  applyFilter();
  renderShort();
  fromHash(true);
  if (hot && hot.ready) { try { hot.ready(restore); } catch (e) { /* starts as new */ } }
}());
