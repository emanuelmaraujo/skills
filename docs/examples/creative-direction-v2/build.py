"""Campo Aberto — Flagship V2 Campaign Showcase (Sol de Corte).
Reproduces Static Story (1080x1920), 4:5 Feed Ad (1080x1350), Animated Story (540x960 @ 24fps, 8s H.264+AAC),
and labeled 6-frame review contact sheet using HTML/CSS/SVG + Playwright Chrome + FFmpeg.
"""
import argparse
import base64
import math
import struct
import subprocess
import tempfile
import wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"

def b64_uri(path: Path) -> str:
    return "data:image/jpeg;base64," + base64.b64encode(path.read_bytes()).decode("ascii")

FONT_LINK = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
    '<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,700;12..96,800'
    '&family=Instrument+Serif:ital@0;1&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">'
)

GRAIN_CSS = (
    "background-image: url(\"data:image/svg+xml,%3Csvg viewBox='0 0 240 240' xmlns='http://www.w3.org/2000/svg'%3E"
    "%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='3' stitchTiles='stitch'/%3E"
    "%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E\");"
)

def make_story_static_html(hero_uri: str) -> str:
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
{FONT_LINK}
<style>
  :root {{
    --bone: #F7F1E3;
    --mist: #DCE6FA;
    --sun: #FFB273;
    --deep: #071949;
    --orange: #D9531E;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1080px; height: 1920px; overflow: hidden;
    background: var(--deep);
    font-family: 'Plus Jakarta Sans', sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  .stage {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; }}
  .photo {{
    position: absolute; inset: 0; width: 100%; height: 100%;
    object-fit: cover; object-position: center center; transform: scale(1.015);
  }}
  /* Smooth atmospheric veil cleaning upper sky + deepening natural lower-left shadow */
  .vignette {{
    position: absolute; inset: 0; pointer-events: none;
    background:
      linear-gradient(180deg, rgba(7, 30, 96, 0.56) 0%, rgba(7, 30, 96, 0.18) 20%, transparent 38%),
      radial-gradient(ellipse 68% 48% at 24% 72%, rgba(4, 14, 48, 0.74) 0%, rgba(4, 14, 48, 0.28) 62%, transparent 100%),
      linear-gradient(0deg, rgba(5, 14, 42, 0.74) 0%, transparent 22%);
  }}
  .grain {{
    position: absolute; inset: 0; opacity: 0.042; mix-blend-mode: overlay; pointer-events: none;
    {GRAIN_CSS}
  }}
  .topbar {{
    position: absolute; top: 218px; left: 78px; right: 78px;
    color: var(--bone);
  }}
  .brand {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 700; font-size: 31px; letter-spacing: -0.015em;
  }}
  .headline-wrap {{
    position: absolute; top: 282px; left: 74px; width: 930px;
  }}
  .headline {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 800; font-size: 142px; line-height: 0.92;
    letter-spacing: -0.036em; word-spacing: 0.07em; color: var(--bone);
  }}
  .headline .line2 {{ display: block; margin-top: 8px; word-spacing: 0.04em; }}
  .headline em {{
    font-family: 'Instrument Serif', serif;
    font-style: italic; font-weight: 400; font-size: 164px;
    letter-spacing: -0.018em; line-height: 0.82; padding-left: 8px;
  }}
  .offer-col {{
    position: absolute; left: 78px; top: 966px; width: 470px; color: var(--bone);
  }}
  .hairline {{ width: 76px; height: 2px; background: var(--sun); margin-bottom: 26px; }}
  .product-name {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 700; font-size: 36px; line-height: 1.15; letter-spacing: -0.02em;
  }}
  .product-sub {{
    margin-top: 10px; font-size: 26px; line-height: 1.35; color: var(--mist);
  }}
  .price-block {{
    margin-top: 44px; display: flex; align-items: baseline; gap: 8px; color: var(--sun);
  }}
  .currency {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 700; font-size: 42px; transform: translateY(-48px);
  }}
  .amount {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 800; font-size: 144px; line-height: 0.85;
    letter-spacing: -0.055em; font-variant-numeric: tabular-nums;
  }}
  .cents {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 700; font-size: 62px; transform: translateY(-46px);
  }}
  .terms {{
    margin-top: 26px; font-size: 26px; line-height: 1.38; font-weight: 500;
    color: rgba(247, 241, 227, 0.92); max-width: 410px;
  }}
  .cta {{
    margin-top: 42px; display: inline-flex; align-items: center; justify-content: center;
    gap: 16px; min-width: 344px; padding: 23px 40px; border-radius: 999px;
    background: var(--bone); color: var(--deep);
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 700; font-size: 31px; letter-spacing: -0.015em;
    box-shadow: 0 18px 42px rgba(4, 12, 38, 0.36);
  }}
  .cta-dot {{ width: 12px; height: 12px; border-radius: 50%; background: var(--orange); }}
</style>
</head>
<body>
  <div class="stage">
    <img class="photo" src="{hero_uri}" alt="">
    <div class="vignette"></div>
    <header class="topbar"><div class="brand">Campo Aberto</div></header>
    <section class="headline-wrap">
      <h1 class="headline">Sol alto.<span class="line2">Água <em>fria.</em></span></h1>
    </section>
    <section class="offer-col">
      <div class="hairline"></div>
      <div class="product-name">Garrafa térmica<br>600 mL</div>
      <div class="product-sub">Tampa de rosca preta<br>Acabamento fosco laranja</div>
      <div class="price-block">
        <span class="currency">R$</span><span class="amount">89</span><span class="cents">,90</span>
      </div>
      <p class="terms">Até 15/12/2026,<br>enquanto durar o estoque.</p>
      <div class="cta"><span class="cta-dot"></span>Confira a oferta</div>
    </section>
    <div class="grain"></div>
  </div>
</body>
</html>
"""

def make_feed_ad_html(hero_uri: str) -> str:
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
{FONT_LINK}
<style>
  :root {{
    --bone: #F7F1E3;
    --mist: #DCE6FA;
    --sun: #FFB273;
    --deep: #071949;
    --orange: #D9531E;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1080px; height: 1350px; overflow: hidden;
    background: var(--deep);
    font-family: 'Plus Jakarta Sans', sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  .stage {{ position: relative; width: 1080px; height: 1350px; overflow: hidden; }}
  .photo {{
    position: absolute; inset: 0; width: 100%; height: 100%;
    object-fit: cover; object-position: 62% 78%; transform: scale(1.04);
  }}
  .vignette {{
    position: absolute; inset: 0; pointer-events: none;
    background:
      linear-gradient(180deg, rgba(6, 24, 78, 0.44) 0%, rgba(6, 24, 78, 0.08) 28%, transparent 48%),
      radial-gradient(ellipse 68% 58% at 22% 72%, rgba(4, 14, 48, 0.78) 0%, rgba(4, 14, 48, 0.34) 60%, transparent 100%),
      linear-gradient(0deg, rgba(5, 14, 42, 0.74) 0%, transparent 22%);
  }}
  .grain {{
    position: absolute; inset: 0; opacity: 0.042; mix-blend-mode: overlay; pointer-events: none;
    {GRAIN_CSS}
  }}
  .brand {{
    position: absolute; top: 74px; left: 78px;
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 700; font-size: 30px; letter-spacing: -0.015em; color: var(--bone);
  }}
  .headline-wrap {{
    position: absolute; top: 136px; left: 74px; width: 720px;
  }}
  .headline {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 800; font-size: 128px; line-height: 0.91;
    letter-spacing: -0.038em; word-spacing: 0.07em; color: var(--bone);
  }}
  .headline .line2 {{ display: block; margin-top: 6px; word-spacing: 0.04em; }}
  .headline em {{
    font-family: 'Instrument Serif', serif;
    font-style: italic; font-weight: 400; font-size: 148px;
    letter-spacing: -0.018em; line-height: 0.82; padding-left: 6px;
  }}
  .offer-col {{
    position: absolute; left: 78px; bottom: 86px; width: 470px; color: var(--bone);
  }}
  .hairline {{ width: 72px; height: 2px; background: var(--sun); margin-bottom: 22px; }}
  .product-name {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 700; font-size: 34px; line-height: 1.15; letter-spacing: -0.02em;
  }}
  .product-sub {{
    margin-top: 8px; font-size: 25px; line-height: 1.35; color: var(--mist);
  }}
  .price-block {{
    margin-top: 34px; display: flex; align-items: baseline; gap: 7px; color: var(--sun);
  }}
  .currency {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 700; font-size: 38px; transform: translateY(-44px);
  }}
  .amount {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 800; font-size: 132px; line-height: 0.85;
    letter-spacing: -0.055em; font-variant-numeric: tabular-nums;
  }}
  .cents {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 700; font-size: 56px; transform: translateY(-42px);
  }}
  .terms {{
    margin-top: 20px; font-size: 24px; line-height: 1.36; font-weight: 500;
    color: rgba(247, 241, 227, 0.92); max-width: 400px;
  }}
  .cta {{
    margin-top: 32px; display: inline-flex; align-items: center; justify-content: center;
    gap: 14px; min-width: 326px; padding: 20px 36px; border-radius: 999px;
    background: var(--bone); color: var(--deep);
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 700; font-size: 29px; letter-spacing: -0.015em;
    box-shadow: 0 16px 38px rgba(4, 12, 38, 0.36);
  }}
  .cta-dot {{ width: 11px; height: 11px; border-radius: 50%; background: var(--orange); }}
</style>
</head>
<body>
  <div class="stage">
    <img class="photo" src="{hero_uri}" alt="">
    <div class="vignette"></div>
    <div class="brand">Campo Aberto</div>
    <section class="headline-wrap">
      <h1 class="headline">Sol alto.<span class="line2">Água <em>fria.</em></span></h1>
    </section>
    <section class="offer-col">
      <div class="hairline"></div>
      <div class="product-name">Garrafa térmica 600 mL</div>
      <div class="product-sub">Tampa de rosca preta · Laranja fosco</div>
      <div class="price-block">
        <span class="currency">R$</span><span class="amount">89</span><span class="cents">,90</span>
      </div>
      <p class="terms">Até 15/12/2026,<br>enquanto durar o estoque.</p>
      <div class="cta"><span class="cta-dot"></span>Confira a oferta</div>
    </section>
    <div class="grain"></div>
  </div>
</body>
</html>
"""

def make_motion_html(hero_uri: str, macro_uri: str) -> str:
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
{FONT_LINK}
<style>
  :root {{
    --bone: #F7F1E3;
    --mist: #DCE6FA;
    --sun: #FFB273;
    --deep: #071949;
    --orange: #D9531E;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 540px; height: 960px; overflow: hidden;
    background: var(--deep);
    font-family: 'Plus Jakarta Sans', sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  .stage {{ position: relative; width: 540px; height: 960px; overflow: hidden; }}
  .scene {{ position: absolute; inset: 0; width: 540px; height: 960px; overflow: hidden; visibility: hidden; }}
  .photo-macro {{
    position: absolute; inset: 0; width: 100%; height: 100%;
    object-fit: cover; transform-origin: 68% 60%; will-change: transform, filter;
  }}
  .photo-hero {{
    position: absolute; inset: 0; width: 100%; height: 100%;
    object-fit: cover; transform-origin: 69% 46%; will-change: transform, filter;
  }}
  .vig-macro {{
    position: absolute; inset: 0;
    background: linear-gradient(180deg, rgba(4, 14, 44, 0.50) 0%, transparent 46%, rgba(4, 14, 42, 0.44) 100%);
  }}
  .vig-hero {{
    position: absolute; inset: 0;
    background:
      linear-gradient(180deg, rgba(7, 30, 96, 0.56) 0%, rgba(7, 30, 96, 0.18) 20%, transparent 38%),
      radial-gradient(ellipse 68% 48% at 24% 72%, rgba(4, 14, 48, 0.74) 0%, rgba(4, 14, 48, 0.28) 62%, transparent 100%),
      linear-gradient(0deg, rgba(5, 14, 42, 0.74) 0%, transparent 22%);
  }}
  .grain {{
    position: absolute; inset: 0; opacity: 0.042; mix-blend-mode: overlay; pointer-events: none;
    {GRAIN_CSS}
  }}
  .topbar {{ position: absolute; top: 109px; left: 39px; color: var(--bone); }}
  .brand {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 700; font-size: 15.5px; letter-spacing: -0.015em;
  }}
  .mask-line {{ overflow: hidden; display: block; }}
  /* Scene 1: Immediate Macro Hook (0.00 - 2.35s) */
  .macro-copy {{
    position: absolute; top: 146px; left: 39px; width: 420px; color: var(--bone);
  }}
  .macro-title {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 800; font-size: 68px; line-height: 0.92; letter-spacing: -0.04em;
  }}
  .macro-title em {{
    font-family: 'Instrument Serif', serif;
    font-style: italic; font-weight: 400; font-size: 78px; letter-spacing: -0.015em;
  }}
  .macro-sub {{
    margin-top: 16px; font-size: 14.5px; line-height: 1.42; color: var(--mist); font-weight: 500;
  }}
  .cap-ring {{ position: absolute; inset: 0; pointer-events: none; }}
  /* Scene 2: Architectural Hero + Offer Settle (2.35 - 8.00s) */
  .headline-wrap {{ position: absolute; top: 141px; left: 37px; width: 465px; }}
  .headline {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 800; font-size: 71px; line-height: 0.92;
    letter-spacing: -0.036em; word-spacing: 0.07em; color: var(--bone);
  }}
  .headline em {{
    font-family: 'Instrument Serif', serif;
    font-style: italic; font-weight: 400; font-size: 82px;
    letter-spacing: -0.018em; line-height: 0.82; padding-left: 4px;
  }}
  .offer-col {{ position: absolute; left: 39px; top: 483px; width: 235px; color: var(--bone); }}
  .hairline {{
    width: 38px; height: 1.5px; background: var(--sun); margin-bottom: 13px;
    transform-origin: left center;
  }}
  .product-name {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 700; font-size: 18px; line-height: 1.15; letter-spacing: -0.02em;
  }}
  .product-sub {{ margin-top: 5px; font-size: 13px; line-height: 1.35; color: var(--mist); }}
  .price-block {{
    margin-top: 22px; display: flex; align-items: baseline; gap: 4px; color: var(--sun);
  }}
  .currency {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 700; font-size: 21px; transform: translateY(-24px);
  }}
  .amount {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 800; font-size: 72px; line-height: 0.85;
    letter-spacing: -0.055em; font-variant-numeric: tabular-nums;
  }}
  .cents {{
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 700; font-size: 31px; transform: translateY(-23px);
  }}
  .terms {{
    margin-top: 13px; font-size: 13px; line-height: 1.38; font-weight: 500;
    color: rgba(247, 241, 227, 0.92);
  }}
  .cta {{
    margin-top: 21px; display: inline-flex; align-items: center; justify-content: center;
    gap: 8px; min-width: 172px; padding: 11.5px 20px; border-radius: 999px;
    background: var(--bone); color: var(--deep);
    font-family: 'Bricolage Grotesque', sans-serif;
    font-weight: 700; font-size: 15.5px; letter-spacing: -0.015em;
    box-shadow: 0 9px 21px rgba(4, 12, 38, 0.36);
  }}
  .cta-dot {{ width: 6px; height: 6px; border-radius: 50%; background: var(--orange); }}
</style>
</head>
<body>
<div class="stage">
  <!-- ACT 1: MAGNETIC MACRO HOOK (0.00 - 2.35s) -->
  <div id="s1" class="scene">
    <img id="s1-photo" class="photo-macro" src="{macro_uri}" alt="">
    <div class="vig-macro"></div>
    <!-- Subtle upper-right arc framing the cap handle cleanly with zero text collision -->
    <svg class="cap-ring" viewBox="0 0 540 960">
      <path id="s1-arc" d="M 332 332 A 188 188 0 0 1 520 388" fill="none" stroke="#FFB273" stroke-width="1.6" stroke-linecap="round" stroke-dasharray="220" stroke-dashoffset="220" opacity="0.80"/>
    </svg>
    <header id="s1-top" class="topbar"><div class="brand">Campo Aberto</div></header>
    <section class="macro-copy">
      <div class="macro-title">
        <span class="mask-line"><span id="s1-l1" style="display:inline-block">Giro</span></span>
        <span class="mask-line"><span id="s1-l2" style="display:inline-block"><em>firme.</em></span></span>
      </div>
      <p id="s1-sub" class="macro-sub">Tampa de rosca preta.<br>Garrafa térmica fosca de 600 mL.</p>
    </section>
  </div>

  <!-- ACT 2 & 3: ARCHITECTURAL HERO PULLBACK + OFFER SETTLE & 2.60s HOLD (2.35 - 8.00s) -->
  <div id="s2" class="scene">
    <img id="s2-photo" class="photo-hero" src="{hero_uri}" alt="">
    <div class="vig-hero"></div>
    <header class="topbar"><div class="brand">Campo Aberto</div></header>
    <section class="headline-wrap">
      <h1 class="headline">
        <span class="mask-line"><span id="s2-h1" style="display:inline-block">Sol alto.</span></span>
        <span class="mask-line" style="margin-top:4px"><span id="s2-h2" style="display:inline-block">Água <em>fria.</em></span></span>
      </h1>
    </section>
    <section class="offer-col">
      <div id="s2-line" class="hairline"></div>
      <div id="s2-prod">
        <div class="product-name">Garrafa térmica<br>600 mL</div>
        <div class="product-sub">Tampa de rosca preta<br>Acabamento fosco laranja</div>
      </div>
      <div id="s2-price" class="price-block">
        <span class="currency">R$</span><span class="amount">89</span><span class="cents">,90</span>
      </div>
      <p id="s2-terms" class="terms">Até 15/12/2026,<br>enquanto durar o estoque.</p>
      <div id="s2-cta" class="cta"><span class="cta-dot"></span>Confira a oferta</div>
    </section>
  </div>

  <div class="grain"></div>
</div>

<script>
const clamp = (v, a=0, b=1) => Math.max(a, Math.min(b, v));
const prog = (t, start, dur) => clamp((t - start) / dur);
const expoOut = x => x >= 1 ? 1 : 1 - Math.pow(2, -10 * x);
const pow4Out = x => 1 - Math.pow(1 - x, 4);
const pow4In  = x => Math.pow(x, 4);
const pow3Out = x => 1 - Math.pow(1 - x, 3);

window.__seek = function(t) {{
  const cut = 2.35;
  const s1 = document.getElementById('s1');
  const s2 = document.getElementById('s2');
  const in1 = t < cut;
  s1.style.visibility = in1 ? 'visible' : 'hidden';
  s2.style.visibility = in1 ? 'hidden' : 'visible';

  if (in1) {{
    // Frame 0 already alive: tactile push-in settle (0..0.75s), crisp hold, then accelerated Z-backward pull-out (1.92..2.35s)
    const land = expoOut(prog(t, 0.0, 0.75));
    const pull = pow4In(prog(t, 1.92, 0.43));
    const scale = 1.11 - 0.08 * land - 0.16 * pull;
    const blur = 5.5 * pull;
    document.getElementById('s1-photo').style.transform = `scale(${{scale.toFixed(4)}})`;
    document.getElementById('s1-photo').style.filter = blur > 0.1 ? `blur(${{blur.toFixed(2)}}px)` : 'none';

    const arcP = expoOut(prog(t, 0.28, 0.65));
    const exit = pow4In(prog(t, 1.95, 0.34));
    document.getElementById('s1-arc').setAttribute('stroke-dashoffset', (220 * (1 - arcP)).toFixed(1));
    document.getElementById('s1-arc').setAttribute('opacity', (0.80 * (1 - exit)).toFixed(3));

    const l1 = pow4Out(prog(t, 0.0, 0.44));
    const l2 = pow4Out(prog(t, 0.09, 0.46));
    const ls = pow3Out(prog(t, 0.24, 0.42));
    document.getElementById('s1-l1').style.transform = `translateY(${{((1 - l1) * 70).toFixed(2)}}px)`;
    document.getElementById('s1-l1').style.opacity = (clamp(l1 * 1.6) * (1 - exit)).toFixed(3);
    document.getElementById('s1-l2').style.transform = `translateY(${{((1 - l2) * 70).toFixed(2)}}px)`;
    document.getElementById('s1-l2').style.opacity = (clamp(l2 * 1.6) * (1 - exit)).toFixed(3);
    document.getElementById('s1-sub').style.transform = `translateY(${{((1 - ls) * 16).toFixed(2)}}px)`;
    document.getElementById('s1-sub').style.opacity = (ls * (1 - exit)).toFixed(3);
    document.getElementById('s1-top').style.opacity = (pow3Out(prog(t, 0.0, 0.25)) * (1 - exit)).toFixed(3);
  }} else {{
    const lt = t - cut;
    // Matched Z-backward velocity across seam: enters at 1.28 pulling back to 1.015 (power4.out), then DEAD STILL
    const arrive = pow4Out(prog(lt, 0.0, 0.52));
    const scale = 1.28 - 0.265 * arrive;
    const blur = 5.5 * (1 - arrive);
    document.getElementById('s2-photo').style.transform = `scale(${{scale.toFixed(4)}})`;
    document.getElementById('s2-photo').style.filter = blur > 0.1 ? `blur(${{blur.toFixed(2)}}px)` : 'none';

    // Act 2 Headline lands right after pull-back (0.06..0.62s -> t=2.41..2.97s), then holds through 0.55s dramatic pause
    const h1 = pow4Out(prog(lt, 0.06, 0.46));
    const h2 = pow4Out(prog(lt, 0.16, 0.48));
    document.getElementById('s2-h1').style.transform = `translateY(${{((1 - h1) * 74).toFixed(2)}}px)`;
    document.getElementById('s2-h1').style.opacity = clamp(h1 * 1.5).toFixed(3);
    document.getElementById('s2-h2').style.transform = `translateY(${{((1 - h2) * 74).toFixed(2)}}px)`;
    document.getElementById('s2-h2').style.opacity = clamp(h2 * 1.5).toFixed(3);

    // Act 3 Offer arrives in shadow after dramatic pause (lt=2.15s -> t=4.50s), fully locked dead still by t=5.35s (2.65s hold!)
    const lineP = expoOut(prog(lt, 2.15, 0.36));
    document.getElementById('s2-line').style.transform = `scaleX(${{lineP.toFixed(4)}})`;

    const prodP = pow4Out(prog(lt, 2.22, 0.38));
    document.getElementById('s2-prod').style.opacity = prodP.toFixed(3);
    document.getElementById('s2-prod').style.transform = `translateY(${{((1 - prodP) * 16).toFixed(2)}}px)`;

    const priceP = expoOut(prog(lt, 2.34, 0.44));
    document.getElementById('s2-price').style.opacity = priceP.toFixed(3);
    document.getElementById('s2-price').style.transform = `translateY(${{((1 - priceP) * 22).toFixed(2)}}px)`;

    const termsP = pow3Out(prog(lt, 2.50, 0.32));
    document.getElementById('s2-terms').style.opacity = termsP.toFixed(3);

    const ctaP = expoOut(prog(lt, 2.58, 0.40));
    document.getElementById('s2-cta').style.opacity = ctaP.toFixed(3);
    document.getElementById('s2-cta').style.transform = `translateY(${{((1 - ctaP) * 14).toFixed(2)}}px)`;
  }}
}};
</script>
</body>
</html>
"""

def synthesize_audio(wav_path: Path, duration: float = 8.0, sr: int = 48000):
    n = int(sr * duration)
    samples = [0.0] * n
    freqs = [146.83, 220.0, 293.66, 329.63]
    for i in range(n):
        t = i / sr
        env = min(1.0, t / 0.45) * min(1.0, (duration - t) / 0.8)
        # Subtle duck during dramatic pause (3.95..4.48s)
        duck = 1.0 - 0.35 * math.exp(-((t - 4.22) / 0.24) ** 2)
        pad = sum(math.sin(2 * math.pi * f * t + k * 0.4) * (0.042 / (k + 1)) for k, f in enumerate(freqs))
        samples[i] += pad * env * duck

    def add_thump(t0, f_start, f_end, dur, amp):
        i0 = int(t0 * sr)
        m = int(dur * sr)
        phase = 0.0
        for j in range(m):
            if i0 + j >= n:
                break
            u = j / m
            f = f_start * ((f_end / f_start) ** u)
            phase += 2 * math.pi * f / sr
            e = math.exp(-u * 6.5) * (1 - math.exp(-u * 60))
            samples[i0 + j] += math.sin(phase) * e * amp

    def add_click(t0, amp):
        i0 = int(t0 * sr)
        m = int(0.06 * sr)
        for j in range(m):
            if i0 + j >= n:
                break
            u = j / m
            e = math.exp(-u * 18.0)
            sig = math.sin(2 * math.pi * 1850 * (j / sr)) * 0.55 + math.sin(2 * math.pi * 3420 * (j / sr)) * 0.45
            samples[i0 + j] += sig * e * amp

    def add_bell(t0, freq, dur, amp):
        i0 = int(t0 * sr)
        m = int(dur * sr)
        for j in range(m):
            if i0 + j >= n:
                break
            u = j / m
            e = math.exp(-u * 4.2) * min(1.0, j / (0.008 * sr))
            sig = math.sin(2 * math.pi * freq * (j / sr)) + 0.3 * math.sin(2 * math.pi * freq * 2.0 * (j / sr))
            samples[i0 + j] += sig * e * amp

    add_click(0.30, 0.22)                  # Opening cap-twist cue 1
    add_click(0.41, 0.18)                  # Opening cap-twist cue 2
    add_thump(2.35, 160, 44, 0.34, 0.34)   # Seam cut: Z-pullback impact
    add_thump(4.68, 122, 48, 0.28, 0.26)   # Offer arrival anchor
    add_bell(4.70, 587.33, 1.4, 0.14)      # Price arrival resonance
    add_bell(4.74, 880.00, 1.3, 0.08)

    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = bytearray()
        for s in samples:
            v = max(-0.95, min(0.95, s))
            frames.extend(struct.pack("<h", int(v * 32767)))
        wf.writeframes(bytes(frames))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chrome", default="C:/Program Files/Google/Chrome/Application/chrome.exe")
    parser.add_argument("--ffmpeg", default="ffmpeg")
    args = parser.parse_args()

    hero_uri = b64_uri(ASSETS / "hero-photo.jpg")
    macro_uri = b64_uri(ASSETS / "macro-cap.jpg")

    story_html = ROOT / "story.html"
    feed_html = ROOT / "feed-ad.html"
    motion_html = ROOT / "motion.html"
    story_html.write_text(make_story_static_html(hero_uri), encoding="utf-8")
    feed_html.write_text(make_feed_ad_html(hero_uri), encoding="utf-8")
    motion_html.write_text(make_motion_html(hero_uri, macro_uri), encoding="utf-8")

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=args.chrome, headless=True)

        # 1. Static Story (1080x1920)
        p1 = browser.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        p1.goto(story_html.as_uri(), wait_until="networkidle")
        p1.evaluate("document.fonts.ready")
        p1.wait_for_timeout(200)
        p1.screenshot(path=str(ROOT / "story.png"))
        p1.close()

        # 2. Feed Ad 4:5 (1080x1350)
        p2 = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
        p2.goto(feed_html.as_uri(), wait_until="networkidle")
        p2.evaluate("document.fonts.ready")
        p2.wait_for_timeout(200)
        p2.screenshot(path=str(ROOT / "feed-ad.png"))
        p2.close()

        # 3. Animated Story (540x960 @ 24fps, 8.00s = 192 frames)
        mp = browser.new_page(viewport={"width": 540, "height": 960}, device_scale_factor=1)
        mp.goto(motion_html.as_uri(), wait_until="networkidle")
        mp.evaluate("document.fonts.ready")
        mp.wait_for_timeout(200)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            for idx in range(192):
                mp.evaluate(f"window.__seek({idx / 24.0:.6f})")
                mp.screenshot(path=str(tmp_dir / f"f_{idx:04d}.png"))

            wav_path = tmp_dir / "audio.wav"
            synthesize_audio(wav_path, 8.0)

            mp4_path = ROOT / "story.mp4"
            subprocess.run([
                args.ffmpeg, "-y", "-framerate", "24",
                "-i", str(tmp_dir / "f_%04d.png"),
                "-i", str(wav_path),
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "medium",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                "-movflags", "+faststart", "-shortest",
                str(mp4_path)
            ], check=True)

            # 6-frame review contact sheet at phone scale (0.25, 1.50, 2.75, 4.00, 5.50, 7.25s)
            stamps = [0.25, 1.50, 2.75, 4.00, 5.50, 7.25]
            cw, ch = 270, 480
            sheet = Image.new("RGB", (cw * 3 + 40, ch * 2 + 70), "#14161c")
            draw = ImageDraw.Draw(sheet)
            font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)
            for k, ts in enumerate(stamps):
                f_idx = min(191, round(ts * 24))
                im = Image.open(tmp_dir / f"f_{f_idx:04d}.png").resize((cw, ch), Image.Resampling.LANCZOS)
                r, c = divmod(k, 3)
                x = 10 + c * (cw + 10)
                y = 10 + r * (ch + 30)
                sheet.paste(im, (x, y))
                draw.text((x + 4, y + ch + 5), f"t = {ts:.2f}s", fill="#e8e8e8", font=font)
            sheet.save(ROOT / "motion-contact-sheet.png")
        mp.close()
        browser.close()

    subprocess.run([args.ffmpeg, "-v", "error", "-xerror", "-i", str(ROOT / "story.mp4"), "-map", "0:v", "-map", "0:a", "-f", "null", "-"], check=True)
    print("FLAGSHIP V2 RENDER + MP4 DECODE VALIDATION OK")

if __name__ == "__main__":
    main()
