"""Exercise real WebGL route traversal and the mobile/desktop planner."""

import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

where = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8136/"
out = Path(__file__).resolve().parents[1] / ".work/web"
out.mkdir(parents=True, exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch(args=["--enable-unsafe-swiftshader"])
    page = browser.new_page(viewport=dict(width=1340, height=820), reduced_motion="reduce")
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("response", lambda r: errors.append((r.url, r.status)) if r.status >= 400 else None)
    page.set_default_timeout(90000)
    page.goto(where + "?walk=1&to=14#walk", wait_until="domcontentloaded")
    page.wait_for_selector("#routePlanner[open]")
    page.wait_for_selector("#load", state="hidden", timeout=150000)
    assert page.locator("#routePins g").count() == 16
    assert page.locator("#origin").input_value() == "1"
    assert page.locator("#destination").input_value() == "14"
    page.screenshot(path=out / "route.jpg", quality=94)
    view = lambda: page.locator("#routeMap").evaluate("e=>e.getAttribute('viewBox')")
    original = view()
    page.click("#mapPlus")
    focused = view()
    assert float(focused.split()[2]) < float(original.split()[2])
    rect = page.locator("#routeMap").bounding_box()
    x, y = rect["x"] + rect["width"] / 2, rect["y"] + rect["height"] / 2
    page.mouse.move(x, y)
    page.mouse.down()
    page.mouse.move(x + 75, y + 20, steps=5)
    page.mouse.up()
    assert view() != focused
    assert page.locator("#destination").input_value() == "14"
    page.click("#mapReset")
    assert view() == original
    page.click("#mapPlus")
    page.click("#mapPlus")
    page.click('[data-path="0,6"]')
    assert view() == original
    page.click('[data-path="1,14"]')
    page.click("#swapStops")
    assert page.locator("#origin").input_value() == "14"
    page.click('#routePins [data-stop="7"] .spot')
    assert page.locator("#destination").input_value() == "7"
    page.select_option("#destination", "14")
    assert page.is_disabled("#depart")
    page.set_viewport_size(dict(width=390, height=844))
    page.click('[data-path="0,6"]')
    page.screenshot(path=out / "route-phone.jpg", quality=90)
    assert page.evaluate(
        "document.querySelector('#routePlanner').scrollWidth<=document.querySelector('#routePlanner').clientWidth"
    )
    page.click("#depart")
    page.wait_for_function("document.querySelector('#bar').value>0")
    page.click("#pauseRoute")
    paused = page.locator("#bar").evaluate("e=>e.value")
    page.wait_for_timeout(600)
    assert page.locator("#bar").evaluate("e=>e.value") == paused
    page.keyboard.down("w")
    page.wait_for_selector("#progress", state="hidden")
    page.keyboard.up("w")
    print("Pause and manual control passed.", flush=True)
    page.set_viewport_size(dict(width=720, height=564))
    for code, end, checkpoint in [
        ("1,14", "博物馆（规划）", 59),
        ("0,6", "逸仙大道", 60),
        ("7,10", "南门方向", 52),
        ("3,1", "海琴楼前", 11),
    ]:
        page.click("#openMini")
        if code == "3,1":
            page.select_option("#origin", "3")
            page.select_option("#destination", "1")
        else:
            page.click(f'[data-path="{code}"]')
        page.click("#depart")
        page.click("#speed")
        page.click("#speed")
        assert page.locator("#speed").inner_text() == "4×"
        page.wait_for_function(
            "n=>document.querySelector('#bar').value>=n", arg=checkpoint, timeout=240000
        )
        page.screenshot(path=out / ("route-" + code.replace(",", "-") + ".jpg"), quality=90)
        page.wait_for_function("document.querySelector('#bar').value===100", timeout=240000)
        assert page.locator("h1").inner_text() == end
        assert page.locator("#arrival").inner_text().endswith(end)
        print(code, end, "arrived", flush=True)
        page.click("#endRoute")
        if "--quick" in sys.argv:
            break
    assert not errors, errors
    browser.close()
