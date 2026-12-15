"""Run after npm start. Optionally specify the live Pages address."""

import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
out = root / ".work/web"
out.mkdir(parents=True, exist_ok=True)
live = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8136/"
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, args=["--enable-unsafe-swiftshader"])
    page = browser.new_page(viewport=dict(width=1440, height=900))
    page.on(
        "console",
        lambda msg: print("console", msg.text[:200], flush=True) if msg.type != "log" else None,
    )
    page.on("pageerror", lambda msg: print(msg, flush=True))
    page.goto(live, wait_until="domcontentloaded", timeout=60000)
    page.wait_for_selector("#world canvas", timeout=90000)
    page.wait_for_timeout(2100)

    def shot(n):
        page.screenshot(path=str(out / (n + ".jpg")), quality=90, timeout=60000)

    shot("desktop")
    page.click("#light")
    page.click("#trees")
    page.click("#help")
    shot("panel")
    page.click("#close")
    with page.expect_download() as dl:
        page.click("#help")
        page.click("#download")
    assert dl.value.suggested_filename.endswith(".glb")
    page.click("#close")
    page.click("[data-mode=walk]")
    page.wait_for_timeout(600)
    shot("walk")
    page.keyboard.down("w")
    page.wait_for_timeout(300)
    page.keyboard.up("w")
    page.click("[data-mode=view]")
    page.click("#trees")
    page.set_viewport_size({"width": 390, "height": 844})
    page.click("#home")
    page.wait_for_timeout(1500)
    shot("mobile")
    page.keyboard.press("ArrowRight")
    page.wait_for_timeout(1400)
    shot("gate")
    if "movie" in sys.argv:
        page.click("[data-mode=film]")
        page.wait_for_function('document.querySelector("video").duration>=39.9', timeout=60000)
        page.keyboard.press("ArrowRight")
        page.wait_for_function('document.querySelector("video").currentTime>5.01')
        shot("movie")
    browser.close()
