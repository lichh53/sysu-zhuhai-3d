"""Check the three venue labels and the links from the film atlas."""

import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

where = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8136/"
out = Path(__file__).resolve().parents[1] / ".work/web"
out.mkdir(parents=True, exist_ok=True)
venues = {5: "图书馆（规划）", 12: "博物馆（规划）", 13: "图书馆（现用）"}

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--enable-unsafe-swiftshader"])
    page = browser.new_page(reduced_motion="reduce")
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(where + "?v=3", wait_until="domcontentloaded", timeout=90000)
    page.wait_for_selector("#pins button:visible", timeout=90000)
    for width, height in [(1440, 900), (390, 844), (320, 620)]:
        page.set_viewport_size(dict(width=width, height=height))
        page.locator("#cards button").first.click()
        page.wait_for_timeout(650)
        page.screenshot(path=out / f"venues-{width}.jpg", quality=88)
        print(width, page.locator("#pins button:visible").all_text_contents(), flush=True)
        for i, name in venues.items():
            pin = page.locator("#pins").get_by_role("button", name=name, exact=True)
            pin.click(timeout=10000)
            assert page.locator("h1").inner_text() == name
            assert f"?view={i}" in page.url
            assert page.locator("#cards button[aria-current=true] img").evaluate("e=>e.naturalWidth>0")
            page.locator("#cards button").first.click()
    page.goto(where + "atlas.html?v=3#scene5", wait_until="domcontentloaded", timeout=90000)
    assert page.locator("#scene5 h2").inner_text() == venues[5]
    for i in venues:
        assert page.locator(f'#scene5 a[href="./?view={i}"]').count() == 1
    assert page.evaluate('document.body.scrollWidth<=innerWidth')
    assert not errors, errors
    browser.close()
    print("Venue markers and atlas links verified.")
