#!/usr/bin/env python3
"""Measure rendered static pieces and refuse to release them while a blocking defect is open.

  python visual_gate.py doctor [--font "Inter"]        what can render here, tried for real
  python visual_gate.py inspect gate.json [--export]   measure; --export also writes the final PNGs
  python visual_gate.py release gate.json              inspect again + check the review, then a verdict

gate.json (paths are relative to it; only `files` and `size` are required):
  {"level": "quick|standard|high", "kind": "carousel|story|post|poster", "size": [1080, 1350],
   "files": ["entrega/01.png"], "source": "arte.html", "selector": ".slide",
   "fonts": ["Inter"], "facts": ["fatos.md"], "must_say": [], "must_not_say": [],
   "claims": [{"text": "43%", "status": "verified", "source": "url or file"}],
   "concept": {"thesis": "", "rejected": ["", ""], "specific_because": ""}, "review": "review.json"}

An element can declare a deliberate choice with data-gate-ok="bleed overlap small contrast font"; the
report lists every exemption so the reviewer judges it. aria-hidden text is treated as decoration.
Exit codes: 0 clean or released, 1 blocked by findings, 2 could not measure (never read it as a pass).
Needs Pillow and numpy; DOM checks need Playwright for Python with any Chromium, Chrome or Edge.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import unicodedata
from pathlib import Path

try:
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
except ImportError as exc:  # exit 2 = not measured, never a pass
    sys.exit(print(f"BLOCKED: {exc}. Install Pillow and numpy, or review every file by hand and say so.") or 2)

MOBILE = 360  # CSS px a phone gives a full-width post
RUBRIC = {"art_direction": 20, "composition": 15, "hook_narrative": 15, "brand": 10, "typography": 10,
          "visual_elements": 10, "facts": 10, "technical": 5, "platform": 5}
CLAIM_STATUS = {"verified", "user", "third-party", "hypothesis", "test-result", "real-demo", "simulation",
                "illustration", "mockup", "concept", "ai-generated"}
MOJIBAKE = re.compile("Ã[\u0080-¿]|â€|Â[ -¿]|�")
NO_ACCENT = re.compile(r"\b(nao|voce|voces|tambem|preco|precos|promocao|acao|opcao|informacao|informacoes|codigo|numero|"
                       r"facil|possivel|rapido|atencao|proximo|ultimo|voces|entao|sera que|alem disso)\b", re.I)


class Report:
    def __init__(self):
        self.findings, self.not_checked, self.exempt, self.info = [], [], [], {}

    def add(self, sev, code, where, what):
        item = {"severity": sev, "code": code, "where": where, "what": what}
        if item not in self.findings:
            self.findings.append(item)

    def group(self):
        """One root cause, one finding: the same missing font on 30 texts is a single problem."""
        kept = {}
        for f in self.findings:
            key = (f["code"], f["what"].split("␟")[-1]) if "␟" in f["what"] else id(f)
            kept.setdefault(key, []).append(f)
        self.findings = []
        for fs in kept.values():
            first, rest = fs[0], len(fs) - 1
            text, _, cause = first["what"].partition("␟")
            what = f'{text}{cause}' + (f" (+{rest} more texts, in {len({f['where'] for f in fs})} files)" if rest else "")
            self.findings.append({**first, "what": what})

    def count(self, sev):
        return sum(f["severity"] == sev for f in self.findings)

    def data(self):
        order = sorted(self.findings, key=lambda f: (f["severity"], f["where"]))
        return {"p0": self.count("P0"), "p1": self.count("P1"), "p2": self.count("P2"), "findings": order,
                "exemptions": self.exempt, "not_checked": self.not_checked, **self.info}


# ---------------------------------------------------------------- renderer ladder

def browser_candidates():
    """Default build, then any other installed build, then the system browsers: all are Chromium."""
    yield "playwright default", {}
    root = Path(os.environ.get("PLAYWRIGHT_BROWSERS_PATH") or {
        "win32": Path.home() / "AppData/Local/ms-playwright", "darwin": Path.home() / "Library/Caches/ms-playwright",
    }.get(sys.platform, Path.home() / ".cache/ms-playwright"))
    names = ("chrome-headless-shell.exe", "chrome-headless-shell", "headless_shell", "chrome.exe", "chrome", "Chromium")
    builds = sorted(root.glob("chromium*"), key=lambda p: int(p.name.rsplit("-", 1)[-1]) if p.name[-1].isdigit() else 0,
                    reverse=True) if root.is_dir() else []
    for build in builds:
        exe = next((f for n in names for f in build.glob(f"*/{n}") if f.is_file()), None)
        if exe:
            yield f"installed {build.name}", {"executable_path": str(exe)}
    yield "system chrome", {"channel": "chrome"}
    yield "system edge", {"channel": "msedge"}


def launch(pw, log):
    for label, opts in browser_candidates():
        try:
            browser = pw.chromium.launch(**opts)
            log.append({"renderer": label, "ok": True, "version": browser.version})
            return browser
        except Exception as exc:
            log.append({"renderer": label, "ok": False, "why": str(exc).strip().splitlines()[0][:160]})
    return None


# ---------------------------------------------------------------- DOM audit

JS_COLLECT = r"""
(root) => {
  const R = root.getBoundingClientRect(), out = [], visible = e => {
    for (let n = e; n && n !== root.parentElement; n = n.parentElement) {
      const s = getComputedStyle(n);
      if (s.display === 'none' || s.visibility === 'hidden' || +s.opacity === 0) return false;
    } return true; };
  const ok = e => { const h = e.closest('[data-gate-ok]'); return h ? h.dataset.gateOk : ''; };
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), seen = new Map();
  for (let t; (t = walker.nextNode());) {
    const e = t.parentElement, txt = t.textContent.replace(/\s+/g, ' ').trim();
    if (!txt || ['STYLE','SCRIPT','TITLE','DESC','NOSCRIPT'].includes(e.tagName.toUpperCase()) || !visible(e)) continue;
    const range = document.createRange(); range.selectNodeContents(t);
    const rects = [...range.getClientRects()].filter(r => r.width > 1 && r.height > 1)
      .map(r => [r.left - R.left, r.top - R.top, r.right - R.left, r.bottom - R.top]);
    if (!rects.length) continue;
    let rec = seen.get(e);
    if (!rec) {
      const s = getComputedStyle(e), id = String(window.__gate = (window.__gate || 0) + 1);
      e.setAttribute('data-gate-id', id);
      const m = e.getScreenCTM && e.ownerSVGElement ? e.getScreenCTM() : null;
      const clips = [];
      for (let n = e; n && n !== root; n = n.parentElement) {
        const c = getComputedStyle(n);
        if (/(hidden|clip)/.test(c.overflowX + c.overflowY) && !(n instanceof SVGElement)) {
          const b = n.getBoundingClientRect(); clips.push([b.left - R.left, b.top - R.top, b.right - R.left, b.bottom - R.top]); }
      }
      rec = {id, text: '', rects: [], size: parseFloat(s.fontSize) * (m ? Math.hypot(m.b, m.d) : 1), weight: +s.fontWeight || 400,
        family: s.fontFamily, color: e.ownerSVGElement ? s.fill : (s.webkitTextFillColor || s.color), clips,
        special: /text/.test(s.webkitBackgroundClip || s.backgroundClip || '') || s.mixBlendMode !== 'normal',
        hidden: !!e.closest('[aria-hidden="true"]'), ok: ok(e), tag: e.tagName.toLowerCase(),
        rotated: !!(m && (Math.abs(m.b) > .01 || Math.abs(m.c) > .01)) };
      seen.set(e, rec); out.push(rec);
    }
    rec.text += (rec.text ? ' ' : '') + txt; rec.rects.push(...rects);
  }
  const images = [...root.querySelectorAll('img')].filter(visible).map(i => { const b = i.getBoundingClientRect(), s = getComputedStyle(i), m = new DOMMatrix(s.transform === 'none' ? '' : s.transform),
      w = i.offsetWidth * Math.hypot(m.a, m.b) || b.width, h = i.offsetHeight * Math.hypot(m.c, m.d) || b.height;  // a rotated box is not a stretched one
    return {src: (i.currentSrc || i.src).slice(0, 80), nw: i.naturalWidth, nh: i.naturalHeight, w, h, fit: s.objectFit, svg: /svg/.test(i.currentSrc || i.src), ok: ok(i)}; });
  return {w: R.width, h: R.height, texts: out, images};
}"""

JS_TOFU = r"""
(items) => {
  const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d', {willReadFrequently: true});
  const draw = (ch, f) => { x.clearRect(0, 0, 64, 64); x.font = `40px ${f}`; x.fillText(ch, 8, 48);
    let h = 0, n = 0; const d = x.getImageData(0, 0, 64, 64).data; for (let i = 3; i < d.length; i += 4) { h = (h * 31 + d[i]) | 0; n += d[i] > 0; } return n ? h : 0; };
  return items.map(([f, chars]) => { const tofu = new Set(['', '', '\u{10FFF0}'].map(g => draw(g, f)).filter(Boolean));
    return [...chars].filter(ch => tofu.has(draw(ch, f))); });
}"""

FREEZE = ("*,*::before,*::after{animation-delay:-1ms!important;animation-duration:1ms!important;"
          "animation-iteration-count:1!important;animation-fill-mode:both!important;transition:none!important;caret-color:transparent!important}")
HIDE_TEXT = "*{-webkit-text-fill-color:transparent!important;text-shadow:none!important;text-decoration-color:transparent!important}svg text,svg text *{fill:transparent!important;stroke:transparent!important}"


def norm(name):
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", name).lower())


def same_family(used, wanted):
    a, b = norm(used), norm(wanted)
    return bool(a and b) and (a.startswith(b) or b.startswith(a))


def shrink(r, f=0.2):
    h = r[3] - r[1]
    return [r[0], r[1] + h * f, r[2], r[3] - h * f]


def inset(r, f=0.2):
    """Rotated text: the empty part of the line box can be on any side."""
    d = min(r[2] - r[0], r[3] - r[1]) * f
    return [r[0] + d, r[1] + d, r[2] - d, r[3] - d]


def luminance(rgb):
    c = np.asarray(rgb, dtype=float) / 255
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return c @ np.array([0.2126, 0.7152, 0.0722])


def contrast(a, b):
    hi, lo = np.maximum(a, b), np.minimum(a, b)
    return (hi + 0.05) / (lo + 0.05)


def check_fonts(rep, where, texts, used, faces, allowed):
    for t in texts:
        fonts = used.get(t["id"], [])
        if not fonts or "font" in t["ok"]:
            continue
        first = t["family"].split(",")[0].strip().strip("\"'")
        loaded = any(same_family(first, f) for f in faces)
        label = t["text"][:40]
        expected = [f for f in fonts if same_family(f["familyName"], first) or (f.get("isCustomFont") and loaded)]
        others = [f["familyName"] for f in fonts if f not in expected]
        if first in ("sans-serif", "serif", "monospace", "system-ui", "ui-sans-serif", "cursive", "inherit"):
            rep.add("P1", "font-undeclared", where, f'"{label}" ␟uses the generic family {first}, rendered as {fonts[0]["familyName"]}')
        elif not expected:
            rep.add("P0", "font-fallback", where, f'"{label}" ␟asks for {first} but was rendered with {", ".join(others)}')
        elif others:
            odd = "".join(sorted({c for c in t["text"] if not c.isalnum() and not c.isspace() and ord(c) > 126}))
            rep.add("P1", "glyph-fallback", where, f'"{label}": {first} lacks some glyphs ({odd or "letters"}), drawn with {", ".join(others)}')
        if allowed and expected and not any(same_family(first, a) or same_family(f["familyName"], a) for a in allowed for f in expected):
            rep.add("P0", "font-off-brand", where, f'"{label}" ␟is set in {first}; the contract allows {", ".join(allowed)}')


def check_geometry(rep, where, page, kind):
    w, h, scale = page["w"], page["h"], MOBILE / page["w"]
    live = [t for t in page["texts"] if not t["hidden"]]
    for t in live:
        label = t["text"][:40]
        if "bleed" not in t["ok"]:
            boxes = [shrink(r) if not t["rotated"] else inset(r) for r in t["rects"]]
            beyond = lambda c: any(s[0] < c[0] - 2 or s[1] < c[1] - 2 or s[2] > c[2] + 2 or s[3] > c[3] + 2 for s in boxes)
            if any(map(beyond, t["clips"])):
                rep.add("P0", "text-clipped", where, f'"{label}" is clipped by its container')
            elif beyond([0, 0, w, h]):
                rep.add("P0", "text-cut", where, f'"{label}" leaves the canvas')
        size = t["size"] * scale
        if "small" not in t["ok"]:
            if size < 7:
                rep.add("P0", "unreadable", where, f'"{label}" is {size:.1f} px on a phone ({t["size"]:.0f} px in the file)')
            elif size < 10:
                rep.add("P1", "too-small", where, f'"{label}" is {size:.1f} px on a phone ({t["size"]:.0f} px in the file)')
        if kind == "story" and "bleed" not in t["ok"]:
            top, bottom = min(r[1] for r in t["rects"]), max(r[3] for r in t["rects"])
            if top < h * 0.13 or bottom > h * 0.84:
                rep.add("P1", "platform-ui", where, f'"{label}" sits under the Story interface (top 13% / bottom 16%)')
    for i, a in enumerate(live):
        for b in live[i + 1:]:
            if "overlap" in a["ok"] + b["ok"] or a["rotated"] or b["rotated"]:
                continue
            for ra in map(shrink, a["rects"]):
                for rb in map(shrink, b["rects"]):
                    iw, ih = min(ra[2], rb[2]) - max(ra[0], rb[0]), min(ra[3], rb[3]) - max(ra[1], rb[1])
                    small = min((ra[2] - ra[0]) * (ra[3] - ra[1]), (rb[2] - rb[0]) * (rb[3] - rb[1]))
                    if iw > 3 and ih > 3 and iw * ih > 0.08 * small:
                        rep.add("P1", "text-collision", where, f'"{a["text"][:30]}" collides with "{b["text"][:30]}"')
    for im in page["images"]:
        if not im["nw"]:
            rep.add("P0", "image-missing", where, im["src"])
        elif not im["svg"]:
            if im["fit"] == "fill" and im["h"] and abs(im["nw"] / im["nh"] / (im["w"] / im["h"]) - 1) > 0.03:
                rep.add("P0", "image-distorted", where, im["src"])
            if max(im["w"] / im["nw"], im["h"] / im["nh"]) > 1.5:
                rep.add("P1", "image-upscaled", where, f'{im["src"]}: {im["nw"]} px stretched to {im["w"]:.0f} px')


def check_pixels(rep, where, page, shown, bare):
    """Compare the render with and without its text: invisible text and contrast over the real background."""
    k = shown.shape[1] / page["w"]
    for t in page["texts"]:
        if t["hidden"] or "contrast" in t["ok"]:
            continue
        if t["special"]:
            rep.not_checked.append(f'{where}: contrast of "{t["text"][:30]}" (clipped or blended text), judge by eye')
            continue
        worst, seen, touched = None, False, 0.0
        rgba = [float(v) for v in re.findall(r"[\d.]+", t["color"])] if t["color"].startswith("rgb") else []
        for r in t["rects"]:
            x0, y0, x1, y1 = (int(max(0, v * k)) for v in shrink(r, 0.12))
            a, b = shown[y0:y1, x0:x1], bare[y0:y1, x0:x1]
            if a.size == 0:
                continue
            diff = np.abs(a.astype(int) - b.astype(int)).sum(axis=2)
            ink = diff > max(24, diff.max() * 0.6)
            if diff.max() < 24 or ink.mean() < 0.002:
                continue
            seen = True
            fg = np.array(rgba[:3]) if len(rgba) >= 3 and (len(rgba) < 4 or rgba[3] == 1) else np.median(a[ink], axis=0)
            ratio = float(np.percentile(contrast(luminance(fg), luminance(b.reshape(-1, 3))), 10))
            worst = ratio if worst is None else min(worst, ratio)
            # words that sit on a flat field and graze something drawn: a slip, unlike words set over a picture
            near = b[np.asarray(Image.fromarray(np.uint8(ink * 255)).filter(ImageFilter.MaxFilter(2 * round(3 * k) + 1))) > 0].astype(int)
            off = np.abs(near - np.median(near, axis=0)).max(axis=1)
            if (off < 14).mean() > .8:
                touched = max(touched, float((off > 60).mean()))
        if not seen:
            rep.add("P0", "text-invisible", where, f'"{t["text"][:40]}" leaves no visible mark (covered or same colour as the background)')
            continue
        if touched > .002 and "overlap" not in t["ok"]:
            rep.add("P1", "text-touches-art", where, f'"{t["text"][:40]}" grazes a drawing, logo or edge; separate them or overlap on purpose')
        mobile = t["size"] * MOBILE / page["w"]
        need = 3.0 if mobile >= 24 or (mobile >= 18.66 and t["weight"] >= 700) else 4.5  # WCAG large text
        if worst < need - 0.05:
            rep.add("P0" if worst < 2 else "P1", "contrast", where, f'"{t["text"][:40]}" {worst:.1f}:1, needs {need}:1 at phone size')


def check_copy(rep, text, contract, base):
    flat = re.sub(r"\s+", " ", text)
    low = flat.lower()
    for bad in set(MOJIBAKE.findall(flat)):
        rep.add("P0", "broken-encoding", "copy", f"broken characters: {bad!r}")
    for m in {m.group(0).lower() for m in NO_ACCENT.finditer(flat)}:
        rep.add("P1", "missing-accent", "copy", f'"{m}"')
    for s in contract.get("must_say", []):
        if s.lower() not in low:
            rep.add("P0", "required-missing", "copy", f'"{s}" is not in the piece')
    for s in contract.get("must_not_say", []):
        if s.lower() in low:
            rep.add("P0", "forbidden", "copy", f'"{s}"')
    claims = contract.get("claims", [])
    for c in claims:
        if c.get("status") not in CLAIM_STATUS or (c.get("status") in ("verified", "third-party", "test-result") and not c.get("source")):
            rep.add("P0", "claim-unsourced", "copy", f'"{c.get("text")}": status {c.get("status")!r}, source {c.get("source")!r}')
    facts = " ".join(c.get("text", "") for c in claims)
    for f in contract.get("facts", []):
        p = base / f
        if p.is_file():
            facts += " " + p.read_text(encoding="utf-8", errors="replace")
        else:
            rep.add("P0", "facts-missing", f, "the fact source does not exist")
    if contract.get("facts") or claims:
        digits = lambda s: re.findall(r"\d+(?:[.,]\d+)*", s)
        known = {re.sub(r"[.,]0+$", "", n) for n in digits(facts)} | set(digits(facts))
        for n in dict.fromkeys(digits(flat)):
            if n not in known and n.lstrip("0") not in known and not (n.isdigit() and int(n) <= len(contract["files"])):
                rep.add("P1", "number-unsourced", "copy", f'"{n}" is in the piece but in no fact source or claim')
    elif re.search(r"\d", flat):
        rep.not_checked.append("numbers: no facts or claims declared, so no number was traced to a source")


def layout_map(img):
    """Where the ink is, independent of colour: distance from the slide's own background."""
    a = np.asarray(img.convert("RGB").resize((36, 45), Image.BOX), dtype=float)
    d = np.abs(a - np.median(a.reshape(-1, 3), axis=0)).sum(axis=2)
    d = np.asarray(Image.fromarray(np.uint8(np.clip(d, 0, 255))).resize((18, 22), Image.BOX), dtype=float)
    return (d - d.mean()) / (d.std() or 1)


def check_sequence(rep, images):
    if len(images) < 4:
        return
    maps = [layout_map(i) for i in images]
    pairs = [float((maps[i] * maps[j]).mean()) for i in range(len(maps)) for j in range(i + 1, len(maps))]
    inner = maps[1:-1]
    body = [float((inner[i] * inner[j]).mean()) for i in range(len(inner)) for j in range(i + 1, len(inner))] or pairs
    rep.info["layout_similarity"] = {"all": round(float(np.mean(pairs)), 2), "inner_slides": round(float(np.mean(body)), 2)}
    if np.mean(body) > 0.62:
        rep.add("P1", "same-composition", "sequence", f"inner slides share one layout (similarity {np.mean(body):.2f}); "
                "legitimate for a recurring template, otherwise recompose")


def upscale_lattice(img):
    """A blown-up bitmap keeps its grid at two blurs; compression beats only under the wide one, film grain only under the narrow one."""
    img, soft = _soft_regions(img)
    if soft is None:
        return 0.0, 0.0
    return min(_lattice_score(img, soft, 1.6), _lattice_score(img, soft, .8))


def lattice(img, blur):
    """(strength, cell px) of a regular grid in the soft areas: what a tiny bitmap leaves when it is blown up.

    A real blur or a gradient has no grid, so it stays near zero. Calibrated on one published defect (0.12) against
    171 other images, where the highest was 0.054. Cells of 8 and 16 px are skipped: JPEG makes those by itself.
    """
    img, soft = _soft_regions(img)
    return (0.0, 0.0) if soft is None else _lattice_score(img, soft, blur)


def _box(a, r):
    c = np.pad(np.pad(a, r, mode="edge").cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    k = 2 * r + 1
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / k ** 2


def _soft_regions(img):
    if img.width > 1400:
        img = img.resize((img.width // 2, img.height // 2), Image.BOX)
    raw = np.asarray(img.convert("RGB"), dtype=float)
    dx = np.abs(np.diff(raw, axis=1)).max(2)[:-1]
    dy = np.abs(np.diff(raw, axis=0)).max(2)[:, :-1]

    steep = np.maximum(dx, dy)
    # A zero count in the 13x13 window is exactly the complement of a
    # binary maximum filter. Reuse this blur-independent mask for both passes.
    soft = _box(steep > 40, 6) == 0
    soft &= _box(steep * soft, 20) > .8
    return img, soft if soft.mean() >= .1 else None


def _lattice_score(img, soft, blur):
    light = np.asarray(img.convert("L").filter(ImageFilter.GaussianBlur(blur)), dtype=float)
    cells, power = np.arange(6, 41, .1), []
    for grad, axis in ((np.abs(np.diff(light, axis=1))[:-1], 0), (np.abs(np.diff(light, axis=0))[:, :-1], 1)):
        rel, n = np.where(soft, grad / (_box(grad, 24) + .3), 0), soft.sum(axis)
        ok = n > 60
        if ok.sum() < 300:
            return 0.0, 0.0
        line = np.where(ok, rel.sum(axis) / np.maximum(n, 1), 0)
        line = np.where(ok, line - line[ok].mean(), 0)
        wave = np.abs(np.exp(-2j * np.pi * np.arange(len(line))[None] / cells[:, None]) @ line) ** 2
        power.append(wave / ((line ** 2).sum() * ok.sum() + 1e-9))
    both = np.sqrt(power[0] * np.maximum.reduce([np.roll(power[1], k) for k in range(-2, 3)]))
    both[(np.abs(cells - 8) < .4) | (np.abs(cells - 16) < .4)] = 0
    top = int(np.argmax(both))
    return float(both[top]), float(cells[top])


def open_exports(rep, contract, base):
    images, size = [], tuple(contract["size"])
    hashes = {}
    for f in contract["files"]:
        p = base / f
        try:
            with Image.open(p) as im:
                im.load()
                fmt, quant = im.format, getattr(im, "quantization", None)
                if im.mode in ("RGBA", "LA") or "transparency" in im.info:
                    if np.asarray(im.convert("RGBA"))[..., 3].min() < 255 and not contract.get("transparent"):
                        rep.add("P1", "transparent", f, "has transparent pixels; the platform chooses the background")
                img = im.convert("RGB")
        except (OSError, ValueError) as exc:
            rep.add("P0", "file-unusable", f, str(exc).splitlines()[0][:120])
            images.append(None)
            continue
        if img.size != size and img.size != (size[0] * 2, size[1] * 2):
            rep.add("P0", "wrong-size", f, f"{img.size[0]}x{img.size[1]}, expected {size[0]}x{size[1]}")
        if np.asarray(img).std() < 3:
            rep.add("P0", "blank", f, "the image is a flat colour")
        if fmt == "JPEG" and quant and np.mean(quant[0]) > 25:
            rep.add("P1", "over-compressed", f, "JPEG compression is strong enough to show")
        strength, cell = upscale_lattice(img)
        if strength > .08:
            rep.add("P1", "upscaled-image", f, f"a soft area shows a grid of {cell:.0f} px cells: a small image was blown up; "
                    "use a larger original, or accept it with a reason if the pixels are the idea")
        digest = hashlib.sha256(p.read_bytes()).hexdigest()
        if digest in hashes:
            rep.add("P0", "duplicate", f, f"same file as {hashes[digest]}")
        hashes[digest] = f
        images.append(img)
    rep.info["sha256"] = {v: k for k, v in hashes.items()}
    return images


def proofs(images, files, out):
    """Phone-width strip (1:1, no shrinking below what a reader sees) and the cover as a grid thumbnail."""
    live = [(f, i) for f, i in zip(files, images) if i]
    if not live:
        return []
    out.mkdir(parents=True, exist_ok=True)
    tiles = [i.resize((MOBILE, round(i.height * MOBILE / i.width)), Image.LANCZOS) for _, i in live]
    made, per = [], 4
    for n in range(0, len(tiles), per):
        row = tiles[n:n + per]
        sheet = Image.new("RGB", (len(row) * (MOBILE + 12) + 12, max(t.height for t in row) + 24), "#8a8a8a")
        for k, t in enumerate(row):
            sheet.paste(t, (12 + k * (MOBILE + 12), 12))
        p = out / f"phone-{n // per + 1}.png"
        sheet.save(p)
        made.append(str(p))
    cover = live[0][1]
    w = min(cover.width, round(cover.height * 3 / 4))
    crop = cover.crop(((cover.width - w) // 2, 0, (cover.width + w) // 2, min(cover.height, round(w * 4 / 3)))).resize((124, 165), Image.LANCZOS)
    grid = Image.new("RGB", (3 * 126, 165), "#ffffff")
    ImageDraw.Draw(grid).rectangle((0, 0, 377, 165), fill="#d9d9d9")
    grid.paste(crop, (126, 0))
    grid.save(out / "grid-thumb.png")
    return [*made, str(out / "grid-thumb.png")]


def audit_source(rep, contract, base, export):
    """Render the editable master, audit the live DOM and pixels. Returns the fresh renders or None."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        rep.info["renderer"] = [{"renderer": "playwright", "ok": False, "why": "not installed for this Python"}]
        return None
    source, log, renders, copy = base / contract["source"], [], [], []
    with sync_playwright() as pw:
        browser = launch(pw, log)
        rep.info["renderer"] = log
        if not browser:
            return None
        w, h = contract["size"]
        one = contract.get("selector") in (None, "", "body", "html")  # a page-sized piece must fill the canvas exactly
        view = {"width": w, "height": h} if one else {"width": max(w, 1280), "height": max(h, 900)}
        ctx = browser.new_context(viewport=view, reduced_motion="reduce")
        page, failed = ctx.new_page(), []
        page.on("requestfailed", lambda r: failed.append((r.resource_type, r.url)))
        page.on("response", lambda r: failed.append((r.request.resource_type, r.url)) if r.status >= 400 else None)
        page.goto(source.resolve().as_uri(), wait_until="load", timeout=45000)
        try:
            page.wait_for_load_state("networkidle", timeout=8000)
        except Exception:
            pass
        page.add_style_tag(content=FREEZE)
        page.evaluate("document.fonts.ready.then(() => 1)")
        page.wait_for_timeout(250)
        for kind, url in dict.fromkeys(failed):
            rep.add("P0" if kind in ("font", "stylesheet", "image") else "P1", "asset-failed", contract["source"], f"{kind}: {url[:110]}")
        slides = page.query_selector_all(contract.get("selector") or "body")
        if len(slides) != len(contract["files"]):
            rep.add("P0", "count-mismatch", contract["source"], f'{len(slides)} elements match {contract.get("selector")!r}, {len(contract["files"])} files listed')
        faces = page.evaluate("[...document.fonts].filter(f => f.status === 'loaded').map(f => f.family.replace(/[\"']/g, ''))")
        pages = [s.evaluate(JS_COLLECT) for s in slides]
        cdp = ctx.new_cdp_session(page)
        cdp.send("DOM.enable")
        cdp.send("CSS.enable")
        root = cdp.send("DOM.getDocument", {"depth": 0})["root"]["nodeId"]
        ids = cdp.send("DOM.querySelectorAll", {"nodeId": root, "selector": "[data-gate-id]"})["nodeIds"]
        order = page.evaluate("[...document.querySelectorAll('[data-gate-id]')].map(e => e.dataset.gateId)")
        used = {g: cdp.send("CSS.getPlatformFontsForNode", {"nodeId": n})["fonts"] for g, n in zip(order, ids)}
        shots = [np.asarray(Image.open(__import__("io").BytesIO(s.screenshot())).convert("RGB")) for s in slides]
        page.add_style_tag(content=HIDE_TEXT)
        bares = [np.asarray(Image.open(__import__("io").BytesIO(s.screenshot())).convert("RGB")) for s in slides]
        for n, (data, shot, bare) in enumerate(zip(pages, shots, bares)):
            where = contract["files"][n] if n < len(contract["files"]) else f"slide {n + 1}"
            check_fonts(rep, where, data["texts"], used, faces, contract.get("fonts"))
            check_geometry(rep, where, data, contract.get("kind"))
            if shot.shape == bare.shape:
                check_pixels(rep, where, data, shot, bare)
            groups = {}
            for t in data["texts"]:
                groups.setdefault(t["family"], set()).update(c for c in t["text"] if ord(c) > 126)
                if t["ok"]:
                    rep.exempt.append(f'{where}: "{t["text"][:40]}" ({t["ok"]})')
            items = [[f, "".join(sorted(c))] for f, c in groups.items() if c]
            for (fam, _), bad in zip(items, page.evaluate(JS_TOFU, items)):
                if bad:
                    rep.add("P0", "missing-glyph", where, f"{fam.split(',')[0]}: {' '.join(f'U+{ord(c):04X}' for c in bad)} is drawn as an empty box")
            copy.append(" ".join(t["text"] for t in data["texts"]))
            renders.append(Image.fromarray(shot))
        if any(re.search(r"^https?://", u) for u in page.evaluate("performance.getEntriesByType('resource').map(r => r.name)")):
            rep.add("P2", "remote-assets", contract["source"], "the master depends on the network; package fonts and images with it")
        if len(pages) == 1 or all(p["w"] for p in pages):
            for n, p in enumerate(pages):
                if [round(p["w"]), round(p["h"])] != contract["size"]:
                    rep.add("P0", "wrong-size", f"slide {n + 1}", f'{p["w"]:.0f}x{p["h"]:.0f} in the master')
        browser.close()
    if export:
        for f, img in zip(contract["files"], renders):
            (base / f).parent.mkdir(parents=True, exist_ok=True)
            img.save(base / f)
    check_copy(rep, " \n ".join(copy), contract, base)
    return renders


def inspect(path, export=False):
    contract, base, rep = json.loads(path.read_text(encoding="utf-8-sig")), path.parent, Report()
    if not contract.get("files") or len(contract.get("size", [])) != 2:
        raise ValueError("gate.json needs `files` and `size`")
    renders = None
    measured = True
    if contract.get("source"):
        renders = audit_source(rep, contract, base, export)
        if renders is None:
            measured = False
            rep.not_checked.append("fonts, glyphs, clipping, collisions, contrast, copy: no browser could open the master")
    else:
        rep.not_checked.append("fonts, glyphs, clipping, collisions, contrast, copy: no HTML master, so a reviewer must read them off the pixels, "
                               "and say whether any text touches the artwork")
    rep.group()
    images = open_exports(rep, contract, base)
    for f, img, fresh in zip(contract["files"], images, renders or []):
        if img is not None:
            a, b = (np.asarray(i.convert("RGB").resize((270, 338), Image.BOX), dtype=float) for i in (img, fresh))
            if np.abs(a - b).mean() > 4 or (np.abs(a - b).max(axis=2) > 60).mean() > 0.004:
                rep.add("P0", "stale-export", f, "the exported file does not match the current master")
    check_sequence(rep, [i for i in images if i])
    rep.info["proofs"] = proofs(images, contract["files"], base / "proof")
    rep.info["measured"] = measured
    return contract, base, rep


# ---------------------------------------------------------------- release

def check_review(contract, base, rep):
    """The review must exist, judge these exact files, and carry evidence. A score never buys out a P0."""
    level, why, limits = contract.get("level", "standard"), [], []
    concept = contract.get("concept") or {}
    if level != "quick":
        if len(concept.get("thesis", "").split()) < 6 or len([r for r in concept.get("rejected", []) if len(r.split()) >= 4]) < (2 if level == "high" else 1):
            why.append("concept: state the thesis and the routes you rejected")
        if len(concept.get("specific_because", "").split()) < 6:
            why.append("concept: say what would break if the subject or brand were swapped")
    if level == "quick":
        return why, ["no design review (quick level)"], None
    rp = base / (contract.get("review") or "review.json")
    if not rp.is_file():
        return [*why, f"review: {rp.name} does not exist"], limits, None
    review = json.loads(rp.read_text(encoding="utf-8-sig"))
    who = review.get("reviewer")
    if who not in ("independent-agent", "other-model", "human", "self"):
        why.append("review: `reviewer` must be independent-agent, other-model, human or self")
    if who == "self":
        (why if level == "high" else limits).append("the maker reviewed its own work; no independent review happened")
    # One review is the budget at standard: without a P0, the maker may fix what was found and say so, file by file.
    seen, now = review.get("sha256") or {}, rep.info["sha256"]
    fixes = [x for x in contract.get("fixed_after_review", []) if x.get("file") and len(x.get("fix", "").split()) >= 5]
    if seen != now:
        changed = sorted(k for k in now if seen.get(k) != now[k])
        silent = [k for k in changed if k not in {x["file"] for x in fixes}]
        if not seen or set(seen) != set(now) or level == "high" or any(f.get("severity") == "P0" for f in review.get("findings", [])):
            why.append("review: it judged different files from the ones being delivered (sha256 differs or is missing)")
        elif silent:
            why.append(f"review: it judged different files: {', '.join(silent)} changed after it; say what was fixed in `fixed_after_review` of gate.json, or have it judged again")
        else:
            limits.append(f"changed by the maker after the review, measured but not judged again: {', '.join(changed)}")
    else:
        fixes = []  # nothing changed, so nothing was fixed
    # The maker answers in its own file: whoever made the piece never edits what the reviewer wrote.
    kept = [a for a in contract.get("accepted", []) if len(a.get("finding", "")) >= 8 and len(a.get("reason", "").split()) >= 5]
    for f in review.get("findings", []):
        state, text = f.get("status", "open"), f.get("what", "")[:80]
        if f.get("severity") == "P0" and state != "fixed":
            why.append(f"review P0 open: {text}")
        if f.get("severity") == "P1" and state != "fixed":
            reason = next((a["reason"] for a in kept if a["finding"].lower() in f.get("what", "").lower()), None)
            fix = next((x for x in fixes if len(x.get("finding", "")) >= 8 and x["finding"].lower() in f.get("what", "").lower()), None)
            if fix:
                limits.append(f"the reviewer raised a P1 and the maker says it is fixed: {text} ({fix['fix']})")
            elif reason:
                limits.append(f"the reviewer raised a P1 and the maker kept it: {text} (reason: {reason})")
            else:
                why.append(f"review P1 open: {text} (fix it, or quote it in `accepted` of gate.json with a reason)")
    scores, total = review.get("scores", {}), 0.0
    weights = {**RUBRIC, **(contract.get("weights") or {})}
    if sum(weights.values()) != 100:
        why.append("rubric weights must add up to 100")
    for key, weight in weights.items():
        s = scores.get(key) or {}
        value = s.get("score")
        if weight and not isinstance(value, (int, float)):
            why.append(f"review: no score for {key}")
            continue
        if weight and value >= 0.8 and len(str(s.get("evidence", "")).split()) < 8:
            why.append(f"review: {key} scored {value} without concrete evidence")
        total += weight * min(max(value or 0, 0), 1)
    if rep.not_checked and not review.get("by_eye"):
        why.append("review: `by_eye` must say how the checks the tool could not run were covered")
    total = round(total)
    if scores and total < 80 and not any(f.get("severity") in ("P0", "P1") for f in review.get("findings", [])):
        why.append(f"review contradicts itself: {total} points and no P0 or P1 that explains what is missing")
    floor = contract.get("min_score", 80 if level == "high" else 70)
    if total < floor:
        why.append(f"review score {total} is below {floor}")
    return why, limits, total


def release(path):
    contract, base, rep = inspect(path)
    why, limits, score = check_review(contract, base, rep)
    why = [f'{f["severity"]} {f["code"]} · {f["where"]}: {f["what"]}' for f in rep.findings if f["severity"] == "P0"] + why
    accepted = {a.get("code"): a.get("reason", "") for a in contract.get("accepted", [])}
    for f in rep.findings:
        if f["severity"] == "P1":
            if len(accepted.get(f["code"], "").split()) < 5:
                why.append(f'P1 {f["code"]} · {f["where"]}: {f["what"]} (fix it or give a reason in `accepted`)')
            else:
                limits.append(f'measured P1 kept on purpose: {f["code"]} · {f["where"]} (reason: {accepted[f["code"]]})')
    if not rep.info["measured"]:
        limits.append("the master could not be rendered here, so the DOM checks did not run")
    verdict = "BLOCKED" if why else "RELEASED_WITH_LIMITS" if limits or rep.not_checked else "RELEASED"
    out = {"verdict": verdict, "why": why, "limits": limits + rep.not_checked, "score": score,
           "score_reference": 90, "score_note": "a model's score is an opinion with evidence, not proof of excellence", **rep.data()}
    (base / "release.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return out


def doctor(fonts):
    log, result = [], {}
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            browser = launch(pw, log)
            if browser:
                page = browser.new_page()
                page.set_content("<p>ok</p>")
                probe = ("f => { const c = document.createElement('canvas').getContext('2d'), s = 'mmmmmmlliWQ@#0189'; "
                         "const w = x => { c.font = `72px ${x}`; return c.measureText(s).width }; "
                         "return ['monospace', 'serif', 'sans-serif'].some(g => w(`'${f}', ${g}`) !== w(g)) }")
                result["fonts_installed_here"] = {f: page.evaluate(probe, f) for f in fonts}
                browser.close()
    except ImportError:
        log.append({"renderer": "playwright", "ok": False, "why": "not installed for this Python"})
    result = {"can_render": any(x["ok"] for x in log), "tried": log, **result}
    working = next((x for x in log if x["ok"]), None)
    if working and not log[0]["ok"]:
        result["note"] = f'the default browser is broken; use "{working["renderer"]}". Same engine, so no quality is lost.'
        opts = dict(browser_candidates()).get(working["renderer"], {})
        result["launch_with"] = opts
    return result


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("doctor")
    d.add_argument("--font", action="append", default=[])
    for name in ("inspect", "release"):
        p = sub.add_parser(name)
        p.add_argument("contract", type=Path)
        if name == "inspect":
            p.add_argument("--export", action="store_true", help="write the fresh renders to `files`")
    a = ap.parse_args()
    if a.cmd == "doctor":
        r = doctor(a.font)
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 0 if r["can_render"] else 2
    try:
        if a.cmd == "release":
            r = release(a.contract)
            print(json.dumps(r, ensure_ascii=False, indent=1))
            return 1 if r["verdict"] == "BLOCKED" else 0
        _, _, rep = inspect(a.contract, a.export)
    except (KeyError, OSError, ValueError, TypeError) as exc:
        print(f"BLOCKED: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(rep.data(), ensure_ascii=False, indent=1))
    return 2 if not rep.info["measured"] else 1 if rep.count("P0") else 0


if __name__ == "__main__":
    raise SystemExit(main())
