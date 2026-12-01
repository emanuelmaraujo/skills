"""Rasterize the editable poster in an existing Chromium-family browser."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("browser", type=Path, help="Path to a Chromium-family executable")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    source = Path(__file__).with_name("poster.html")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.browser, chromium_sandbox=True)
        try:
            page = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
            page.route("http*/**", lambda route: route.abort())
            page.goto(source.as_uri())
            page.screenshot(path=args.output)
        finally:
            browser.close()


if __name__ == "__main__":
    main()
