"""Exercise each teaching lab in Chromium at mobile and desktop widths."""
from pathlib import Path
from playwright.sync_api import sync_playwright

PAGE = Path(__file__).resolve().with_name("index.html").as_uri()
CONTROLS = {
    "score": "class-out", "threshold": "class-out", "lr": "paths-out",
    "weight": "grad-out", "feature": "grad-out", "bias": "grad-out",
    "querypos": "att-out", "noise": "noise-out",
}

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for width in (390, 1280):
            page = browser.new_page(viewport={"width": width, "height": 844})
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(PAGE)
            assert page.locator("#class-out").inner_text().strip()
            assert "L = 49.000" in page.locator("#grad-out").inner_text()
            assert "science: masked" in page.locator("#att-out").inner_text()
            assert "noise scale = 0.000" in page.locator("#noise-out").inner_text()
            assert page.locator(".skip").bounding_box()["y"] < 0
            page.keyboard.press("Tab")
            assert page.locator(":focus").get_attribute("href") == "#main"
            assert page.locator(".skip").bounding_box()["y"] >= 0
            page.keyboard.press("Enter")
            assert page.locator(":focus").get_attribute("id") == "main"
            for control, output in CONTROLS.items():
                before = page.locator("#" + output).inner_text()
                page.locator("#" + control).press("Home")
                assert page.locator("#" + output).inner_text() != before, control
            assert "noise scale = 1.000" in page.locator("#noise-out").inner_text()
            assert "love: masked" in page.locator("#att-out").inner_text()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            for canvas in ("paths", "cloud"):
                assert page.locator("#" + canvas).evaluate(
                    "(c) => c.getContext('2d').getImageData(0,0,c.width,c.height).data.some((x,i)=>i%4===3 && x>0)"
                ), canvas
            assert not errors, errors
            page.close()
            print(f"All five labs and keyboard navigation passed at {width}px")
        browser.close()

if __name__ == "__main__":
    main()
