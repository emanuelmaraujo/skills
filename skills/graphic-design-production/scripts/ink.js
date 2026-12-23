/* Printmaking for canvas and SVG artwork: shade made of grain, inks that overprint, halftone, cut edges, paper.
   Everything is seeded, so the same page draws the same print. No dependencies; copy it beside the piece.

   const I = Ink(canvas.getContext('2d'));
   I.fill(path, '#e4573d', [shade, x, y, angle, length, breadth, alpha])   dense grain where the arrow starts, none where it ends
   I.plate('#ff5a36', draw, {dx: 3, dy: -2, mode: 'multiply'})             one ink of a riso or silkscreen, slightly out of register
   I.halftone(path, '#111', {cell: 14, angle: .4, from: [x, y], to: [x, y]}) dots growing from `from` to `to`
   I.rough(points, {amp: 3, seed: 1})   a closed outline cut by hand     I.curve(points, closed)   a smooth one
   I.paper(.12)                         last: tooth of the paper over everything
   Cut paper, in SVG: put Ink.cut() in <defs>, then one <g filter="url(#sheet)" fill="..."> per layer (small bits: #scrap).
   Ink.tube([[x, y, halfWidth], ...])   polygon points for a limb, tail, stem or finger of changing width.
   Rotate the points, never the <g>: the light and the shadow must keep one direction.                              */
function Ink(g) {
  const TAU = Math.PI * 2, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const hash = (n, s = 0) => { const x = Math.sin(n * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x); };
  const random = seed => () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const path = p => p instanceof Path2D ? p : new Path2D(p);
  const sheet = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
  const tiles = {};
  const grain = color => {
    if (tiles[color]) return tiles[color];
    const n = 480, c = sheet(n, n), x = c.getContext('2d'), r = random(9871); x.fillStyle = color;
    for (let i = 0; i < 68000; i++) { const k = 1 - r() ** .4, d = .8 + r() * 1.5; x.globalAlpha = .35 + .65 * r(); x.fillRect(k * n, r() * n, d, d); }
    return tiles[color] = c;
  };
  const api = {
    hash, random, path, grain,
    rect: (x, y, w, h) => { const p = new Path2D(); p.rect(x, y, w, h); return p; },
    oval: (x, y, a, b = a, r = 0) => { const p = new Path2D(); p.ellipse(x, y, a, b, r, 0, TAU); return p; },
    curve(pts, closed = true, k = .9) {
      const n = pts.length, at = i => closed ? pts[(i + n) % n] : pts[clamp(i, 0, n - 1)]; let s = `M${pts[0].join(' ')}`;
      for (let i = 0; i < (closed ? n : n - 1); i++) { const [a, b, c, d] = [at(i - 1), at(i), at(i + 1), at(i + 2)], q = k / 6;
        s += `C${b[0] + (c[0] - a[0]) * q} ${b[1] + (c[1] - a[1]) * q} ${c[0] - (d[0] - b[0]) * q} ${c[1] - (d[1] - b[1]) * q} ${c.join(' ')}`; }
      return s + (closed ? 'Z' : '');
    },
    rough(pts, { amp = 3, gap = 26, seed = 1 } = {}) {
      const out = []; pts.forEach((p, i) => { const q = pts[(i + 1) % pts.length], d = Math.hypot(q[0] - p[0], q[1] - p[1]), m = Math.max(1, Math.round(d / gap));
        for (let k = 0; k < m; k++) { const u = k / m, e = (hash(i * 57 + k, seed) - .5) * 2 * amp; out.push([p[0] + (q[0] - p[0]) * u - (q[1] - p[1]) / d * e, p[1] + (q[1] - p[1]) * u + (q[0] - p[0]) / d * e]); } });
      return 'M' + out.map(p => p.join(' ')).join('L') + 'Z';
    },
    fill(p, color, ...shades) {
      p = path(p); if (color) { g.fillStyle = color; g.fill(p); }
      for (const [c, cx, cy, a, len, br, al = 1] of shades) {
        g.save(); g.clip(p); g.translate(cx, cy); g.rotate(a); g.globalAlpha *= al;
        const n = Math.max(1, Math.round(br / Math.max(len, 1)));            /* repeat across, so long edges do not stretch the grain */
        for (let i = 0; i < n; i++) g.drawImage(grain(c), 0, -br / 2 + i * br / n, len, br / n + 1); g.restore();
      }
    },
    stroke(p, color, w) { g.strokeStyle = color; g.lineWidth = w; g.lineCap = g.lineJoin = 'round'; g.stroke(path(p)); },
    plate(color, draw, { dx = 0, dy = 0, mode = 'multiply', wear = .10, seed = 3 } = {}) {
      const c = sheet(g.canvas.width, g.canvas.height), x = c.getContext('2d'); x.setTransform(g.getTransform()); x.fillStyle = x.strokeStyle = '#000'; draw(x, Ink(x));
      x.setTransform(1, 0, 0, 1, 0, 0); x.globalCompositeOperation = 'destination-out'; const r = random(seed * 7919), k = c.width * c.height / 60 * wear * 10;
      for (let i = 0; i < k; i++) { x.globalAlpha = .25 + .6 * r(); const d = .7 + 1.8 * r() ** 3; x.fillRect(r() * c.width, r() * c.height, d, d); }
      x.globalAlpha = 1; x.globalCompositeOperation = 'source-in'; x.fillStyle = color; x.fillRect(0, 0, c.width, c.height);
      g.save(); g.setTransform(1, 0, 0, 1, dx, dy); g.globalCompositeOperation = mode; g.drawImage(c, 0, 0); g.restore();
    },
    halftone(p, color, { cell = 14, angle = .4, from, to, max = 1, box = [0, 0, g.canvas.width, g.canvas.height] } = {}) {
      g.save(); g.clip(path(p)); g.fillStyle = color; const [x, y, w, h] = box, cx = x + w / 2, cy = y + h / 2, R = Math.hypot(w, h) / 2, s = Math.sin(angle), k = Math.cos(angle), dx = to[0] - from[0], dy = to[1] - from[1], L = dx * dx + dy * dy;
      for (let a = -R; a < R; a += cell) for (let b = -R; b < R; b += cell) { const px = cx + a * k - b * s, py = cy + a * s + b * k, u = clamp(((px - from[0]) * dx + (py - from[1]) * dy) / L) * max;
        if (u > .02 && px > x - cell && px < x + w + cell && py > y - cell && py < y + h + cell) { g.beginPath(); g.arc(px, py, cell * .72 * Math.sqrt(u), 0, TAU); g.fill(); } }
      g.restore();
    },
    paper(alpha = .12, mode = 'overlay') {
      const n = 512, c = sheet(n, n), x = c.getContext('2d'), im = x.createImageData(n, n), r = random(77);
      for (let i = 0; i < im.data.length; i += 4) { const v = r(); im.data[i] = im.data[i + 1] = im.data[i + 2] = v > .5 ? 255 : 0; im.data[i + 3] = Math.abs(v - .5) * 510 * alpha; }
      x.putImageData(im, 0, 0); g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = mode; g.fillStyle = g.createPattern(c, 'repeat'); g.fillRect(0, 0, g.canvas.width, g.canvas.height); g.restore();
    },
  };
  return api;
}
Ink.tube = (axis, n = 14) => {
  const c = [], at = i => axis[Math.min(axis.length - 1, Math.max(0, i))], L = [], R = [];
  for (let i = 0; i < axis.length - 1; i++) for (let k = 0; k < n; k++) { const t = k / n, [a, b, d, e] = [at(i - 1), at(i), at(i + 1), at(i + 2)];
    c.push([0, 1, 2].map(j => .5 * (2 * b[j] + (d[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * d[j] - e[j]) * t * t + (3 * b[j] - a[j] - 3 * d[j] + e[j]) * t ** 3))); }
  c.push(at(axis.length));
  c.forEach((q, i) => { const a = c[Math.max(0, i - 1)], b = c[Math.min(c.length - 1, i + 1)], t = Math.atan2(b[1] - a[1], b[0] - a[0]), w = Math.max(.5, q[2]), u = Math.sin(t) * w, v = Math.cos(t) * w;
    L.push([q[0] - u, q[1] + v]); R.unshift([q[0] + u, q[1] - v]); });
  return [...L, ...R].map(p => p.map(v => v.toFixed(1)).join()).join(' ');
};
Ink.cut = (shadow = '#0b1030') => `<filter id="sheet" x="-30%" y="-30%" width="160%" height="160%"><feTurbulence type="fractalNoise" baseFrequency=".035 .05" numOctaves="4" seed="4" result="n"/><feDiffuseLighting in="n" surfaceScale="1.5" diffuseConstant="1.02" lighting-color="#fff" result="l"><feDistantLight azimuth="225" elevation="62"/></feDiffuseLighting><feComposite in="SourceGraphic" in2="l" operator="arithmetic" k1="1.1" k2=".02"/><feComposite in2="SourceAlpha" operator="in" result="p"/><feDropShadow in="p" dx="7" dy="11" stdDeviation="8" flood-color="${shadow}" flood-opacity=".42"/></filter><filter id="scrap" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="1.5" dy="3" stdDeviation="1.6" flood-color="${shadow}" flood-opacity=".4"/></filter>`;
