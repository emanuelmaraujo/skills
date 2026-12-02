from pathlib import Path
from playwright.sync_api import sync_playwright

BASE_DIR = Path(__file__).resolve().parent
INDEX_URL = (BASE_DIR / "index.html").as_uri()
CHROME_PATH = "C:/Program Files/Google/Chrome/Application/chrome.exe"


def check_page_metrics(page, label: str):
    metrics = page.evaluate("""() => {
        const imgs = Array.from(document.images).map(img => ({
            src: img.getAttribute('src'),
            complete: img.complete,
            naturalWidth: img.naturalWidth,
            naturalHeight: img.naturalHeight
        }));
        const fonts = Array.from(document.fonts).map(f => ({
            family: f.family,
            weight: f.weight,
            status: f.status
        }));
        return {
            innerWidth: window.innerWidth,
            scrollWidth: document.documentElement.scrollWidth,
            overflowX: document.documentElement.scrollWidth - window.innerWidth,
            scrollHeight: document.documentElement.scrollHeight,
            imgs,
            loadedFonts: fonts.filter(f => f.status === 'loaded').map(f => f.family)
        };
    }""")
    unique_fonts = sorted(set(metrics["loadedFonts"]))
    print(f"[{label}] viewport={metrics['innerWidth']}px scrollWidth={metrics['scrollWidth']}px "
          f"overflowX={metrics['overflowX']}px height={metrics['scrollHeight']}px")
    print(f"[{label}] images={metrics['imgs']}")
    print(f"[{label}] loadedFonts={unique_fonts}")
    assert metrics["overflowX"] <= 0, f"Horizontal overflow detected in {label}: {metrics['overflowX']}px"
    for img in metrics["imgs"]:
        assert img["complete"] and img["naturalWidth"] > 0, f"Image failed to load in {label}: {img}"


def main():
    console_errors = []
    page_errors = []

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME_PATH, headless=True)

        # 1. Desktop 1440x900
        desktop = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        page = desktop.new_page()
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: page_errors.append(str(err)))

        page.goto(INDEX_URL, wait_until="networkidle")
        page.evaluate("() => document.fonts.ready")
        page.wait_for_timeout(700)  # Let hero arrival animation settle

        check_page_metrics(page, "desktop")
        page.screenshot(path=str(BASE_DIR / "desktop-hero.png"), full_page=False)
        page.screenshot(path=str(BASE_DIR / "desktop-full.png"), full_page=True)

        # Interactive verification on desktop
        # a) Lots ledger selection + altitude inspector
        page.locator('[data-lot-id="bela-vista"] .lot-trigger').click()
        assert page.locator("#inspector-altitude").inner_text().strip() == "1.420 m"
        assert "Fazenda Bela Vista" in page.locator("#inspector-name").inner_text()
        page.locator("#choose-lot-btn").click()
        assert page.locator("#lot-pref-chip").is_visible()
        assert page.locator("#lot-pref-label").inner_text().strip() == "Fazenda Bela Vista"

        # b) Weight + grind selector updates summary and submit button
        page.locator('#weight-group [data-weight="500"]').click()
        page.locator('#grind-group [data-grind="Coado"]').click()
        page.wait_for_timeout(150)
        assert "500 g" in page.locator("#summary-line").inner_text()
        assert "Coado" in page.locator("#summary-line").inner_text()
        assert page.locator("#summary-price").inner_text().strip() == "R$ 92,00"
        assert "R$ 92,00/mês" in page.locator("#submit-btn").inner_text()

        # c) Empty submit triggers validation error state
        page.locator("#submit-btn").click()
        assert page.locator("#form-banner").is_visible()
        assert page.locator("#sub-name").get_attribute("aria-invalid") == "true"
        assert page.locator("#sub-email").get_attribute("aria-invalid") == "true"
        assert page.locator("#sub-cep").get_attribute("aria-invalid") == "true"

        # d) Synthetic server error state
        page.fill("#sub-name", "Mariana Souza")
        page.fill("#sub-email", "erro@exemplo.com.br")
        page.fill("#sub-cep", "37500000")
        assert page.locator("#sub-cep").input_value() == "37500-000"
        page.locator("#submit-btn").click()
        assert page.locator("#form-banner").is_visible()
        assert "erro sintético" in page.locator("#form-banner").inner_text().lower()

        # e) Valid submit reaches confirmation view
        page.fill("#sub-email", "mariana@exemplo.com.br")
        page.locator("#submit-btn").click()
        page.wait_for_timeout(120)
        assert page.locator("#confirmation-view").is_visible()
        assert page.locator("#confirm-plan").inner_text().strip() == "500 g · Coado"
        assert "R$ 92,00/mês" in page.locator("#confirm-price").inner_text()
        assert page.locator("#confirm-lot").inner_text().strip() == "Fazenda Bela Vista"

        # f) Return to form and verify switch back to 250g Espresso
        page.locator("#edit-subscription-btn").click()
        assert page.locator("#form-view").is_visible()
        page.locator('#weight-group [data-weight="250"]').click()
        page.locator('#grind-group [data-grind="Espresso"]').click()
        page.wait_for_timeout(150)
        assert page.locator("#summary-price").inner_text().strip() == "R$ 49,00"
        assert "Espresso" in page.locator("#summary-line").inner_text()
        print("[desktop] All interactive checks PASSED")

        # 2. Mobile 390x844
        mobile = browser.new_context(
            viewport={"width": 390, "height": 844},
            device_scale_factor=2,
            has_touch=True,
            is_mobile=True,
        )
        mpage = mobile.new_page()
        mpage.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        mpage.on("pageerror", lambda err: page_errors.append(str(err)))

        mpage.goto(INDEX_URL, wait_until="networkidle")
        mpage.evaluate("() => document.fonts.ready")
        mpage.wait_for_timeout(700)

        check_page_metrics(mpage, "mobile")
        mpage.screenshot(path=str(BASE_DIR / "mobile-hero.png"), full_page=False)
        mpage.screenshot(path=str(BASE_DIR / "mobile-full.png"), full_page=True)

        # Verify mobile drawer open/close
        mpage.locator("#menu-open").click()
        mpage.wait_for_timeout(320)
        assert mpage.locator("#mobile-drawer").evaluate("el => el.classList.contains('is-open')")
        mpage.locator("#menu-close").click()
        mpage.wait_for_timeout(320)
        assert not mpage.locator("#mobile-drawer").evaluate("el => el.classList.contains('is-open')")
        print("[mobile] Drawer + layout checks PASSED")

        browser.close()

    assert not console_errors, f"Console errors: {console_errors}"
    assert not page_errors, f"Page errors: {page_errors}"
    print("ALL RENDER & INTERACTION CHECKS PASSED")


if __name__ == "__main__":
    main()
