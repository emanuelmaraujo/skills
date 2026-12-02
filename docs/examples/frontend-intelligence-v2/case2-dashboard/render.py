import os
import re
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE_DIR = Path("C:/Users/emanu/.gemini/antigravity/brain/179ecd05-f741-4f86-9a85-206bfe35fe4e/scratch/fe-exp/case2-b")
INDEX_URL = (BASE_DIR / "index.html").resolve().as_uri()
CHROME_PATH = "C:/Program Files/Google/Chrome/Application/chrome.exe"


def assert_no_horizontal_overflow(page, label: str):
    metrics = page.evaluate("""() => ({
        scrollWidth: document.documentElement.scrollWidth,
        clientWidth: document.documentElement.clientWidth,
        bodyScrollWidth: document.body.scrollWidth
    })""")
    assert metrics["scrollWidth"] <= metrics["clientWidth"] + 1, (
        f"[{label}] Horizontal overflow detected: {metrics}"
    )
    print(f"OK [{label}] No horizontal overflow: {metrics}")


def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME_PATH, headless=True)

        # ------------------------------------------------------------------
        # 1. Desktop 1440x900: populated with selected order + core checks
        # ------------------------------------------------------------------
        ctx1440 = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        page = ctx1440.new_page()
        console_errors = []
        page.on("pageerror", lambda err: console_errors.append(str(err)))
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)

        page.goto(INDEX_URL, wait_until="networkidle")
        page.wait_for_timeout(400)
        assert_no_horizontal_overflow(page, "desktop-1440")

        # Verify initial selected row & inspector visible
        assert page.locator("#inspectorPane.is-open").is_visible(), "Inspector should be open on 1440px"
        assert "RT-4823" in page.locator("#inspectorPane").inner_text()
        assert "Cortesia" in page.locator("#inspectorPane").inner_text()

        # Verify monetary KPI precision (non-null sum = 302,80; 2 zero; 3 missing)
        kpi_total = page.locator("#kpiFreightTotal").inner_text()
        assert "302,80" in kpi_total, f"Unexpected KPI total: {kpi_total}"
        kpi_strip_text = page.locator(".kpi-strip").inner_text()
        assert "2 cortesia (R$ 0)" in kpi_strip_text, f"Missing zero count in KPI: {kpi_strip_text}"
        assert "3 ausentes (—)" in kpi_strip_text, f"Missing absent count in KPI: {kpi_strip_text}"
        assert not page.locator("#mobileFilterBtn").is_visible(), "Mobile filter button must be hidden on desktop"
        assert not page.locator("#navLockBilling").is_visible(), "Billing lock icon must be hidden for Operator"
        print(f"OK [monetary-kpi] Total={kpi_total} (2 zero, 3 missing)")

        # Capture desktop-1440.png (populated with order RT-4823 selected)
        page.screenshot(path=str(BASE_DIR / "desktop-1440.png"), full_page=False)
        print("Saved desktop-1440.png")

        # ------------------------------------------------------------------
        # 2. Validate Freight Sorting (Zero vs Nonzero vs Missing)
        # ------------------------------------------------------------------
        freight_sort_btn = page.locator('button[data-sort="freight"]')
        # First click -> ascending
        freight_sort_btn.click()
        asc_rows = page.evaluate("""() => Array.from(document.querySelectorAll('#ordersTable tbody tr')).map(tr => ({
            id: tr.dataset.orderId,
            val: tr.querySelector('.freight-val')?.textContent.trim(),
            kind: tr.querySelector('.freight-val')?.dataset.freightKind
        }))""")
        assert asc_rows[0]["kind"] == "zero" and asc_rows[1]["kind"] == "zero", f"Asc sort should put R$ 0,00 first: {asc_rows[:4]}"
        assert all(r["kind"] == "missing" for r in asc_rows[-3:]), f"Asc sort should keep missing last: {asc_rows[-4:]}"
        assert asc_rows[2]["id"] == "RT-4831" and "15,00" in asc_rows[2]["val"], f"Asc sort 3rd item should be R$ 15,00: {asc_rows[2]}"
        print("OK [sort-freight-asc] Zeros first, nonzero asc, missing last")

        # Second click -> descending
        freight_sort_btn.click()
        desc_rows = page.evaluate("""() => Array.from(document.querySelectorAll('#ordersTable tbody tr')).map(tr => ({
            id: tr.dataset.orderId,
            val: tr.querySelector('.freight-val')?.textContent.trim(),
            kind: tr.querySelector('.freight-val')?.dataset.freightKind
        }))""")
        assert desc_rows[0]["id"] == "RT-4822" and "64,20" in desc_rows[0]["val"], f"Desc sort 1st should be R$ 64,20: {desc_rows[0]}"
        assert desc_rows[9]["kind"] == "zero" and desc_rows[10]["kind"] == "zero", f"Desc sort should put zeros after lowest nonzero: {desc_rows[8:11]}"
        assert all(r["kind"] == "missing" for r in desc_rows[-3:]), f"Desc sort should STILL keep missing last: {desc_rows[-4:]}"
        print("OK [sort-freight-desc] Highest first, zeros after nonzero, missing still last")

        # ------------------------------------------------------------------
        # 3. Validate Status Filter, Search, Empty State & Clear Filters
        # ------------------------------------------------------------------
        page.locator('button[data-status-filter="Atrasado"]').click()
        late_count = page.locator("#ordersTable tbody tr").count()
        assert late_count == 2, f"Expected 2 Atrasado orders, got {late_count}"
        print("OK [filter-status] Atrasado -> 2 rows")

        page.locator("#queueSearchInput").fill("ZZZ-NAO-EXISTE-999")
        assert page.locator("#queueEmptyState").is_visible(), "Empty state should appear"
        page.locator("#clearFiltersBtn").click()
        restored_count = page.locator("#ordersTable tbody tr").count()
        assert restored_count == 14, f"Expected 14 restored rows, got {restored_count}"
        print("OK [search-empty-clear] Empty state & filter reset verified")

        # ------------------------------------------------------------------
        # 4. Validate Multi-Select & Bulk Action (Partial Success Scenario)
        # ------------------------------------------------------------------
        # Select RT-4822 (Atrasado - eligible), RT-4825 (Entregue - ineligible), RT-4829 (blocked - ineligible)
        page.locator('#ordersTable input[data-check-id="RT-4822"]').check()
        page.locator('#ordersTable input[data-check-id="RT-4825"]').check()
        page.locator('#ordersTable input[data-check-id="RT-4829"]').check()
        assert page.locator("#bulkActionBar.is-visible").is_visible(), "Bulk bar must appear"
        assert page.locator("#bulkSelectedCount").inner_text().strip() == "3"

        page.locator("#bulkRedispatchBtn").click()
        assert page.locator("#bulkModal.is-open").is_visible(), "Bulk confirmation modal must open"
        assert "sucesso parcial" in page.locator("#bulkModalBody").inner_text().lower()

        page.locator("#bulkModalConfirm").click()
        banner = page.locator("#feedbackBanner")
        assert banner.is_visible(), "Partial success feedback banner must appear"
        banner_text = banner.inner_text()
        assert "parcialmente concluído: 1 de 3" in banner_text.lower(), f"Unexpected banner: {banner_text}"
        print(f"OK [bulk-partial] {banner_text.splitlines()[0]}")

        # ------------------------------------------------------------------
        # 5. Validate Restricted Role (Permission Denied + Zero Data Leak)
        # ------------------------------------------------------------------
        page.locator("#roleRestrictedBtn").click()
        page.wait_for_timeout(150)

        # In queue view, no R$ financial figure may appear
        queue_text_restricted = page.locator("#workspaceBody").inner_text()
        assert not re.search(r"R\$\s*\d", queue_text_restricted), (
            f"Financial value leaked in restricted queue view! Found in: {queue_text_restricted}"
        )
        print("OK [restricted-queue] Zero financial figures exposed in queue/inspector")

        # Switch to Faturamento tab -> Permission Denied screen
        page.locator('button[data-tab="faturamento"]').click()
        page.wait_for_timeout(200)
        assert page.locator("#permissionDeniedView").is_visible(), "Permission denied view must be visible"
        billing_html = page.locator("#workspacePrimary").inner_html()
        assert not re.search(r"R\$\s*\d", billing_html), "Financial figures leaked in restricted billing DOM!"
        assert "302,80" not in billing_html and "64,20" not in billing_html and "34,90" not in billing_html

        page.screenshot(path=str(BASE_DIR / "state-denied.png"), full_page=False)
        print("Saved state-denied.png (zero financial payload in DOM)")

        assert not console_errors, f"Console/page errors detected: {console_errors}"
        ctx1440.close()

        # ------------------------------------------------------------------
        # 6. Full HD 1920x1080: Populated + Fluid Scaling + Wide Column
        # ------------------------------------------------------------------
        ctx1920 = browser.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        page1920 = ctx1920.new_page()
        page1920.goto(INDEX_URL, wait_until="networkidle")
        page1920.wait_for_timeout(400)
        assert_no_horizontal_overflow(page1920, "desktop-1920")

        fhd_metrics = page1920.evaluate("""() => {
            const rootFs = parseFloat(getComputedStyle(document.documentElement).fontSize);
            const shellW = document.querySelector('.app-shell').getBoundingClientRect().width;
            const zoneVisible = getComputedStyle(document.querySelector('.col-zone')).display !== 'none';
            return { rootFs, shellW, zoneVisible };
        }""")
        assert fhd_metrics["shellW"] >= 1910, f"App shell should utilize Full HD width, got {fhd_metrics}"
        assert fhd_metrics["rootFs"] > 17.0, f"Fluid root rem should scale on 1920px, got {fhd_metrics}"
        assert fhd_metrics["zoneVisible"], "Wide Zona/Bairro column should be visible on Full HD"
        print(f"OK [desktop-1920] Full HD metrics: {fhd_metrics}")

        page1920.screenshot(path=str(BASE_DIR / "desktop-1920.png"), full_page=False)
        print("Saved desktop-1920.png")
        ctx1920.close()

        # ------------------------------------------------------------------
        # 7. Laptop 1366x768 Check (No horizontal overflow)
        # ------------------------------------------------------------------
        ctx1366 = browser.new_context(viewport={"width": 1366, "height": 768}, device_scale_factor=1)
        page1366 = ctx1366.new_page()
        page1366.goto(INDEX_URL, wait_until="networkidle")
        page1366.wait_for_timeout(300)
        assert_no_horizontal_overflow(page1366, "laptop-1366")
        ctx1366.close()

        # ------------------------------------------------------------------
        # 8. Mobile 390x844: Stacked Operational Rows + No Overflow
        # ------------------------------------------------------------------
        ctx390 = browser.new_context(
            viewport={"width": 390, "height": 844},
            device_scale_factor=2,
            has_touch=True,
            is_mobile=True,
        )
        page390 = ctx390.new_page()
        page390.goto(INDEX_URL, wait_until="networkidle")
        page390.wait_for_timeout(400)
        assert_no_horizontal_overflow(page390, "mobile-390")

        mobile_checks = page390.evaluate("""() => {
            const listVisible = getComputedStyle(document.querySelector('#mobileOrderList')).display !== 'none';
            const inputFs = parseFloat(getComputedStyle(document.querySelector('#queueSearchInput')).fontSize);
            const menuBtnH = document.querySelector('#mobileMenuBtn').getBoundingClientRect().height;
            return { listVisible, inputFs, menuBtnH };
        }""")
        assert mobile_checks["listVisible"], "Stacked mobile rows should be visible on 390px"
        assert mobile_checks["inputFs"] >= 16, f"Mobile input font-size must be >=16px, got {mobile_checks}"
        assert mobile_checks["menuBtnH"] >= 44, f"Mobile tap target must be >=44px, got {mobile_checks}"
        print(f"OK [mobile-390] Ergonomics verified: {mobile_checks}")

        page390.screenshot(path=str(BASE_DIR / "mobile-390.png"), full_page=False)
        print("Saved mobile-390.png")
        ctx390.close()

        browser.close()
        print("ALL PLAYWRIGHT VERIFICATIONS PASSED!")


if __name__ == "__main__":
    run()
