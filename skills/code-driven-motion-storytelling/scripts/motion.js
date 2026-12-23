/* Small deterministic animation kit: every function is a pure function of time, so any frame can be drawn alone.
   Load with <script src="motion.js"></script>; copy it beside the scene when you deliver. No dependencies.

   M.define({width, height, fps, seconds, draw(t), events}) registers window.film for film.py and gives a scrubber in a browser. */
const M = (() => {
  const TAU = Math.PI * 2, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, u) => a + (b - a) * u;
  const mix = (a, b, u) => typeof a === 'number' ? lerp(a, b, u) : Array.isArray(a) ? a.map((v, i) => mix(v, b[i], u))
    : typeof a === 'object' ? Object.fromEntries(Object.keys(a).map(k => [k, mix(a[k], b[k], u)])) : u < .5 ? a : b;
  const ease = {
    linear: u => u, in: u => u ** 3, out: u => 1 - (1 - u) ** 3, inOut: u => u < .5 ? 4 * u ** 3 : 1 - (2 - 2 * u) ** 3 / 2,
    outHard: u => u >= 1 ? 1 : 1 - 2 ** (-10 * u), inHard: u => u <= 0 ? 0 : 2 ** (10 * u - 10), hold: u => u < 1 ? 0 : 1,
    /* pulls back before leaving, passes the mark before settling */
    anticipate: u => u * u * (2.7 * u - 1.7), overshoot: u => 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2,
  };
  /* u from 0 to 1 between two instants */
  const ramp = (t, a, b, e = 'inOut') => (typeof e === 'function' ? e : ease[e])(clamp((t - a) / (b - a || 1e-9)));
  /* keys: [[time, value, easeIntoThisKey], ...]; a value may be a number, an array or an object of numbers: a pose */
  const track = (keys, t) => {
    if (t <= keys[0][0]) return keys[0][1];
    for (let i = 1; i < keys.length; i++) if (t < keys[i][0]) return mix(keys[i - 1][1], keys[i][1], ramp(t, keys[i - 1][0], keys[i][0], keys[i][2] || 'inOut'));
    return keys[keys.length - 1][1];
  };
  /* closed-form damped spring: 0 at the start, settles on 1. freq in Hz, damp below 1 rings */
  const spring = (t, freq = 2.2, damp = .45) => {
    if (t <= 0) return 0;
    const w = TAU * freq, wd = w * Math.sqrt(Math.max(1e-6, 1 - damp * damp));
    return 1 - Math.exp(-damp * w * t) * (Math.cos(wd * t) + damp * w / wd * Math.sin(wd * t));
  };
  /* what a loose part does after its parent moved: samples the parent's past. signal(t) -> number */
  const drag = (signal, t, delay = .08, swing = 1.4) => {
    let sum = 0, tot = 0;
    for (let k = 0; k < 16; k++) { const w = Math.exp(-k / 5) * Math.cos(k / 16 * Math.PI * swing); sum += signal(t - delay - k * .03) * w; tot += w; }
    return sum / tot;
  };
  const stepped = (t, perSecond = 12) => Math.floor(t * perSecond + 1e-6) / perSecond;   /* draw on twos */
  const hash = (n, s = 0) => { const x = Math.sin(n * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x); };
  const noise = (x, s = 0) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return lerp(hash(i, s), hash(i + 1, s), u) * 2 - 1; };
  const arc = (a, b, u, lift) => [lerp(a[0], b[0], u), lerp(a[1], b[1], u) - lift * 4 * u * (1 - u)];
  /* two-bone limb: where the knee or elbow goes. bend +1 or -1 picks the side. A target out of reach is pulled in, never snapped */
  const limb = (root, end, l1, l2, bend = 1) => {
    let dx = end[0] - root[0], dy = end[1] - root[1], d = Math.hypot(dx, dy) || 1e-6;
    const r = Math.min(d, (l1 + l2) * .9995); dx *= r / d; dy *= r / d; d = r;
    const base = Math.atan2(dy, dx), a = Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1));
    return { joint: [root[0] + Math.cos(base + a * bend) * l1, root[1] + Math.sin(base + a * bend) * l1], end: [root[0] + dx, root[1] + dy] };
  };
  /* one foot of a walk. phase in cycles; stride = ground covered per cycle; duty = share of the cycle on the ground
     (.6 walk, .5 brisk, under .5 there is flight). The planted foot travels at exactly the speed of the ground, so it cannot slide:
     scroll the world by phase * stride. Returns x, y (up is negative) and the foot's angle in radians (toe up is negative). */
  const step = (phase, { stride = 200, duty = .6, lift = 40 } = {}) => {
    const p = ((phase % 1) + 1) % 1, D = stride * duty;
    if (p < duty) {
      const u = p / duty;
      return { x: D / 2 - D * u, y: 0, angle: u < .16 ? lerp(-.34, 0, u / .16) : u > .68 ? ((u - .68) / .32) ** 1.5 * .75 : 0, planted: true, heel: u > .68 ? ((u - .68) / .32) ** 1.5 : 0 };
    }
    const u = (p - duty) / (1 - duty), e = u * u * (3 - 2 * u);
    return { x: lerp(-D / 2, D / 2, e), y: -lift * Math.sin(Math.PI * u ** .75) * (1 - .25 * u), angle: lerp(.85, -.34, ramp(u, .05, .8)), planted: false, heel: 0 };
  };
  /* smooth closed or open curve through points (Catmull-Rom), as an SVG path string: new Path2D(M.curve(...)) */
  const curve = (pts, closed = false, k = .5) => {
    const n = pts.length, at = i => closed ? pts[(i + n) % n] : pts[clamp(i, 0, n - 1)];
    let s = `M${pts[0][0]} ${pts[0][1]}`;
    for (let i = 0; i < (closed ? n : n - 1); i++) {
      const [a, b, c, d] = [at(i - 1), at(i), at(i + 1), at(i + 2)], q = k / 3;
      s += `C${b[0] + (c[0] - a[0]) * q} ${b[1] + (c[1] - a[1]) * q} ${c[0] - (d[0] - b[0]) * q} ${c[1] - (d[1] - b[1]) * q} ${c[0]} ${c[1]}`;
    }
    return closed ? s + 'Z' : s;
  };
  const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)), tint = (a, b, u) => `rgb(${mix(rgb(a), rgb(b), u).map(Math.round)})`;
  const define = o => {
    window.film = { fps: 24, ...o, seek: t => o.draw(clamp(t, 0, o.seconds)) };
    if (location.search.includes('capture')) return;
    Promise.all([document.fonts.ready, o.ready]).then(() => {
      const bar = Object.assign(document.createElement('input'), { type: 'range', min: 0, max: o.seconds, step: 1 / film.fps, value: 0 });
      bar.style.cssText = 'position:fixed;left:5%;bottom:10px;width:90%;z-index:9';
      document.body.append(bar);
      let t = 0, last = performance.now(), on = true;
      bar.oninput = () => { on = false; t = +bar.value; film.seek(t); };
      addEventListener('keydown', e => { if (e.key === ' ') { on = !on; e.preventDefault(); } if (e.key[0] === 'A') { on = false; t = clamp(t + (e.key === 'ArrowRight' ? 1 : -1) / film.fps, 0, o.seconds); bar.value = t; film.seek(t); } });
      (function go(now) { if (on) { t = (t + Math.min(.1, (now - last) / 1000)) % o.seconds; bar.value = t; film.seek(t); } last = now; requestAnimationFrame(go); })(last);
    });
  };
  return { TAU, clamp, lerp, mix, ease, ramp, track, spring, drag, stepped, hash, noise, arc, limb, step, curve, tint, define };
})();
