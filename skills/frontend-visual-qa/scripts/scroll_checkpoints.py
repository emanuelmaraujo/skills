#!/usr/bin/env python3
"""Photograph a page at scroll checkpoints on desktop and phone, and flag what breaks down the scroll.

Usage:
    python scroll_checkpoints.py TARGET [--out DIR] [--stops auto|0,25,50,75,100]
                                 [--views desktop,mobile] [--no-reduced] [--no-reverse]
                                 [--throttle] [--wait 600] [--settle 1200] [--full-res]
                                 [--storage-state FILE]

TARGET is an http(s) URL, an .html file or a build folder (served on 127.0.0.1).
Scrolls forward in half-screen steps (so scroll-driven stages see the in-between positions), then
back up, on each view, and once more on the phone with prefers-reduced-motion: reduce.

Prints a short JSON summary; writes report.json, one PNG per checkpoint and a contact sheet per
view (sheet-<view>.png) to DIR. The sheets are a map: read them first to see the whole scroll and
find flagged stops, then judge type, sharpness and craft on single shots of the key beats taken
with --full-res, at 1:1 crops. It never records page text: reports name elements by selector path.
Screenshots may contain personal data; keep them out of git.

Blocking (exit 1): script/console errors, failed or 4xx/5xx requests, broken images, unplayable
video, sideways scroll, text that never became visible, a blank band of two or more checkpoints,
a canvas whose backing store is below its CSS size x DPR, a lost WebGL context, an h1 web font that
never loaded. Everything else is a note with numbers (frame pacing, layout shift, reverse mismatch,
identical neighbours). Exit 3 means BLOCKED (no browser automation), never a pass.
Set CHROMIUM_PATH to use a specific Chromium build. Frame pacing in headless Chromium is a
relative signal: compare runs on one machine, and confirm on a real low-end phone.

The progressive scroll, the sideways and page probes and the static server are adapted from
scrollshot.mjs in scrolltide/ai-studio-skill at c8f31ea, MIT License:

Copyright (c) 2026 Scrolltide
Permission is hereby granted, free of charge, to any person obtaining a copy of this software and
associated documentation files (the "Software"), to deal in the Software without restriction,
including without limitation the rights to use, copy, modify, merge, publish, distribute,
sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions: The above copyright notice and this
permission notice shall be included in all copies or substantial portions of the Software.
THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT
NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,
DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT
OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
"""
from __future__ import annotations

import argparse
import functools
import hashlib
import http.server
import io
import json
import math
import os
import socketserver
import sys
import threading
from pathlib import Path
from urllib.parse import quote

VIEWS = {
    "desktop": {"viewport": {"width": 1440, "height": 900}, "is_mobile": False, "has_touch": False},
    "mobile": {"viewport": {"width": 390, "height": 844}, "is_mobile": True, "has_touch": True},
}

INIT = r"""
(() => {
  window.__qa = { pace: false, frames: [], shift: 0, shifts: 0, glLost: 0 };
  let last = 0;
  const loop = (t) => { if (window.__qa.pace && last) window.__qa.frames.push(t - last); last = t; requestAnimationFrame(loop); };
  requestAnimationFrame(loop);
  try {
    new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput && window.__qa.pace) { window.__qa.shift += e.value; window.__qa.shifts++; } })
      .observe({ type: 'layout-shift', buffered: false });
  } catch {}
  document.addEventListener('webglcontextlost', () => window.__qa.glLost++, true);
})();
"""

SCROLL = r"""
async (to) => {
  window.__qa.pace = true;
  const from = window.scrollY;
  const steps = Math.max(1, Math.min(80, Math.ceil(Math.abs(to - from) / (innerHeight * 0.5))));
  for (let i = 1; i <= steps; i++) {
    window.scrollTo(0, from + ((to - from) * i) / steps);
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  }
  window.__qa.pace = false;
  return window.scrollY;
}
"""

# Text-bearing elements in the viewport and whether they can be seen. Selector paths only.
TEXT_PROBE = r"""
() => {
  const ids = window.__qaIds || (window.__qaIds = new WeakMap());
  window.__qaNext = window.__qaNext || 0;
  const path = (n) => {
    const parts = [];
    for (let el = n, d = 0; el && el.nodeType === 1 && d < 4; el = el.parentElement, d++) {
      let s = el.localName;
      if (el.id && /^[A-Za-z][\w-]{0,40}$/.test(el.id)) s += '#' + el.id;
      const cls = [...el.classList].filter((c) => /^[A-Za-z][\w-]{0,30}$/.test(c)).slice(0, 2);
      if (cls.length) s += '.' + cls.join('.');
      parts.unshift(s);
    }
    return parts.join(' > ');
  };
  const vh = innerHeight, vw = document.documentElement.clientWidth, out = [];
  // Ancestor styles are read once per probe: opacity product, pinned, inside a scroller, moving.
  const memo = new Map();
  const still = (cs) => /^(none|matrix\(1, 0, 0, 1, 0, 0\))$/.test(cs.transform) && (cs.translate || 'none') === 'none';
  const chain = (a) => {
    if (!a || a.nodeType !== 1) return { op: 1, pinned: false, scroller: false, moving: false };
    let m = memo.get(a);
    if (m) return m;
    const up = chain(a.parentElement), cs = getComputedStyle(a);
    m = { op: cs.visibility === 'hidden' ? 0 : up.op * parseFloat(cs.opacity),
          pinned: up.pinned || cs.position === 'sticky' || cs.position === 'fixed',
          scroller: up.scroller || /auto|scroll/.test(cs.overflowX), moving: up.moving || !still(cs) };
    memo.set(a, m);
    return m;
  };
  // Closed menus, tooltips and inert regions are hidden by design, not stuck reveals.
  const closed = '[aria-hidden="true"],script,style,noscript,template,svg,[hidden],[inert],[role="tooltip"],[role="menu"],[role="listbox"]';
  for (const el of document.body.querySelectorAll('*')) {
    if (el.closest(closed)) continue;
    let text = false;
    for (const n of el.childNodes) if (n.nodeType === 3 && n.textContent.trim().length > 1) { text = true; break; }
    if (!text) continue;
    const r = el.getBoundingClientRect();
    if (r.width < 1 || r.height < 1 || r.bottom <= 0 || r.top >= vh || r.right <= 0 || r.left >= vw) continue;
    const c = chain(el), op = c.op, pinned = c.pinned, scroller = chain(el.parentElement).scroller;
    if (!ids.has(el)) ids.set(el, window.__qaNext++);
    // The text itself, not the box: a nowrap line overflows its box without changing the box's rect.
    const rg = document.createRange();
    rg.selectNodeContents(el);
    const tr = rg.getBoundingClientRect();
    const cut = !scroller && (Math.max(r.right, tr.right) > vw + 1 || Math.min(r.left, tr.left) < -1);
    out.push([ids.get(el), op >= 0.35 ? 1 : op <= 0.05 ? 0 : 0.5, path(el), pinned, cut, c.moving]);
  }
  return out;
}
"""

# Sticky elements whose parent spans their pin line but which are not sitting on it: the pin broke.
STICKY_PROBE = r"""
() => {
  const name = (el) => el.localName + (el.id ? '#' + el.id : '') + [...el.classList].slice(0, 2).map((c) => '.' + c).join('');
  const out = [];
  for (const el of document.querySelectorAll('body *')) {
    const cs = getComputedStyle(el);
    if (cs.position !== 'sticky' || cs.top === 'auto') continue;
    const top = parseFloat(cs.top), r = el.getBoundingClientRect(), p = el.parentElement.getBoundingClientRect();
    if (!(p.top < top - 2 && p.bottom > top + r.height + 2) || Math.abs(r.top - top) <= 2) continue;
    let cause = 'unknown';
    for (let a = el.parentElement; a && a !== document.documentElement; a = a.parentElement) {
      const s = getComputedStyle(a);
      if (/hidden|auto|scroll/.test(s.overflowX + ' ' + s.overflowY)) { cause = `${name(a)} has overflow ${s.overflowX}/${s.overflowY}`; break; }
      if (s.transform !== 'none') { cause = `${name(a)} has a transform`; break; }
    }
    out.push([name(el), cause]);
  }
  return out;
}
"""

PAGE_PROBE = r"""
() => {
  const y = scrollY;
  window.scrollTo(99999, y);
  // Phone emulation widens the layout viewport instead of scrolling sideways, so also compare widths.
  const de = document.documentElement, clips = (e) => /clip|hidden/.test(getComputedStyle(e).overflowX);
  const sideways = scrollX > 0 || (de.scrollWidth > de.clientWidth + 1 && !clips(de) && !clips(document.body));
  window.scrollTo(0, y);
  const vw = document.documentElement.clientWidth;
  const clipped = (el) => { for (let a = el.parentElement; a && a !== document.body; a = a.parentElement) if (getComputedStyle(a).overflowX !== 'visible') return true; return false; };
  const name = (el) => el.localName + (el.id ? '#' + el.id : '') + ([...el.classList].slice(0, 2).map((c) => '.' + c).join(''));
  const culprits = sideways ? [...document.querySelectorAll('body *')].filter((el) => { const r = el.getBoundingClientRect(); return r.width > 0 && r.right > vw + 1 && getComputedStyle(el).position !== 'fixed' && !clipped(el); }).slice(0, 5).map((el) => `${name(el)} (right ${Math.round(el.getBoundingClientRect().right)}px of ${vw}px)`) : [];
  const fam = (f) => f.family.replace(/["']/g, '');
  const loaded = new Set([...document.fonts].filter((f) => f.status === 'loaded').map(fam));
  const declared = new Set([...document.fonts].map(fam));
  const h1 = document.querySelector('h1');
  const h1Font = h1 ? getComputedStyle(h1).fontFamily.split(',')[0].replace(/["']/g, '').trim() : null;
  const dpr = devicePixelRatio || 1;
  return {
    screens: +(document.documentElement.scrollHeight / innerHeight).toFixed(1),
    zoomedOut: innerWidth > vw + 1 ? innerWidth : 0,
    sideways, culprits,
    groundless: [document.documentElement, document.body].every((e) => /rgba\(0, 0, 0, 0\)|transparent/.test(getComputedStyle(e).backgroundColor)),
    h1: h1 ? { font: h1Font, declared: declared.has(h1Font), loaded: loaded.has(h1Font) } : null,
    brokenImages: [...document.images].filter((i) => i.complete && i.naturalWidth === 0 && (i.currentSrc || i.src)).map((i) => (i.currentSrc || i.src).slice(-100)),
    videos: [...document.querySelectorAll('video')].map((v) => ({ src: (v.currentSrc || v.src || '').slice(-90), ready: v.readyState, error: v.error ? v.error.code : null })),
    // Pixel art asks for few pixels; a heavy WebGL scene may cap its pixel ratio at 1.5 on purpose.
    canvases: [...document.querySelectorAll('canvas')].filter((c) => c.clientWidth > 40 && !/pixelated|crisp-edges/.test(getComputedStyle(c).imageRendering) && c.width < c.clientWidth * Math.min(dpr, 2) * 0.95).map((c) => ({ text: `${name(c)} ${c.width}px for ${c.clientWidth} CSS px at DPR ${dpr}`, low: c.width < c.clientWidth * Math.min(dpr, 1.5) * 0.95 })),
    reducedRules: [...document.styleSheets].some((s) => { try { return [...s.cssRules].some((r) => r.media && /prefers-reduced-motion/.test(r.media.mediaText)); } catch { return false; } }),
  };
}
"""


class _Handler(http.server.SimpleHTTPRequestHandler):
    """Static files with byte ranges, so local video seeks like on a real host."""

    def log_message(self, *a):
        pass

    def send_head(self):
        rng = self.headers.get("Range", "")
        path = self.translate_path(self.path)
        if not rng.startswith("bytes=") or not os.path.isfile(path):
            return super().send_head()
        size = os.path.getsize(path)
        a, _, b = rng[6:].partition("-")
        try:  # one range only; a suffix, multi or unsatisfiable range gets the whole file
            start, end = int(a), min(int(b), size - 1) if b else size - 1
        except ValueError:
            return super().send_head()
        if start > end or start >= size:
            return super().send_head()
        f = open(path, "rb")
        f.seek(start)
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(path))
        self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Content-Length", str(end - start + 1))
        self.send_header("Accept-Ranges", "bytes")
        self.end_headers()
        self._left = end - start + 1
        return f

    def copyfile(self, src, dst):
        left = getattr(self, "_left", None)
        if left is None:
            return super().copyfile(src, dst)
        while left > 0:
            chunk = src.read(min(65536, left))
            if not chunk:
                break
            dst.write(chunk)
            left -= len(chunk)


def serve(target: str):
    if target.startswith(("http://", "https://")):
        return target, None
    p = Path(target).resolve()
    if not p.exists():
        raise FileNotFoundError(target)
    root = p if p.is_dir() else p.parent
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(_Handler, directory=str(root)))
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    page = "" if p.is_dir() else quote(p.name)
    return f"http://127.0.0.1:{srv.server_address[1]}/{page}", srv


def image_stats(png: bytes):
    """Thumbnail for diffs, plus the share of pixels away from the dominant tone; None without Pillow."""
    try:
        from PIL import Image
    except ImportError:
        return None
    full = Image.open(io.BytesIO(png)).convert("L")
    hist = full.histogram()
    mode = max(range(256), key=hist.__getitem__)
    near = sum(hist[max(0, mode - 6):mode + 7])
    return {"thumb": full.resize((128, 80)), "ink": round(1 - near / max(1, sum(hist)), 5)}


def diff(a, b) -> float:
    if not a or not b:
        return -1.0
    from PIL import ImageChops, ImageStat
    return round(ImageStat.Stat(ImageChops.difference(a["thumb"], b["thumb"])).mean[0] / 255, 4)


def contact_sheet(shots: list[dict], dest: Path, mobile: bool):
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return None
    if not shots:
        return None
    cols, tw = (6, 170) if mobile else (4, 380)
    first = Image.open(shots[0]["file"])
    th = round(tw * first.height / first.width)
    rows = math.ceil(len(shots) / cols)
    sheet = Image.new("RGB", (cols * (tw + 8) + 8, rows * (th + 26) + 8), (24, 24, 24))
    draw = ImageDraw.Draw(sheet)
    for k, s in enumerate(shots):
        x, y = 8 + (k % cols) * (tw + 8), 8 + (k // cols) * (th + 26)
        sheet.paste(Image.open(s["file"]).convert("RGB").resize((tw, th)), (x, y + 18))
        flags = " ".join(f for f in ("BLANK" if s.get("blank") else "", "SAME" if s.get("same") else "", "HIDDEN" if s.get("hidden") else "") if f)
        draw.text((x, y + 3), f"{s['stop']}%  {flags}", fill=(255, 210, 90) if flags else (220, 220, 220))
    sheet.save(dest)
    return str(dest)


def pct(values: list[float], q: float) -> float:
    if not values:
        return 0.0
    v = sorted(values)
    return round(v[min(len(v) - 1, int(q * len(v)))], 1)


def run_view(browser, url, name, spec, a, out: Path, reduced: bool) -> dict:
    ctx = browser.new_context(**spec, device_scale_factor=2, reduced_motion="reduce" if reduced else "no-preference",
                              storage_state=a.storage_state or None)
    page = ctx.new_page()
    page.add_init_script(INIT)
    log = {"pageErrors": [], "consoleErrors": [], "failedRequests": [], "httpErrors": []}
    fav = lambda u: "/favicon.ico" in (u or "")  # noqa: E731
    page.on("pageerror", lambda e: log["pageErrors"].append(str(e)[:200]))
    page.on("console", lambda m: m.type == "error" and not fav((m.location or {}).get("url")) and log["consoleErrors"].append(m.text[:200]))
    page.on("requestfailed", lambda r: "ERR_ABORTED" not in (r.failure or "") and not fav(r.url) and log["failedRequests"].append(f"{r.failure} {r.url[-120:]}"))
    page.on("response", lambda r: r.status >= 400 and not fav(r.url) and log["httpErrors"].append(f"{r.status} {r.url[-120:]}"))
    if a.throttle:
        cdp = ctx.new_cdp_session(page)
        cdp.send("Network.enable")
        cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 150, "downloadThroughput": 1.6e6 / 8, "uploadThroughput": 750e3 / 8})
        cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
    page.goto(url, wait_until="load", timeout=45000)
    try:
        page.wait_for_load_state("networkidle", timeout=8000)
    except Exception:
        pass
    page.evaluate("document.fonts && document.fonts.ready.then(() => 0)")
    page.wait_for_timeout(a.settle)
    vh = spec["viewport"]["height"]
    top = page.evaluate("Math.max(0, document.documentElement.scrollHeight - innerHeight)")
    if a.stops == "auto":
        n = 1 if top < 10 else min(21, max(3, math.ceil(top / (0.75 * vh)) + 1))
        stops = [round(100 * k / (n - 1), 1) if n > 1 else 0 for k in range(n)]
    else:
        stops = [float(s) for s in a.stops.split(",") if 0 <= float(s) <= 100] if top >= 10 else [0.0]
    label = f"reduced-{name}" if reduced else name
    shots, text, prev, unpinned = [], {}, None, {}
    for s in stops:
        y = round(top * s / 100)
        at = page.evaluate(SCROLL, y)
        page.wait_for_timeout(a.wait)
        png = page.screenshot(scale="device" if a.full_res else "css")
        f = out / f"{label}-{int(s):03d}.png"
        f.write_bytes(png)
        st = image_stats(png)
        shot = {"stop": s, "file": str(f), "reached": abs(at - y) <= max(4, top * 0.01), "stats": st,
                "sha": hashlib.sha1(png).hexdigest()}
        if st:
            shot["blank"] = st["ink"] < 0.00005  # nothing but one tone: no text, no media
            d = diff(prev["stats"], st) if prev else -1
            shot["same"] = 0 <= d < 0.002 and not shot["blank"]
        else:
            shot["blank"] = False
            shot["same"] = prev is not None and prev["sha"] == shot["sha"]
        for i, state, path, pinned, cut, moving in page.evaluate(TEXT_PROBE):
            t = text.setdefault(i, {"path": path, "pinned": pinned, "seen": [], "visible": False, "fits": False, "still": False})
            t["seen"].append(s)
            t["visible"] |= state == 1
            t["fits"] |= not cut
            t["still"] |= cut and not moving  # cut while at rest: not a ticker passing the edge
        for el, cause in page.evaluate(STICKY_PROBE):
            unpinned.setdefault((el, cause), []).append(s)
        shots.append(shot)
        prev = shot
    reverse = []
    if not a.no_reverse and len(stops) > 2:
        for shot in reversed(shots[:-1]):
            page.evaluate(SCROLL, round(top * shot["stop"] / 100))
            page.wait_for_timeout(a.wait)
            png = page.screenshot(scale="css")
            st = image_stats(png)
            d = diff(shot["stats"], st)
            if d > 0.06:
                f = out / f"{label}-reverse-{int(shot['stop']):03d}.png"
                f.write_bytes(png)
                reverse.append({"stop": shot["stop"], "diff": d, "file": str(f)})
    qa = page.evaluate("({ frames: window.__qa.frames, shift: window.__qa.shift, shifts: window.__qa.shifts, glLost: window.__qa.glLost })")
    probe = page.evaluate(PAGE_PROBE)
    ctx.close()

    never = [t for t in text.values() if not t["visible"]]
    hidden_stops = {s for t in never for s in t["seen"]}
    for shot in shots:
        shot["hidden"] = shot["stop"] in hidden_stops
    frames = [f for f in qa["frames"] if f < 1000]
    blocking, notes = [], []
    for k in ("pageErrors", "consoleErrors", "failedRequests", "httpErrors"):
        if log[k]:
            blocking.append(f"{len(log[k])} {k}: {log[k][0]}")
    if probe["brokenImages"]:
        blocking.append(f"{len(probe['brokenImages'])} broken image(s): {probe['brokenImages'][0]}")
    for v in probe["videos"]:
        if v["error"] is not None or v["ready"] < 2:
            blocking.append(f"video not playable (readyState {v['ready']}, error {v['error']}): {v['src']}")
    if spec["is_mobile"] and probe["zoomedOut"]:
        blocking.append(f"the phone lays the page out {probe['zoomedOut']} px wide for a {spec['viewport']['width']} px screen, "
                        "so everything renders shrunk: content is wider than the screen even if html/body hide the overflow")
    if probe["sideways"]:
        blocking.append("page scrolls sideways; widest: " + ("; ".join(probe["culprits"]) or "unknown"))
    low = [c["text"] for c in probe["canvases"] if c["low"]]
    if low:
        blocking.append("canvas below CSS size x DPR (blurry on HiDPI): " + "; ".join(low[:3]))
    capped = [c["text"] for c in probe["canvases"] if not c["low"]]
    if capped:
        notes.append("canvas pixel ratio capped between 1.5 and 2: fine for a heavy 3D scene, soft for text and thin lines: "
                     + "; ".join(capped[:3]))
    if qa["glLost"]:
        blocking.append(f"WebGL context lost {qa['glLost']} time(s)")
    if probe["h1"] and probe["h1"]["declared"] and not probe["h1"]["loaded"]:
        blocking.append(f"h1 web font '{probe['h1']['font']}' never loaded; a fallback is showing")
    for (el, cause), at_ in unpinned.items():
        blocking.append(f"sticky {el} does not pin at {at_[:6]} although its section spans the viewport; likely cause: {cause}")
    cut = [t for t in text.values() if not t["fits"]]
    if [t for t in cut if not t["pinned"] and t["still"]]:
        blocking.append("copy cut at the screen edge at every checkpoint where it shows: "
                        + "; ".join(t["path"] for t in cut if not t["pinned"] and t["still"])[:300])
    if [t for t in cut if not t["pinned"] and not t["still"]]:
        notes.append("moving copy crosses the screen edge (a ticker or marquee?): "
                     + "; ".join(t["path"] for t in cut if not t["pinned"] and not t["still"])[:200])
    if [t for t in cut if t["pinned"]]:
        notes.append("copy inside a pinned stage crosses the screen edge at every checkpoint: "
                     + "; ".join(t["path"] for t in cut if t["pinned"])[:200])
    free = [t for t in never if not t["pinned"]]
    if free:
        blocking.append(f"{len(free)} text element(s) in view at a checkpoint but never visible: " + "; ".join(t["path"] for t in free[:4]))
    pinned = [t for t in never if t["pinned"]]
    if pinned:
        (blocking if reduced else notes).append(
            f"{len(pinned)} text element(s) inside a pinned stage never visible at any checkpoint "
            f"(stops {sorted({s for t in pinned for s in t['seen']})[:6]}); add stops inside their window: "
            + "; ".join(t["path"] for t in pinned[:3]))
    run_ = [s["stop"] for s in shots if s["blank"]]
    bands = [run_[i] for i in range(1, len(run_)) if stops.index(run_[i]) == stops.index(run_[i - 1]) + 1]
    if bands:
        blocking.append(f"blank band: consecutive near-uniform checkpoints at {run_}; a stage may have stopped pinning or a layer never loaded")
    elif run_:
        notes.append(f"near-uniform viewport at {run_}: intended colour field, or missing media?")
    same = [s["stop"] for s in shots if s["same"]]
    if same:
        notes.append(f"identical to the previous checkpoint at {same}: a hold, or a stage that is stuck")
    missed = [s["stop"] for s in shots if not s["reached"]]
    if missed:
        notes.append(f"could not scroll to {missed}: something holds the scroll position")
    if reverse:
        notes.append("differs on the way back up at " + ", ".join(f"{r['stop']}% ({r['diff']})" for r in reverse)
                     + ": fine for one-time reveals, a bug for a scrubbed stage")
    # A dropped frame is one that took over 1.5 vsync intervals; the lower quartile is the vsync on this machine.
    vsync = pct(frames, 0.25) or 16.7
    long_ = sum(f > vsync * 1.5 for f in frames)
    if frames and long_ > max(2, len(frames) * 0.1):
        notes.append(f"frame pacing while scrolling: {long_} of {len(frames)} frames dropped (over {round(vsync * 1.5, 1)} ms), "
                     f"p95 {pct(frames, 0.95)} ms, max {round(max(frames), 1)} ms")
    if qa["shift"] > 0.05:
        notes.append(f"layout shift while scrolling: {round(qa['shift'], 3)} over {qa['shifts']} shift(s)")
    if probe["groundless"]:
        notes.append("no background colour on html or body: first paint is white")
    if not reduced and not probe["reducedRules"]:
        notes.append("no prefers-reduced-motion rule in readable stylesheets (it may live in script)")
    if probe["h1"] is None:
        notes.append("no <h1>")
    sheet = contact_sheet(shots, out / f"sheet-{label}.png", spec["is_mobile"])
    if not shots or shots[0].get("stats") is None:
        notes.append("Pillow is not installed: no contact sheet, blank-band, hold or reverse checks ran (pip install pillow)")
    for s in shots:
        s.pop("stats", None)
    return {"view": label, "viewport": spec["viewport"], "screens": probe["screens"], "stops": stops,
            "frames": {"count": len(frames), "p50": pct(frames, 0.5), "p95": pct(frames, 0.95), "dropped": long_},
            "blocking": blocking, "notes": notes, "sheet": sheet, "shots": shots, "reverse": reverse,
            "neverVisible": [{"path": t["path"], "pinned": t["pinned"], "seenAt": t["seen"][:6]} for t in never], **log}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("target")
    ap.add_argument("--out", default="shots")
    ap.add_argument("--stops", default="auto", help="'auto' (about one per 0.75 screen, 3 to 21) or a comma list of %%")
    ap.add_argument("--views", default="desktop,mobile")
    ap.add_argument("--no-reduced", action="store_true", help="skip the phone pass with prefers-reduced-motion: reduce")
    ap.add_argument("--no-reverse", action="store_true", help="skip the pass back up")
    ap.add_argument("--throttle", action="store_true", help="slow network and 4x CPU (low-end device)")
    ap.add_argument("--wait", type=int, default=600, help="ms to settle at each checkpoint")
    ap.add_argument("--settle", type=int, default=1200, help="ms after load before the first checkpoint")
    ap.add_argument("--full-res", action="store_true", help="device-pixel shots (DPR 2) instead of CSS-pixel shots")
    ap.add_argument("--storage-state", help="session saved by the user; never type credentials")
    a = ap.parse_args()
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print(json.dumps({"status": "BLOCKED", "reason": "playwright is not installed"}))
        return 3
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    names = [v for v in a.views.split(",") if v in VIEWS]
    srv = None
    try:
        url, srv = serve(a.target)
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None)
            views = [run_view(browser, url, n, VIEWS[n], a, out, False) for n in names]
            if not a.no_reduced:
                views.append(run_view(browser, url, "mobile", VIEWS["mobile"], a, out, True))
            browser.close()
    except Exception as exc:  # browser missing, navigation failure
        print(json.dumps({"status": "BLOCKED", "reason": type(exc).__name__ + ": " + str(exc).splitlines()[0][:200]}))
        return 3
    finally:
        if srv:
            srv.shutdown()
    report = {"status": "OK", "target": a.target, "url": url, "throttled": a.throttle, "views": views}
    (out / "report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    total = sum(len(v["blocking"]) for v in views)
    print(json.dumps({"status": "BLOCKING" if total else "OK", "report": str(out / "report.json"),
                      "views": {v["view"]: {"screens": v["screens"], "stops": len(v["stops"]), "frames": v["frames"],
                                            "blocking": v["blocking"], "notes": v["notes"], "sheet": v["sheet"]}
                                for v in views}}, indent=1))
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
