// Runs inside the page: turns every <section> into a flat list of native objects (1 CSS px = 1 pt). Used by deck.py.
() => {
  const cv = document.createElement('canvas'); cv.width = cv.height = 1;
  const cx = cv.getContext('2d', { willReadFrequently: true }), warn = [];
  const color = (s, k = 1) => { if (!s || s === 'none' || s === 'transparent') return null; cx.clearRect(0, 0, 1, 1); cx.fillStyle = s; cx.fillRect(0, 0, 1, 1); const d = cx.getImageData(0, 0, 1, 1).data; const m = /[,/]\s*([\d.]+)\)$/.exec(s), a = (/^rgba|\//.test(s) && m ? +m[1] : 1) * k; if (a <= .003) return null; cx.fillStyle = s.replace(/^rgba\((.*),[^,]*\)$/, 'rgb($1)'); cx.fillRect(0, 0, 1, 1); const o = cx.getImageData(0, 0, 1, 1).data; return { hex: [...o].slice(0, 3).map(v => v.toString(16).padStart(2, '0')).join('').toUpperCase(), a: +a.toFixed(3) }; };
  const split = s => { const o = []; let d = 0, b = ''; for (const c of s) { if (c === '(') d++; if (c === ')') d--; if (c === ',' && !d) { o.push(b.trim()); b = ''; } else b += c; } o.push(b.trim()); return o; };
  const gradient = (s, k) => { // linear-gradient only
    const m = /^linear-gradient\((.*)\)$/s.exec(s); if (!m) { if (s && s !== 'none') warn.push('background-image not carried over: ' + s.slice(0, 60) + ' (use <img>, or a linear-gradient)'); return null; }
    const p = split(m[1]); let ang = 180;
    if (/deg$/.test(p[0])) ang = parseFloat(p.shift()); else if (/^to /.test(p[0])) ang = { 'to top': 0, 'to right': 90, 'to bottom': 180, 'to left': 270 }[p.shift()] ?? 135;
    const st = p.map((x, i) => { const q = /^(.*?)(?:\s+([\d.]+)%)?$/.exec(x); const c = color(q[1], k) || { ...(color(q[1].replace(/,\s*0\)$/, ', 1)')) || { hex: 'FFFFFF' }), a: 0 }; return { ...c, at: q[2] !== undefined ? +q[2] : 100 * i / (p.length - 1) }; });
    return { angle: (ang + 270) % 360, stops: st };
  };
  const paint = (st, k) => (st.backgroundImage !== 'none' && gradient(st.backgroundImage, k)) || color(st.backgroundColor, k);
  const probe = document.createElement('div'); probe.style.cssText = 'position:absolute;visibility:hidden;line-height:normal;white-space:nowrap;left:0;top:0'; probe.textContent = 'Hg'; document.body.append(probe);
  const memo = {}; const normal = (fam, size, wt, it) => memo[[fam, wt, it]] ??= (() => { probe.style.fontFamily = fam; probe.style.fontWeight = wt; probe.style.fontStyle = it; probe.style.fontSize = '200px'; return probe.getBoundingClientRect().height / 200; })();
  const face = f => split(f)[0].replace(/["']/g, '');
  const up = (e, sec, f) => { for (let n = e; n && n !== sec.parentNode; n = n.parentElement) f(n); };
  const alphaOf = (e, sec) => { let a = 1; up(e, sec, n => a *= +getComputedStyle(n).opacity); return a; };
  const turnOf = (e, sec) => { let r = 0; up(e, sec, n => { const s = getComputedStyle(n); if (s.transform !== 'none') { const m = new DOMMatrix(s.transform); r += Math.atan2(m.b, m.a) * 180 / Math.PI; } if (s.rotate && s.rotate !== 'none') r += parseFloat(s.rotate); }); return +r.toFixed(3); };
  // ---- vector paths -> absolute M L C Z
  const cubics = d => {
    const out = [], tk = d.match(/[a-zA-Z]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?/g) || []; let i = 0, c = '', x = 0, y = 0, sx = 0, sy = 0, px = 0, py = 0, last = '';
    const n = () => +tk[i++], L = (a, b) => { out.push(['L', a, b]); x = a; y = b; }, C = (...p) => { out.push(['C', ...p]); px = p[2]; py = p[3]; x = p[4]; y = p[5]; };
    const flag = () => { const t = tk[i]; if (t.length > 1 && /^[01]/.test(t)) { tk[i] = t.slice(1); return +t[0]; } return +tk[i++]; };
    while (i < tk.length) {
      if (/[a-zA-Z]/.test(tk[i])) c = tk[i++]; const r = c === c.toLowerCase(), C_ = c.toUpperCase(), ox = r ? x : 0, oy = r ? y : 0;
      if (C_ === 'M') { x = ox + n(); y = oy + n(); sx = x; sy = y; out.push(['M', x, y]); c = r ? 'l' : 'L'; }
      else if (C_ === 'L') L(ox + n(), oy + n()); else if (C_ === 'H') L(ox + n(), y); else if (C_ === 'V') L(x, oy + n());
      else if (C_ === 'C') C(ox + n(), oy + n(), ox + n(), oy + n(), ox + n(), oy + n());
      else if (C_ === 'S') { const a = /[CS]/.test(last) ? 2 * x - px : x, b = /[CS]/.test(last) ? 2 * y - py : y; C(a, b, ox + n(), oy + n(), ox + n(), oy + n()); }
      else if (C_ === 'Q' || C_ === 'T') { let a, b; if (C_ === 'Q') { a = ox + n(); b = oy + n(); } else { a = /[QT]/.test(last) ? 2 * x - px : x; b = /[QT]/.test(last) ? 2 * y - py : y; } const X = ox + n(), Y = oy + n(); C(x + 2 / 3 * (a - x), y + 2 / 3 * (b - y), X + 2 / 3 * (a - X), Y + 2 / 3 * (b - Y), X, Y); px = a; py = b; }
      else if (C_ === 'A') {
        let rx = Math.abs(n()), ry = Math.abs(n()); const ph = n() * Math.PI / 180, fa = flag(), fs = flag(), X = ox + n(), Y = oy + n(), co = Math.cos(ph), si = Math.sin(ph);
        if (!rx || !ry) { L(X, Y); } else {
          const dx = (x - X) / 2, dy = (y - Y) / 2, x1 = co * dx + si * dy, y1 = -si * dx + co * dy, l = x1 * x1 / rx / rx + y1 * y1 / ry / ry; if (l > 1) { rx *= Math.sqrt(l); ry *= Math.sqrt(l); }
          const q = Math.sqrt(Math.max(0, (rx * rx * ry * ry - rx * rx * y1 * y1 - ry * ry * x1 * x1) / (rx * rx * y1 * y1 + ry * ry * x1 * x1))) * (fa === fs ? -1 : 1), cx1 = q * rx * y1 / ry, cy1 = -q * ry * x1 / rx;
          const mx = co * cx1 - si * cy1 + (x + X) / 2, my = si * cx1 + co * cy1 + (y + Y) / 2, t0 = Math.atan2((y1 - cy1) / ry, (x1 - cx1) / rx); let dt = Math.atan2((-y1 - cy1) / ry, (-x1 - cx1) / rx) - t0; if (fs && dt < 0) dt += 2 * Math.PI; if (!fs && dt > 0) dt -= 2 * Math.PI;
          const k = Math.ceil(Math.abs(dt) / (Math.PI / 2) - 1e-6), s = dt / k, h = 4 / 3 * Math.tan(s / 4), P = (u, v) => [mx + co * rx * u - si * ry * v, my + si * rx * u + co * ry * v];
          for (let j = 0; j < k; j++) { const a = t0 + j * s, b = a + s; C(...P(Math.cos(a) - h * Math.sin(a), Math.sin(a) + h * Math.cos(a)), ...P(Math.cos(b) + h * Math.sin(b), Math.sin(b) - h * Math.cos(b)), ...(j === k - 1 ? [X, Y] : P(Math.cos(b), Math.sin(b)))); }
        }
      } else if (C_ === 'Z') { out.push(['Z']); x = sx; y = sy; } else { warn.push('path command ' + c); break; }
      last = C_;
    }
    return out;
  };
  const shapePath = e => {
    const v = k => e[k].baseVal.value, t = e.tagName.toLowerCase();
    if (t === 'path') return cubics(e.getAttribute('d') || '');
    if (t === 'line') return [['M', v('x1'), v('y1')], ['L', v('x2'), v('y2')]];
    if (t === 'polyline' || t === 'polygon') { const p = [...e.points].map((q, i) => [i ? 'L' : 'M', q.x, q.y]); if (t === 'polygon') p.push(['Z']); return p; }
    if (t === 'rect') { const [x, y, w, h] = ['x', 'y', 'width', 'height'].map(v), r = Math.min(v('rx') || v('ry'), w / 2, h / 2); return cubics(r ? `M${x + r} ${y}H${x + w - r}A${r} ${r} 0 0 1 ${x + w} ${y + r}V${y + h - r}A${r} ${r} 0 0 1 ${x + w - r} ${y + h}H${x + r}A${r} ${r} 0 0 1 ${x} ${y + h - r}V${y + r}A${r} ${r} 0 0 1 ${x + r} ${y}Z` : `M${x} ${y}H${x + w}V${y + h}H${x}Z`); }
    const cX = v('cx'), cY = v('cy'), a = t === 'circle' ? v('r') : v('rx'), b = t === 'circle' ? v('r') : v('ry'); return cubics(`M${cX - a} ${cY}A${a} ${b} 0 0 1 ${cX + a} ${cY}A${a} ${b} 0 0 1 ${cX - a} ${cY}Z`);
  };
  const svgPaint = (e, prop, k) => { const s = getComputedStyle(e), v = s[prop], u = /url\(["']?#([^"')]+)/.exec(v), o = k * +s[prop + 'Opacity']; if (!u) return color(v, o); const g = document.getElementById(u[1]); if (!g || g.tagName !== 'linearGradient') { warn.push('svg fill not carried over: ' + v); return null; } const q = ['x1', 'y1', 'x2', 'y2'].map(n => g[n].baseVal.value); return { angle: (Math.atan2(q[3] - q[1], q[2] - q[0]) * 180 / Math.PI + 360) % 360, stops: [...g.children].map(c => { const z = getComputedStyle(c), w = color(z.stopColor); return { hex: w ? w.hex : 'FFFFFF', a: +((w ? w.a : 0) * +z.stopOpacity * o).toFixed(3), at: c.offset.baseVal * 100 }; }) }; };

  const slides = [];
  for (const sec of document.querySelectorAll('section')) {
    const O = sec.getBoundingClientRect(), items = [], base = getComputedStyle(sec);
    const box = e => { const r = e.getBoundingClientRect(), w = e.offsetWidth ?? r.width, h = e.offsetHeight ?? r.height; return { x: (r.left + r.right) / 2 - w / 2 - O.left, y: (r.top + r.bottom) / 2 - h / 2 - O.top, w, h }; };
    const tag = e => { const m = e.closest('[data-morph]'), b = e.closest('[data-build]'), f = e.closest('[data-fixed]'); return { name: m ? '!!' + m.dataset.morph : e.dataset.name || e.getAttribute('aria-label') || '', build: b ? +b.dataset.build || 1 : 0, fixed: !!f, ph: e.dataset.ph || '' }; };
    const inline = n => n.nodeType === 3 || (n.nodeType === 1 && (n.tagName === 'BR' || getComputedStyle(n).display === 'inline'));
    const runsOf = (e, k) => { // one paragraph
      const out = []; const walk = n => { if (n.nodeType === 3) { const p = n.parentElement, s = getComputedStyle(p); let t = n.data.replace(/[ \t\r\n\f]+/g, ' '); if (s.textTransform === 'uppercase') t = t.toUpperCase(); if (s.textTransform === 'lowercase') t = t.toLowerCase(); if (t) out.push({ t, font: face(s.fontFamily), size: parseFloat(s.fontSize), b: +s.fontWeight >= 600, i: s.fontStyle === 'italic', sp: s.letterSpacing === 'normal' ? 0 : parseFloat(s.letterSpacing), c: color(s.color, k), u: s.textDecorationLine.includes('underline'), href: p.closest('a')?.getAttribute('href') || '', num: !!p.closest('[data-num]'), base: s.verticalAlign === 'super' ? 30000 : s.verticalAlign === 'sub' ? -25000 : 0, n: normal(s.fontFamily, 0, s.fontWeight, s.fontStyle) }); } else if (n.tagName === 'BR') out.push({ br: 1 }); else if (n.nodeType === 1) n.childNodes.forEach(walk); }; e.childNodes.forEach(walk);
      const trim = []; for (const r of out) { const p = trim.at(-1); if (r.t && (!p || p.br || / $/.test(p.t || ''))) r.t = r.t.replace(/^ /, ''); if (r.br && p?.t) p.t = p.t.replace(/ $/, ''); if (r.br || r.t) trim.push(r); } if (trim.at(-1)?.t) trim.at(-1).t = trim.at(-1).t.replace(/ $/, ''); return trim.filter(r => r.br || r.t);
    };
    const lineTop = e => { const g = document.createRange(); g.selectNodeContents(e); return [...g.getClientRects()].filter(r => r.width > .5); };
    const text = (e, paras, k, turn) => {
      const st = getComputedStyle(e), P = []; let h = 0;
      paras.forEach((p, i) => { const s = getComputedStyle(p), r = runsOf(p, k); if (!r.length) return; const big = r.filter(q => q.t).sort((a, b) => b.size * b.n - a.size * a.n)[0], N = big.size * big.n, lh = s.lineHeight === 'normal' ? N : parseFloat(s.lineHeight); P.push({ runs: r, align: { center: 'ctr', right: 'r', end: 'r', justify: 'just' }[s.textAlign] || 'l', pct: lh / N, lh, N, before: P.length ? Math.max(parseFloat(s.marginTop), parseFloat(getComputedStyle(paras[i - 1]).marginBottom)) : 0, bullet: s.display === 'list-item' && s.listStyleType !== 'none', indent: parseFloat(s.paddingLeft) }); });
      if (!P.length) return null;
      const B = box(e), pad = ['Left', 'Right', 'Top', 'Bottom'].map(d => parseFloat(st['padding' + d]) + parseFloat(st['border' + d + 'Width'])), F = P[0];
      let top; if (turn) top = B.y + pad[2]; else { const q = lineTop(paras[0]); const f = q[0]; top = f.top + f.height / 2 - F.lh / 2 - O.top; const line1 = q.filter(r => Math.abs((r.top + r.bottom) / 2 - (f.top + f.bottom) / 2) < F.lh * .4); const tall = line1.sort((a, b) => b.height - a.height)[0]; if (tall !== f) top = tall.top + tall.height / 2 - F.lh / 2 - O.top; }
      const all = lineTop(e), lines = Math.round(P.reduce((a, p) => a, 0)) || new Set(all.map(r => Math.round(r.bottom / 4))).size;
      let bottom = turn ? B.y + B.h - pad[3] : Math.max(...all.map(r => r.bottom)) - O.top;
      // a line that only just fits (or a word that only just does not) would break elsewhere in PowerPoint: put the edge halfway between
      let W = B.w - pad[0] - pad[1], X = B.x + pad[0];
      if (!turn && st.whiteSpace !== 'nowrap' && all.length > 1) {
        const sig = () => lineTop(e).map(r => Math.round(r.width)).join(), was = e.style.width, s0 = sig(), full = parseFloat(st.width), fits = v => { e.style.width = v + 'px'; const ok = sig() === s0; e.style.width = was; return ok; };
        const edge = (good, bad) => { if (fits(bad)) return bad; for (let i = 0; i < 6; i++) { const m = (good + bad) / 2; if (fits(m)) good = m; else bad = m; } return good; };
        const lo = edge(full, full * .94), hi = edge(full, full * 1.06), by = (lo + hi) / 2 - full; if (Math.abs(by) > .5) { W += by; X -= { ctr: by / 2, r: by }[F.align] || 0; }
      }
      return { paras: P, x: X, y: top + Math.abs(F.N - F.lh) / 2, w: W, h: Math.max(bottom - top, F.lh), single: P.length === 1 && !F.runs.some(r => r.br) && (turn ? B.h - pad[2] - pad[3] < F.lh * 1.6 : bottom - top < F.lh * 1.6), nowrap: st.whiteSpace === 'nowrap', anchor: e.dataset.anchor || 't' };
    };
    const visit = e => {
      if (e.nodeType !== 1 || e.matches('aside,script,style,template')) return;
      const st = getComputedStyle(e); if (st.display === 'none' || st.visibility === 'hidden') return;
      const k = alphaOf(e, sec), turn = turnOf(e, sec), B = box(e), T = tag(e), tg = e.tagName.toLowerCase();
      if (e.dataset.chart !== undefined) { items.push({ kind: 'chart', ...T, ...B, spec: JSON.parse((e.querySelector('script') || e).textContent), alt: e.getAttribute('aria-label') || '' }); return; }
      if (tg === 'img') {
        const nw = e.naturalWidth, nh = e.naturalHeight; if (!nw) { warn.push('image not found: ' + e.getAttribute('src')); return; }
        let crop = [0, 0, 0, 0]; const pos = st.objectPosition.split(' ').map(v => parseFloat(v) / 100);
        if (st.objectFit === 'cover') { const s = Math.max(B.w / nw, B.h / nh), ex = 1 - B.w / s / nw, ey = 1 - B.h / s / nh; crop = [ex * pos[0], ey * pos[1], ex * (1 - pos[0]), ey * (1 - pos[1])]; }
        else if (st.objectFit === 'contain') { const s = Math.min(B.w / nw, B.h / nh); B.x += (B.w - nw * s) * pos[0]; B.y += (B.h - nh * s) * pos[1]; B.w = nw * s; B.h = nh * s; }
        let clip = null, round = 0; const m = /^polygon\((.*)\)$/.exec(st.clipPath), pt = /^path\((?:\w+,\s*)?["'](.*)["']\)$/.exec(st.clipPath);
        if (m) clip = split(m[1].replace(/^(evenodd|nonzero),/, '')).map((q, i) => { const [a, b] = q.split(' ').map((v, j) => /%$/.test(v) ? parseFloat(v) / 100 * (j ? B.h : B.w) : parseFloat(v)); return [i ? 'L' : 'M', a, b]; }).concat([['Z']]); else if (pt) clip = cubics(pt[1]); else if (st.clipPath !== 'none') warn.push('clip-path not carried over: ' + st.clipPath.slice(0, 40));
        if (parseFloat(st.borderTopLeftRadius)) round = /%/.test(st.borderTopLeftRadius) ? parseFloat(st.borderTopLeftRadius) / 100 : Math.min(.5, parseFloat(st.borderTopLeftRadius) / Math.min(B.w, B.h));
        items.push({ kind: 'pic', ...T, ...B, turn, src: e.currentSrc || e.src, crop, clip, round, a: k, alt: e.alt, flip: /matrix\(-1/.test(st.transform) }); return;
      }
      if (tg === 'svg') {
        const kids = []; for (const s of e.querySelectorAll('path,line,polyline,polygon,rect,circle,ellipse,text')) {
          const z = getComputedStyle(s); if (s.closest('defs,marker,clipPath') || z.display === 'none') continue; const m = s.getScreenCTM(), sc = Math.hypot(m.a, m.b), a = alphaOf(s, sec), nm = { name: s.dataset.name || '', build: s.closest('[data-build]') ? +s.closest('[data-build]').dataset.build : 0, morph: s.dataset.morph || '' };
          if (s.tagName === 'text') { const N = normal(z.fontFamily, 0, z.fontWeight, z.fontStyle), size = parseFloat(z.fontSize) * sc, r = s.getBoundingClientRect(), t = Math.atan2(m.b, m.a) * 180 / Math.PI, bb = s.getBBox(), w = bb.width * sc, h = size * N; const p = new DOMPoint(bb.x + bb.width / 2, bb.y + bb.height / 2).matrixTransform(m); kids.push({ kind: 'text', ...nm, turn: +t.toFixed(2), x: p.x - w / 2 - O.left, y: p.y - h / 2 - O.top, w, h, single: true, nowrap: true, anchor: 't', paras: [{ runs: [{ t: s.textContent.trim(), font: face(z.fontFamily), size, b: +z.fontWeight >= 600, i: z.fontStyle === 'italic', sp: z.letterSpacing === 'normal' ? 0 : parseFloat(z.letterSpacing) * sc, c: color(z.fill, a), n: N }], align: { middle: 'ctr', end: 'r' }[z.textAnchor] || 'l', pct: 1, lh: h, N: h, before: 0 }] }); continue; }
          const path = shapePath(s).map(q => { const o = [q[0]]; for (let i = 1; i < q.length; i += 2) o.push(m.a * q[i] + m.c * q[i + 1] + m.e - O.left, m.b * q[i] + m.d * q[i + 1] + m.f - O.top); return o; });
          kids.push({ kind: 'path', ...nm, path, prst: ['circle', 'ellipse'].includes(s.tagName) && !m.b ? 'ellipse' : s.tagName === 'rect' && !m.b && !s.rx.baseVal.value ? 'rect' : '', fill: s.tagName === 'line' ? null : svgPaint(s, 'fill', a), line: svgPaint(s, 'stroke', a), lw: parseFloat(z.strokeWidth) * sc, cap: z.strokeLinecap, join: z.strokeLinejoin, dash: z.strokeDasharray === 'none' ? null : z.strokeDasharray.split(/[ ,]+/).map(v => parseFloat(v) * sc), head: z.markerStart !== 'none', tail: z.markerEnd !== 'none' });
        }
        if (kids.length === 1) { Object.assign(kids[0], { name: kids[0].morph ? '!!' + kids[0].morph : kids[0].name || T.name, build: kids[0].build || T.build, fixed: T.fixed, alt: e.getAttribute('aria-label') || '' }); items.push(kids[0]); }
        else if (kids.length) { const split_ = kids.some(q => q.build || q.morph); if (split_) kids.forEach(q => items.push({ ...q, name: q.morph ? '!!' + q.morph : q.name, build: q.build || T.build, fixed: T.fixed, alt: '' })); else items.push({ kind: 'group', ...T, kids, alt: e.getAttribute('aria-label') || '' }); } return;
      }
      if (tg === 'table') {
        const rows = [...e.rows].map(r => ({ h: r.getBoundingClientRect().height, cells: [...r.cells].map(c => { const z = getComputedStyle(c); return { runs: runsOf(c, k), align: { center: 'ctr', right: 'r', end: 'r' }[z.textAlign] || 'l', fill: paint(z, k), va: { top: 't', bottom: 'b' }[z.verticalAlign] || 'ctr', pad: ['Left', 'Right', 'Top', 'Bottom'].map(d => parseFloat(z['padding' + d])), top: [parseFloat(z.borderTopWidth), color(z.borderTopColor)], bottom: [parseFloat(z.borderBottomWidth), color(z.borderBottomColor)] }; }) }));
        items.push({ kind: 'table', ...T, ...B, cols: [...e.rows[0].cells].map(c => c.getBoundingClientRect().width), rows, alt: e.getAttribute('aria-label') || '' }); return;
      }
      // a box: fill, border, or one-sided rules
      const fill = e === sec ? null : paint(st, k), bw = ['Top', 'Right', 'Bottom', 'Left'].map(d => st[`border${d}Style`] === 'none' ? 0 : parseFloat(st[`border${d}Width`])), even = bw[0] && bw.every(v => v === bw[0]);
      const kids = [...e.childNodes].filter(n => n.nodeType !== 8 && !(n.nodeType === 3 && !n.data.trim())), leaf = kids.length && kids.every(inline), merged = e.dataset.text !== undefined;
      const words = e === sec ? null : leaf ? text(e, [e], k, turn) : merged ? text(e, [...e.children], k, turn) : null;
      let shape = null;
      if (fill || even) { const rad = st.borderTopLeftRadius, r = /%/.test(rad) ? parseFloat(rad) / 100 : Math.min(.5, parseFloat(rad) / Math.min(B.w, B.h)); shape = { kind: 'box', ...T, ...B, turn, fill, line: even ? color(st.borderTopColor, k) : null, lw: bw[0], dash: st.borderTopStyle === 'dashed' ? [4, 3] : null, round: r, oval: /%/.test(rad) && r >= .5 }; const c = /^polygon\((.*)\)$/.exec(st.clipPath); if (c) { shape.kind = 'path'; shape.path = split(c[1]).map((q, i) => { const [a, b] = q.split(' ').map((v, j) => /%$/.test(v) ? parseFloat(v) / 100 * (j ? B.h : B.w) : parseFloat(v)); return [i ? 'L' : 'M', B.x + a, B.y + b]; }).concat([['Z']]); } }
      const isTitle = !T.ph && /^h[12]$/.test(tg) && !items.some(q => q.ph === 'title'); if (isTitle) T.ph = 'title'; if (e.dataset.num !== undefined) T.ph = 'sldNum';
      if (words && shape && shape.kind === 'box' && !T.ph) items.push({ ...shape, words, name: T.name }); else { if (shape) items.push({ ...shape, ph: '' }); if (words) items.push({ kind: 'text', ...T, turn, ...words }); }
      if (!even && e !== sec) bw.forEach((v, i) => { if (!v) return; const c = color(st[`border${['Top', 'Right', 'Bottom', 'Left'][i]}Color`], k), y = i === 2 ? B.y + B.h - v / 2 : B.y + v / 2, x = i === 1 ? B.x + B.w - v / 2 : B.x + v / 2; if (c) items.push({ kind: 'path', ...T, ph: '', name: '', path: i % 2 ? [['M', x, B.y], ['L', x, B.y + B.h]] : [['M', B.x, y], ['L', B.x + B.w, y]], line: c, lw: v, cap: 'butt' }); });
      if (!leaf && !merged) { if (kids.some(n => n.nodeType === 3)) warn.push('loose text beside blocks, wrap it: ' + kids.find(n => n.nodeType === 3).data.trim().slice(0, 40)); kids.filter(n => n.nodeType === 1).forEach(visit); }
    };
    visit(sec);
    slides.push({ layout: sec.dataset.layout || '', bg: paint(base, 1), move: sec.dataset.transition || '', notes: [...sec.querySelectorAll(':scope > aside')].map(a => a.innerText !== undefined ? a.textContent.replace(/[ \t]*\n\s*\n[ \t]*/g, '\x01').replace(/\s+/g, ' ').replace(/ ?\x01 ?/g, '\n').trim() : '').join('\n'), items });
  }
  const css = getComputedStyle(document.documentElement), theme = {}; for (const n of ['dk1', 'lt1', 'dk2', 'lt2', 'accent1', 'accent2', 'accent3', 'accent4', 'accent5', 'accent6']) { const v = css.getPropertyValue('--' + n).trim(); if (v) theme[n] = color(v).hex; }
  const faces = []; for (const sh of document.styleSheets) for (const r of sh.cssRules) if (r instanceof CSSFontFaceRule) { const u = /url\(["']?([^"')]+)/.exec(r.style.getPropertyValue('src')); if (u) faces.push({ family: face(r.style.getPropertyValue('font-family')), url: new URL(u[1], sh.href || document.baseURI).href, bold: parseInt(r.style.getPropertyValue('font-weight') || 400) >= 600, italic: r.style.getPropertyValue('font-style') === 'italic' }); }
  return { title: document.title, lang: document.documentElement.lang || 'pt-BR', theme, major: face(css.getPropertyValue('--major') || 'Georgia'), minor: face(css.getPropertyValue('--minor') || 'Calibri'), faces, slides, warn };
}
