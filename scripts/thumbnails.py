"""Generate the location rail from the actual visit positions."""

from pathlib import Path
from playwright.sync_api import sync_playwright

out = Path(__file__).resolve().parents[1] / "docs/assets"
with sync_playwright() as p:
    b = p.chromium.launch(args=["--enable-unsafe-swiftshader"])
    page = b.new_page(viewport={"width": 540, "height": 338}, reduced_motion="reduce")
    page.goto("http://127.0.0.1:8136/")
    page.wait_for_selector("#world canvas", timeout=90000)
    for name, n in [("v", 12), ("w", 6)]:
        if name == "w":
            page.click("[data-mode=walk]")
        page.keyboard.press("h")
        page.add_style_tag(content="#restore{visibility:hidden}")
        for i in range(n):
            if i:
                page.keyboard.press("ArrowRight")
            page.wait_for_timeout(590)
            page.screenshot(path=out / f"{name}{i}.jpg", quality=84, timeout=60000)
            print(name, i, flush=True)
        page.keyboard.press("h")
    b.close()
