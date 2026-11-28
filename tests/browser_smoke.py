"""Targeted keyboard and responsive smoke test. Requires Playwright Chromium."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PAGES = ("", "Mathematics/Torus-Knot/", "History/Apollo-Software/",
         "Creative-Computing/Chaplin-Dance/")


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0),
                                 partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            try:
                for width in (390, 1280):
                    for path in PAGES:
                        page = browser.new_page(viewport={"width": width, "height": 900},
                                                reduced_motion="reduce")
                        try:
                            page.goto(f"http://127.0.0.1:{server.server_port}/{path}")
                            skip = page.locator(".skip-link")
                            before = skip.bounding_box()
                            assert before is not None and before["y"] + before["height"] <= 0, (path, width, "skip link visible before focus")
                            page.keyboard.press("Tab")
                            assert page.evaluate("document.activeElement.className") == "skip-link", path
                            assert page.locator(".skip-link").bounding_box()["y"] >= 0, path
                            page.keyboard.press("Enter")
                            assert page.evaluate("document.activeElement.id") == "main-content", path
                            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (path, width)
                            for selector in ("#p", "#interrupts"):
                                slider = page.locator(selector)
                                if slider.count():
                                    slider.focus()
                                    value = int(slider.input_value())
                                    page.keyboard.press("ArrowRight")
                                    assert int(slider.input_value()) == value + 1, selector
                            print(f"PASS {path or '/'} at {width}px")
                        finally:
                            page.close()
            finally:
                browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


if __name__ == "__main__":
    main()
