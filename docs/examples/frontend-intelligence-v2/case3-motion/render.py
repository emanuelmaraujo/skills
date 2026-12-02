import base64
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

OUT_DIR = Path("C:/Users/emanu/.gemini/antigravity/brain/179ecd05-f741-4f86-9a85-206bfe35fe4e/scratch/fe-exp/case3-b")
HTML_URI = (OUT_DIR / "index.html").as_uri()
CHROME_EXE = "C:/Program Files/Google/Chrome/Application/chrome.exe"


def load_font(size: int, bold: bool = False):
    candidates = [
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def build_contact_sheet(frames: list[tuple[str, Path]], out_path: Path):
    """Compose a 2x3 labeled contact sheet from 6 desktop screenshots."""
    cell_w, cell_h = 640, 400
    header_h = 40
    pad = 22
    cols, rows = 3, 2
    title_bar_h = 56

    sheet_w = pad + cols * (cell_w + pad)
    sheet_h = title_bar_h + pad + rows * (cell_h + header_h + pad)

    canvas = Image.new("RGB", (sheet_w, sheet_h), (14, 16, 19))
    draw = ImageDraw.Draw(canvas)

    font_title = load_font(22, bold=True)
    font_sub = load_font(14, bold=False)
    font_label = load_font(15, bold=True)

    draw.text((pad, 14), "Vértice Audio — Folha de Contato de Interações (Condição B)", fill=(242, 241, 237), font=font_title)
    draw.text((sheet_w - 390, 20), "6 estados reais capturados em Chrome 1440×900", fill=(154, 160, 173), font=font_sub)

    for idx, (label, img_path) in enumerate(frames):
        r = idx // cols
        c = idx % cols
        x = pad + c * (cell_w + pad)
        y = title_bar_h + pad + r * (cell_h + header_h + pad)

        # Card background & hairline border
        draw.rounded_rectangle(
            [x - 1, y - 1, x + cell_w + 1, y + header_h + cell_h + 1],
            radius=12,
            fill=(24, 27, 34),
            outline=(56, 62, 74),
            width=1,
        )

        # Top caption bar
        draw.text((x + 14, y + 10), label, fill=(235, 236, 240), font=font_label)

        # Resize frame crisply
        with Image.open(img_path) as im:
            resized = im.convert("RGB").resize((cell_w, cell_h), Image.Resampling.LANCZOS)
            canvas.paste(resized, (x, y + header_h))

    canvas.save(out_path, optimize=True)


def run_desktop_captures_and_checks(playwright, tmp_dir: Path):
    browser = playwright.chromium.launch(executable_path=CHROME_EXE, headless=True)
    context = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
    page = context.new_page()

    console_errors = []
    page.on("pageerror", lambda err: console_errors.append(str(err)))
    page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)

    page.goto(HTML_URI, wait_until="networkidle")
    page.evaluate("() => document.fonts.ready")
    page.wait_for_timeout(450)

    # Frame 1 & desktop-1440.png: Initial state (Chuva na Serra)
    desktop_path = OUT_DIR / "desktop-1440.png"
    page.screenshot(path=str(desktop_path))
    f1 = tmp_dir / "f1.png"
    shutil.copy2(desktop_path, f1)

    # Verify initial indicator position
    ind_w_initial = page.eval_on_selector("#scene-indicator", "el => el.getBoundingClientRect().width")
    assert ind_w_initial > 60, f"Indicator width invalid: {ind_w_initial}"

    # Frame 2: Switch scene to Oficina de Vinil (shared spring indicator + atmosphere + visualizer)
    page.click("#tab-vinil")
    page.wait_for_timeout(420)
    assert page.get_attribute("html", "data-scene") == "vinil"
    f2 = tmp_dir / "f2.png"
    page.screenshot(path=str(f2))

    # Frame 3: Remove 2nd stem (popLayout + FLIP sibling glide) + adjust slider intensity
    initial_stem_count = page.locator("#stem-list .stem-item").count()
    page.locator("#stem-list .stem-item").nth(1).locator(".stem-remove").click()
    page.wait_for_timeout(340)
    assert page.locator("#stem-list .stem-item").count() == initial_stem_count - 1
    assert page.locator("#removed-chips .restore-chip").count() == 1

    # Adjust first stem slider via real mouse pointer drag
    slider_box = page.locator("#stem-list .stem-item").nth(0).locator(".tactile-slider").bounding_box()
    page.mouse.move(slider_box["x"] + slider_box["width"] * 0.65, slider_box["y"] + slider_box["height"] / 2)
    page.mouse.down()
    page.mouse.move(slider_box["x"] + slider_box["width"] * 0.92, slider_box["y"] + slider_box["height"] / 2, steps=8)
    page.mouse.up()
    page.wait_for_timeout(180)
    f3 = tmp_dir / "f3.png"
    page.screenshot(path=str(f3))

    # Interaction review check: Rapid open -> close -> reopen mid-flight (clean interruption!)
    page.click("#open-sheet-header")
    page.wait_for_timeout(90)
    page.keyboard.press("Escape")
    page.wait_for_timeout(80)
    page.click("#open-sheet-header")
    page.wait_for_timeout(460)
    assert page.get_attribute("#sheet-root", "data-open") == "true"

    # Select preset inside sheet
    page.click('.preset-card[data-preset="escrita"]')
    page.wait_for_timeout(200)

    # Frame 4: Bottom Sheet open (Mixagem & Presets)
    f4 = tmp_dir / "f4.png"
    page.screenshot(path=str(f4))

    # Verify 1:1 drag dismiss on sheet handle!
    handle_box = page.locator("#sheet-drag-zone").bounding_box()
    cx = handle_box["x"] + handle_box["width"] / 2
    cy = handle_box["y"] + handle_box["height"] / 2
    page.mouse.move(cx, cy)
    page.mouse.down()
    page.mouse.move(cx, cy + 260, steps=12)
    page.mouse.up()
    page.wait_for_timeout(460)
    assert page.get_attribute("#sheet-root", "data-open") == "false", "Sheet should dismiss on drag!"

    # Test early release of Hold-to-Reset (snap-back check)
    hold_box = page.locator("#hold-reset-btn").bounding_box()
    hx = hold_box["x"] + hold_box["width"] / 2
    hy = hold_box["y"] + hold_box["height"] / 2
    page.mouse.move(hx, hy)
    page.mouse.down()
    page.wait_for_timeout(420)
    page.mouse.up()
    page.wait_for_timeout(260)
    # Still 4 stems because released early
    assert page.locator("#stem-list .stem-item").count() == initial_stem_count - 1

    # Frame 5: Hold-to-Reset in progress (~65% linear fill)
    page.mouse.move(hx, hy)
    page.mouse.down()
    page.wait_for_timeout(780)
    f5 = tmp_dir / "f5.png"
    page.screenshot(path=str(f5))
    # Finish holding past 1.2s to verify complete restore
    page.wait_for_timeout(560)
    page.mouse.up()
    page.wait_for_timeout(240)
    assert page.locator("#stem-list .stem-item").count() == initial_stem_count, "Hold-to-reset should restore all stems!"

    # Frame 6: Explicit Reduced Motion mode enabled (switch to Noite em Estúdio to verify clean instant transition)
    page.click("#reduced-motion-toggle")
    page.wait_for_timeout(120)
    assert page.get_attribute("html", "data-reduced-motion") == "true"
    page.click("#tab-estudo")
    page.wait_for_timeout(160)
    f6 = tmp_dir / "f6.png"
    page.screenshot(path=str(f6))

    assert not console_errors, f"Console/Page errors on desktop: {console_errors}"

    build_contact_sheet(
        [
            ("01 · Inicial — Chuva na Serra", f1),
            ("02 · Troca de Cena — Oficina de Vinil (FLIP)", f2),
            ("03 · Remoção de Camada (popLayout) + Intensidade", f3),
            ("04 · Bottom Sheet Aberto — Mixagem & Presets", f4),
            ("05 · Hold-to-Reset em Progresso (Linear 1,2 s)", f5),
            ("06 · Modo Movimento Reduzido — Noite em Estúdio", f6),
        ],
        OUT_DIR / "interaction-sheet.png",
    )

    context.close()
    browser.close()


def run_mobile_capture_and_checks(playwright):
    browser = playwright.chromium.launch(executable_path=CHROME_EXE, headless=True)
    context = browser.new_context(
        viewport={"width": 390, "height": 844},
        device_scale_factor=2,
        is_mobile=True,
        has_touch=True,
    )
    page = context.new_page()

    console_errors = []
    page.on("pageerror", lambda err: console_errors.append(str(err)))
    page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)

    page.goto(HTML_URI, wait_until="networkidle")
    page.evaluate("() => document.fonts.ready")
    page.wait_for_timeout(350)

    # Check zero horizontal overflow on 390x844
    overflow = page.evaluate("() => document.documentElement.scrollWidth > window.innerWidth")
    assert not overflow, "Mobile 390x844 has horizontal overflow!"

    # Check >= 44px hit targets on mobile controls
    tab_h = page.eval_on_selector("#tab-cafe", "el => el.getBoundingClientRect().height")
    toggle_h = page.eval_on_selector("#reduced-motion-toggle", "el => el.getBoundingClientRect().height")
    dock_btn_h = page.eval_on_selector("#open-sheet-mobile", "el => el.getBoundingClientRect().height")
    assert tab_h >= 44 and toggle_h >= 44 and dock_btn_h >= 44, (
        f"Mobile targets must be >=44px: tab={tab_h}, toggle={toggle_h}, dock={dock_btn_h}"
    )

    # Switch scene to Café de Manhã & open native Bottom Sheet on mobile
    page.click("#tab-cafe")
    page.wait_for_timeout(380)
    page.click("#open-sheet-mobile")
    page.wait_for_timeout(460)
    page.click('.preset-card[data-preset="brisa"]')
    page.wait_for_timeout(200)

    # Capture mobile-390.png showing native bottom sheet + scaled-back mobile shell
    page.screenshot(path=str(OUT_DIR / "mobile-390.png"))

    assert not console_errors, f"Console/Page errors on mobile: {console_errors}"
    context.close()
    browser.close()


def record_demo_video(playwright, tmp_dir: Path):
    """Record a crisp ~5.6s real-time browser demo at 1440x900 via CDP Screencast + FFmpeg 24fps H.264 yuv420p."""
    frames_dir = tmp_dir / "demo_frames"
    frames_dir.mkdir(exist_ok=True)

    browser = playwright.chromium.launch(executable_path=CHROME_EXE, headless=True)
    context = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
    page = context.new_page()
    page.goto(HTML_URI, wait_until="networkidle")
    page.evaluate("() => document.fonts.ready")
    page.wait_for_timeout(300)

    cdp = context.new_cdp_session(page)
    captured: list[tuple[float, bytes]] = []
    t0 = time.perf_counter()

    def on_frame(params):
        ts = time.perf_counter() - t0
        raw = base64.b64decode(params["data"])
        captured.append((ts, raw))
        try:
            cdp.send("Page.screencastFrameAck", {"sessionId": params["sessionId"]})
        except Exception:
            pass

    cdp.on("Page.screencastFrame", on_frame)
    cdp.send(
        "Page.startScreencast",
        {
            "format": "jpeg",
            "quality": 92,
            "maxWidth": 1440,
            "maxHeight": 900,
            "everyNthFrame": 1,
        },
    )

    # Timeline (~5.6s total of real interactive choreography):
    # 0.00 - 0.55s: Initial Chuva na Serra
    page.wait_for_timeout(550)

    # 0.55 - 1.30s: Switch to Oficina de Vinil (spring indicator + directional copy + vinyl visualizer)
    page.click("#tab-vinil")
    page.wait_for_timeout(750)

    # 1.30 - 1.85s: Remove 2nd stem (popLayout + FLIP sibling glide)
    page.locator("#stem-list .stem-item").nth(1).locator(".stem-remove").click()
    page.wait_for_timeout(550)

    # 1.85 - 3.35s: Open Bottom Sheet, select preset, then 1:1 drag downward to dismiss
    page.click("#open-sheet-header")
    page.wait_for_timeout(460)
    page.click('.preset-card[data-preset="escrita"]')
    page.wait_for_timeout(260)

    handle_box = page.locator("#sheet-drag-zone").bounding_box()
    cx = handle_box["x"] + handle_box["width"] / 2
    cy = handle_box["y"] + handle_box["height"] / 2
    page.mouse.move(cx, cy)
    page.mouse.down()
    page.mouse.move(cx, cy + 270, steps=16)
    page.mouse.up()
    page.wait_for_timeout(420)

    # 3.35 - 4.90s: Hold-to-Reset (linear 1.2s progress -> restores all stems!)
    hold_box = page.locator("#hold-reset-btn").bounding_box()
    hx = hold_box["x"] + hold_box["width"] / 2
    hy = hold_box["y"] + hold_box["height"] / 2
    page.mouse.move(hx, hy)
    page.mouse.down()
    page.wait_for_timeout(1320)
    page.mouse.up()
    page.wait_for_timeout(260)

    # 4.90 - 5.65s: Toggle Reduced Motion ON & switch to Noite em Estúdio
    page.click("#reduced-motion-toggle")
    page.wait_for_timeout(180)
    page.click("#tab-estudo")
    page.wait_for_timeout(520)

    try:
        cdp.send("Page.stopScreencast")
    except Exception:
        pass
    total_dur = time.perf_counter() - t0
    context.close()
    browser.close()

    assert len(captured) >= 24, f"Too few screencast frames captured: {len(captured)}"

    # Resample timestamped frames onto an exact 24 fps real-time timeline (capped cleanly at 5.6s)
    fps = 24
    target_dur = min(5.6, max(5.0, total_dur))
    num_frames = int(round(target_dur * fps))

    # Write unique frames once, then feed ffmpeg concat demuxer or numbered frames
    idx = 0
    for f_i in range(num_frames):
        t_sample = f_i / fps
        while idx + 1 < len(captured) and captured[idx + 1][0] <= t_sample:
            idx += 1
        frame_path = frames_dir / f"frame_{f_i:04d}.jpg"
        frame_path.write_bytes(captured[idx][1])

    demo_out = OUT_DIR / "demo.mp4"
    cmd = [
        "ffmpeg",
        "-y",
        "-framerate", str(fps),
        "-i", str(frames_dir / "frame_%04d.jpg"),
        "-vf", "scale=1440:900:flags=lanczos",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        "-an",
        str(demo_out),
    ]
    subprocess.run(cmd, check=True)

    # Strictly validate encoded demo.mp4
    subprocess.run(
        ["ffmpeg", "-v", "error", "-xerror", "-i", str(demo_out), "-f", "null", "-"],
        check=True,
    )
    print(f"demo.mp4 encoded: {num_frames} frames ({target_dur:.2f}s @ {fps}fps) from {len(captured)} raw CDP frames.")


def main():
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        with sync_playwright() as p:
            run_desktop_captures_and_checks(p, tmp_dir)
            run_mobile_capture_and_checks(p)
            record_demo_video(p, tmp_dir)
    print("ALL ARTIFACTS GENERATED AND VALIDATED SUCCESSFULLY.")


if __name__ == "__main__":
    main()
