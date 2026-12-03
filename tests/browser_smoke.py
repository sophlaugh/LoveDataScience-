"""Test local checkout (default) or a deployed URL using Chromium."""
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PAGES = tuple(sorted(str(p.relative_to(ROOT)).replace(os.sep, "/")
                     for p in ROOT.rglob("*.html")
                     if not any(x.startswith(".") or x == "output" for x in p.relative_to(ROOT).parts)))


def main():
    remote = os.environ.get("LDS_PAGES_URL")
    server = None
    if not remote:
        server = ThreadingHTTPServer(("127.0.0.1", 0),
                                     partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
    base = remote.rstrip("/") + "/" if remote else f"http://127.0.0.1:{server.server_port}/"
    failures = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=os.environ.get("LDS_CHROMIUM") or None)
            try:
                for width in (320, 375, 390, 430, 768, 1280):
                    for path in PAGES:
                        page = browser.new_page(viewport={"width": width, "height": 900},
                                                reduced_motion="reduce")
                        errors = []
                        page.on("pageerror", lambda error: errors.append(str(error)))
                        try:
                            response = page.goto(base + path, wait_until="domcontentloaded")
                            assert response and response.ok, "page did not load"
                            skip = page.locator("a.skip-link, a.skip").first
                            before = skip.bounding_box()
                            assert before and before["y"] + before["height"] <= 0, "skip visible before focus"
                            page.keyboard.press("Tab")
                            assert skip.evaluate("el => document.activeElement === el"), "first Tab misses skip"
                            assert skip.bounding_box()["y"] >= 0, "skip not visible on focus"
                            assert skip.evaluate("el => {const s=getComputedStyle(el);return s.outlineStyle !== 'none' || s.backgroundColor !== 'rgba(0, 0, 0, 0)'}"), "focus indicator absent"
                            page.keyboard.press("Enter")
                            assert page.evaluate("document.activeElement.tagName === 'MAIN'"), "skip target not focused"
                            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), "page overflows"
                            assert page.evaluate("[...document.images].every(img => img.hasAttribute('alt'))"), "missing image alt"
                            assert page.evaluate("[...document.querySelectorAll('table')].every(t => getComputedStyle(t).display === 'table' && [...t.querySelectorAll('tr')].every(r=>getComputedStyle(r).display === 'table-row'))"), "table structure changed"
                            for selector in ("#p", "#interrupts"):
                                slider = page.locator(selector)
                                if slider.count():
                                    slider.focus()
                                    value = int(slider.input_value())
                                    slider.press("ArrowRight")
                                    assert int(slider.input_value()) == value + 1, selector
                            assert not errors, errors
                            print(f"PASS {path} at {width}px")
                        except Exception as error:
                            failures.append(f"{path} at {width}px: {error}")
                            print("FAIL", failures[-1])
                        finally:
                            page.close()
            finally:
                browser.close()
    finally:
        if server:
            server.shutdown()
            server.server_close()
            thread.join()
    if failures:
        raise SystemExit(f"{len(failures)} browser failures")


if __name__ == "__main__":
    main()
