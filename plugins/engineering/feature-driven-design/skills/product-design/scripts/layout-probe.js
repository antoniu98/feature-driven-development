// Layout probe: run in the page (browser javascript tool) at ONE viewport width.
// Returns a compact JSON report of broken layout. Paste this whole file as the expression.
// Elements inside [data-probe-ignore] (e.g. a mockup's state switcher) are skipped.
(() => {
  const TOL = 1, MIN_TARGET = 24, MIN_TEXT = 12, MAX_ISSUES = 40;
  const vw = document.documentElement.clientWidth;
  const vh = document.documentElement.clientHeight;
  if (!vw) return JSON.stringify({ error: 'viewport width is 0: browser pane hidden or not sized; show it or resize_window, then rerun' });
  const found = [];
  const CONTROL = 'button,[role=button],[role=menuitem],[role=option],[role=tab],[role=checkbox],[role=radio],[role=switch],a[href],input:not([type=hidden]),select,textarea,summary,label[for]';
  let unchecked = 0;
  const shown = (e) => {
    const s = getComputedStyle(e), b = e.getBoundingClientRect();
    return s.display !== 'none' && s.visibility !== 'hidden' && b.width > 0 && b.height > 0;
  };
  const MODAL = 'dialog[open],[role=dialog],[role=alertdialog],[aria-modal=true]';
  const POPUP = MODAL + ',[role=menu],[role=listbox],[role=tooltip],[popover]';
  const live = (sel) => [...document.body.querySelectorAll(sel)].filter(
    (e) => shown(e) && !e.closest('[data-probe-ignore]') && !(e.parentElement && e.parentElement.closest(sel))
  );
  const dialogs = live(MODAL), popups = live(POPUP);
  // A point inside every clipping ancestor of el, so a hit test there means what it says
  const reachable = (el, x, y) => {
    for (let e = el.parentElement; e && e !== document.body; e = e.parentElement) {
      if (getComputedStyle(e).overflow === 'visible') continue;
      const b = e.getBoundingClientRect();
      if (x < b.left || x > b.right || y < b.top || y > b.bottom) return false;
    }
    return true;
  };
  const label = (el) => {
    const parts = [];
    for (let e = el; e && e !== document.body && parts.length < 3; e = e.parentElement) {
      let s = e.tagName.toLowerCase();
      if (e.id) { parts.unshift(s + '#' + e.id); break; }
      const c = [...e.classList].slice(0, 2).join('.');
      parts.unshift(c ? s + '.' + c : s);
    }
    return parts.join('>') || 'body';
  };
  const add = (type, severity, el, detail) => found.push({ type, severity, node: el, detail });
  const scrolls = (cs) => /auto|scroll/.test(cs.overflowX);
  const inScroller = (el) => {
    for (let e = el.parentElement; e && e !== document.body; e = e.parentElement) {
      if (scrolls(getComputedStyle(e))) return true;
    }
    return false;
  };
  const ownText = (el) => [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim());
  const all = [...document.body.querySelectorAll('*')].filter(
    (el) => !/^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE|PATH|DEFS)$/i.test(el.tagName) && !el.closest('[data-probe-ignore]')
  );

  if (dialogs.length > 1) {
    add('stacked-dialogs', 'high', dialogs[1], `${dialogs.length} dialogs open at once; a state shows one at most`);
  }
  if (document.documentElement.scrollWidth > vw + TOL) {
    add('page-h-scroll', 'high', document.body, `page ${document.documentElement.scrollWidth}px > viewport ${vw}px`);
  }

  for (const el of all) {
    const cs = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    if (cs.display === 'none' || cs.display === 'contents' || cs.visibility === 'hidden' || !r.width || !r.height) continue;
    const text = ownText(el);
    const scroller = scrolls(cs);

    // Content bigger than its own box
    if (!scroller && el.clientWidth > 0 && el.scrollWidth > el.clientWidth + TOL) {
      const d = `content ${el.scrollWidth}px in box ${el.clientWidth}px`;
      if (/hidden|clip/.test(cs.overflowX)) {
        if (cs.textOverflow === 'ellipsis') add('truncated', 'low', el, d + ' (ellipsis: full value must be reachable)');
        else add(text ? 'clipped-text' : 'clipped-content', 'high', el, d);
      } else {
        add('overflows-box', 'high', el, d);
      }
    }
    if (el.clientHeight > 0 && el.scrollHeight > el.clientHeight + TOL && /hidden|clip|visible/.test(cs.overflowY)) {
      if (cs.overflowY !== 'visible' || (cs.height !== 'auto' && el.scrollHeight - el.clientHeight > TOL)) {
        add('overflows-box-y', 'high', el, `content ${el.scrollHeight}px in box ${el.clientHeight}px`);
      }
    }

    // In-flow child wider than its parent
    const p = el.parentElement;
    if (p && p !== document.body && !/absolute|fixed/.test(cs.position)) {
      const ps = getComputedStyle(p);
      if (ps.display !== 'contents' && !scrolls(ps)) {
        const pr = p.getBoundingClientRect();
        if (r.right > pr.right + TOL || r.left < pr.left - TOL) {
          add('sticks-out-of-parent', 'high', el, `child ${Math.round(r.left)}..${Math.round(r.right)} parent ${Math.round(pr.left)}..${Math.round(pr.right)}`);
        }
      }
    }

    // Outside the viewport (not in a horizontal scroller)
    if ((r.left < -TOL || r.right > vw + TOL) && !inScroller(el)) {
      add('off-viewport', 'high', el, `${Math.round(r.left)}..${Math.round(r.right)} of ${vw}px`);
    }

    // Small text (SVG text is scaled by its screen transform)
    if (text) {
      let fs = parseFloat(cs.fontSize);
      if (el instanceof SVGElement && el.getScreenCTM) fs *= (el.getScreenCTM() || { a: 1 }).a;
      if (fs < MIN_TEXT) add('small-text', 'low', el, `${fs.toFixed(1)}px`);
    }

    // Small tap targets (inline links in running text are exempt)
    if (el.matches('button,[role=button],input:not([type=hidden]),select,textarea,summary,a[href]') && cs.display !== 'inline') {
      if (r.width < MIN_TARGET || r.height < MIN_TARGET) {
        add('small-target', 'low', el, `${Math.round(r.width)}x${Math.round(r.height)}px`);
      }
    }

    // Controls a click cannot reach: something is drawn over their centre (a stray scrim,
    // a stacked dialog, a sticky bar), or they let clicks pass through. Controls under
    // the one open dialog, or under an open menu or popover, are covered on purpose.
    if (el.matches(CONTROL) && !el.matches(':disabled,[aria-disabled=true]')) {
      const x = r.left + r.width / 2, y = r.top + r.height / 2;
      const behindDialog = dialogs.length === 1 && !dialogs[0].contains(el);
      if (cs.pointerEvents === 'none') {
        add('covered', 'high', el, 'pointer-events: none, clicks pass through');
      } else if (behindDialog) {
        // expected: a modal dialog blocks the page behind it
      } else if (x < 0 || x >= vw || y < 0 || y >= vh || !reachable(el, x, y)) {
        unchecked++;
      } else {
        const hit = document.elementFromPoint(x, y);
        const own = hit && (hit === el || el.contains(hit) || (hit.closest('label') && hit.closest('label').control === el));
        const underPopup = hit && popups.some((p) => p.contains(hit) && !p.contains(el));
        if (hit && !own && !underPopup) add('covered', 'high', el, `click at its centre lands on ${label(hit)}`);
      }
    }

    // Overlapping in-flow siblings
    const kids = [...el.children].slice(0, 50).filter((k) => {
      const kc = getComputedStyle(k), kr = k.getBoundingClientRect();
      return kc.display !== 'none' && kr.width && kr.height && !/absolute|fixed/.test(kc.position) && k.textContent.trim();
    });
    for (let i = 0; i < kids.length; i++) {
      const a = kids[i].getBoundingClientRect();
      for (let j = i + 1; j < kids.length; j++) {
        const b = kids[j].getBoundingClientRect();
        const ow = Math.min(a.right, b.right) - Math.max(a.left, b.left);
        const oh = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
        if (ow > 2 && oh > 2) add('overlap', 'high', kids[j], `overlaps ${label(kids[i])} by ${Math.round(ow)}x${Math.round(oh)}px`);
      }
    }
  }

  // Keep the deepest culprit: drop a box-overflow issue when a descendant is also flagged
  const kept = found.filter(
    (f) => !/^overflows-box/.test(f.type) || !found.some((g) => g !== f && f.node !== g.node && f.node.contains(g.node))
  );
  kept.sort((a, b) => (a.severity === b.severity ? 0 : a.severity === 'high' ? -1 : 1));
  return JSON.stringify({
    viewport: vw,
    scanned: all.length,
    total: kept.length,
    open_dialogs: dialogs.length,
    unchecked_controls: unchecked,
    issues: kept.slice(0, MAX_ISSUES).map(({ node, ...f }) => ({ ...f, el: label(node), text: (node.textContent || '').trim().slice(0, 40) })),
  });
})();
