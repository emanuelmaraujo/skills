import http.server
import json
import os
import pathlib
import socketserver
import subprocess
import threading
import time
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(r"d:\Dev\skills\docs\examples\aesthetic-intelligence-v3")
PORT = 8765


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def log_message(self, format, *args):
        pass


def start_server():
    httpd = socketserver.TCPServer(("127.0.0.1", PORT), QuietHandler)
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd


def webm_to_mp4_and_sheet(webm_path: pathlib.Path, mp4_path: pathlib.Path, sheet_path: pathlib.Path, tile: str, trim_start: float = 0.6, sheet_fps: str = "1.0"):
    subprocess.run(
        [
            "ffmpeg", "-y", "-ss", str(trim_start), "-i", str(webm_path),
            "-vf", "fps=24,scale=1280:-2:flags=lanczos",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart",
            str(mp4_path),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    # Verify MP4 decode integrity
    subprocess.run(
        ["ffmpeg", "-v", "error", "-xerror", "-i", str(mp4_path), "-f", "null", "-"],
        check=True,
    )
    # Build labeled contact sheet evenly across clip
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(mp4_path),
            "-vf", f"fps={sheet_fps},scale=420:-1,tile={tile}:padding=8:margin=8:color=0x111216",
            "-frames:v", "1", str(sheet_path),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    webm_path.unlink(missing_ok=True)


def run_all():
    httpd = start_server()
    base = f"http://127.0.0.1:{PORT}"
    report = {}

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"],
        )

        # --- Challenge 1: Authorial Swiss Variable-Type Landing ---
        c1 = ROOT / "challenge1-authorial-landing"
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        page = ctx.new_page()
        page.goto(f"{base}/challenge1-authorial-landing/index.html", wait_until="networkidle")
        page.wait_for_timeout(600)
        page.screenshot(path=str(c1 / "desktop-hero.png"))
        # Exercise real interactive axes + anatomy tabs + trial form
        page.click('button[data-preset="editorial"]')
        page.click('button[data-feature="inktrap"]')
        page.fill("#trialEmail", "studio@linhaseca.com.br")
        page.click('#trialForm button[type="submit"]')
        page.wait_for_timeout(250)
        c1_status = page.text_content("#trialStatus")
        # Reset hero preset & scroll to top for crisp full capture
        page.click('button[data-preset="poster"]')
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(200)
        page.screenshot(path=str(c1 / "desktop-full.png"), full_page=True)
        ctx.close()

        ctx_m = browser.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
        pm = ctx_m.new_page()
        pm.goto(f"{base}/challenge1-authorial-landing/index.html", wait_until="networkidle")
        pm.wait_for_timeout(500)
        pm.screenshot(path=str(c1 / "mobile-hero.png"))
        c1_overflow = pm.evaluate("document.documentElement.scrollWidth > window.innerWidth")
        ctx_m.close()
        report["challenge1"] = {"trial_status": c1_status, "mobile_overflow": c1_overflow}

        # --- Challenge 2: React 19 + Vite Interface Craft Workspace ---
        c2 = ROOT / "challenge2-interface-craft-react"
        c2_url = f"{base}/challenge2-interface-craft-react/dist/index.html"
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        page.goto(c2_url, wait_until="networkidle")
        page.wait_for_timeout(450)
        page.screenshot(path=str(c2 / "desktop-1440-light.png"))

        # Keyboard triage j, x (select row) + open popover -> dark mode
        page.keyboard.press("j")
        page.keyboard.press("x")
        page.wait_for_timeout(200)
        # Switch to dark mode via toolbar button
        page.click('button[aria-label*="Tema escuro"]')
        page.wait_for_timeout(250)
        page.screenshot(path=str(c2 / "desktop-1440-dark.png"))

        # Activate break-ui extreme edge data stress test
        page.click('button[aria-label*="stress-test"]')
        page.wait_for_timeout(250)
        page.screenshot(path=str(c2 / "desktop-stress-break-ui.png"))
        c2_stress_overflow = page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
        ctx.close()

        # Full HD 1920x1080 check
        ctx_fhd = browser.new_context(viewport={"width": 1920, "height": 1080})
        pf = ctx_fhd.new_page()
        pf.goto(c2_url, wait_until="networkidle")
        pf.wait_for_timeout(400)
        pf.screenshot(path=str(c2 / "desktop-1920-fhd.png"))
        ctx_fhd.close()

        # Mobile 390x844 + tactile bottom sheet
        ctx_m = browser.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
        pm = ctx_m.new_page()
        pm.goto(c2_url, wait_until="networkidle")
        pm.wait_for_timeout(400)
        pm.screenshot(path=str(c2 / "mobile-390.png"))
        pm.click('button[aria-label="Abrir filtros"]')
        pm.wait_for_timeout(350)
        pm.screenshot(path=str(c2 / "mobile-390-sheet.png"))
        c2_mob_overflow = pm.evaluate("document.documentElement.scrollWidth > window.innerWidth")
        ctx_m.close()
        report["challenge2"] = {"stress_overflow": c2_stress_overflow, "mobile_overflow": c2_mob_overflow}

        # --- Challenge 3: WebGL Procedural Sculpture + Fluid Motion ---
        c3 = ROOT / "challenge3-webgl-motion"
        vid_dir = c3 / "_tmp_vid"
        vid_dir.mkdir(exist_ok=True)
        ctx = browser.new_context(
            viewport={"width": 1280, "height": 720},
            record_video_dir=str(vid_dir),
            record_video_size={"width": 1280, "height": 720},
        )
        page = ctx.new_page()
        page.goto(f"{base}/challenge3-webgl-motion/index.html", wait_until="networkidle")
        page.wait_for_timeout(800)
        c3_render_mode = page.text_content("#renderMode")
        page.screenshot(path=str(c3 / "desktop-mode0-refracao.png"))

        # Switch to Mode 1 (Dispersão) and perform real pointer drag + flick on fluid scrubber
        page.click('button[data-mode="1"]')
        page.wait_for_timeout(900)
        box = page.locator("#scrubTrack").bounding_box()
        if box:
            page.mouse.move(box["x"] + box["width"] * 0.28, box["y"] + box["height"] / 2)
            page.mouse.down()
            page.mouse.move(box["x"] + box["width"] * 0.78, box["y"] + box["height"] / 2, steps=14)
            page.mouse.up()
        page.wait_for_timeout(900)
        page.screenshot(path=str(c3 / "desktop-mode1-dispersao.png"))

        # Switch to Mode 2 (Estúdio)
        page.click('button[data-mode="2"]')
        page.wait_for_timeout(900)
        page.screenshot(path=str(c3 / "desktop-mode2-estudio.png"))

        vid_path = pathlib.Path(page.video.path())
        ctx.close()
        webm_to_mp4_and_sheet(vid_path, c3 / "demo.mp4", c3 / "interaction-sheet.png", "3x2", trim_start=0.8, sheet_fps="1.6")
        try:
            vid_dir.rmdir()
        except OSError:
            pass

        ctx_m = browser.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
        pm = ctx_m.new_page()
        pm.goto(f"{base}/challenge3-webgl-motion/index.html", wait_until="networkidle")
        pm.wait_for_timeout(700)
        pm.screenshot(path=str(c3 / "mobile-390.png"))
        ctx_m.close()
        report["challenge3"] = {"render_mode": c3_render_mode, "mp4_ok": (c3 / "demo.mp4").exists()}

        # --- Challenge 4: KORA Brand Identity + Kinetic Logo Motion ---
        c4 = ROOT / "challenge4-brand-identity"
        vid_dir4 = c4 / "_tmp_vid"
        vid_dir4.mkdir(exist_ok=True)
        ctx = browser.new_context(
            viewport={"width": 1280, "height": 760},
            record_video_dir=str(vid_dir4),
            record_video_size={"width": 1280, "height": 760},
        )
        page = ctx.new_page()
        page.goto(f"{base}/challenge4-brand-identity/index.html", wait_until="networkidle")
        page.wait_for_timeout(1400)
        page.screenshot(path=str(c4 / "desktop-top.png"))
        # Replay kinetic animation at 25% slow-mo to record clean geometry assembly
        page.click("#slowBtn")
        page.wait_for_timeout(3200)
        vid4 = pathlib.Path(page.video.path())
        # Reset normal speed for full page capture
        page.click("#slowBtn")
        page.wait_for_timeout(1200)
        page.screenshot(path=str(c4 / "desktop-full.png"), full_page=True)
        ctx.close()
        webm_to_mp4_and_sheet(vid4, c4 / "kora-logo-motion.mp4", c4 / "motion-sheet.png", "2x2", trim_start=1.35, sheet_fps="1.15")
        try:
            vid_dir4.rmdir()
        except OSError:
            pass

        ctx_m = browser.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
        pm = ctx_m.new_page()
        pm.goto(f"{base}/challenge4-brand-identity/index.html", wait_until="networkidle")
        pm.wait_for_timeout(1000)
        pm.screenshot(path=str(c4 / "mobile-390.png"))
        ctx_m.close()
        report["challenge4"] = {"mp4_ok": (c4 / "kora-logo-motion.mp4").exists()}

        browser.close()

    httpd.shutdown()
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    run_all()
