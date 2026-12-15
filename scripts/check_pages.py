"""Check direct chapter links, seeking, atlas navigation, and mobile overflow."""

import sys
from urllib.parse import urljoin
from pathlib import Path
from playwright.sync_api import sync_playwright

where = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8136/"
images = Path(__file__).resolve().parents[1] / ".work/web"
images.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=True, args=["--autoplay-policy=no-user-gesture-required"]
    )
    tab = browser.new_page(viewport={"width": 1360, "height": 850})
    errors = []
    tab.on("pageerror", lambda e: errors.append(str(e)))
    tab.on("requestfailed", lambda r: print(r.url, r.failure))
    tab.goto(urljoin(where, "atlas.html?v=4"), wait_until="domcontentloaded", timeout=90000)
    assert tab.locator("figure").count() == 8
    tab.wait_for_function(
        "document.querySelector('figure img').naturalWidth === 1920", timeout=60000
    )
    tab.screenshot(path=images / "atlas.jpg", quality=86)
    tab.locator("#scene5 nav a").nth(1).click(timeout=90000)
    tab.wait_for_selector("video", timeout=60000)
    print(
        "chapter",
        tab.url,
        "H264",
        tab.locator("video").evaluate(
            "v=>v.canPlayType('video/mp4; codecs=\"avc1.640028\"')"
        ),
        flush=True,
    )
    tab.wait_for_function(
        "document.querySelector('video').duration===40", timeout=70000
    )
    tab.wait_for_function(
        "document.querySelector('video').currentTime>26.0", timeout=70000
    )
    tab.locator("video").evaluate("v=>v.pause()")
    assert tab.locator("h1").inner_text() == "图书馆（规划）"
    tab.screenshot(path=images / "film.jpg", quality=88)
    assert tab.locator("canvas").count() == 0
    tab.set_viewport_size({"width": 390, "height": 844})
    tab.locator("#cards button").nth(6).click()
    tab.wait_for_function(
        "document.querySelector('video').currentTime>30.01", timeout=70000
    )
    assert "?shot=6" in tab.url and not errors, errors
    tab.screenshot(path=images / "film-mobile.jpg")
    assert tab.evaluate("document.body.scrollWidth<=innerWidth")
    print("Video length, direct links and navigation passed.", flush=True)
    browser.close()
