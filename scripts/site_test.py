"""Run with Playwright and Chromium installed. No external site required."""

import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

from playwright.sync_api import sync_playwright

server = ThreadingHTTPServer(
    ("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory="docs")
)
Thread(target=server.serve_forever, daemon=True).start()
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.goto(f"http://127.0.0.1:{server.server_port}")
    for i, s in [
        (2, "GENESIS"),
        (3, "REUSE"),
        (0, "REUSE"),
        (1, "COMPOSE"),
        (4, "BLOCK"),
        (5, "GENESIS"),
        (6, "BLOCK"),
        (7, "REUSE"),
        (8, "BLOCK"),
        (9, "GENESIS"),
    ]:
        page.select_option("#scenario", str(i))
        page.click("#process")
        page.click("#finish")
        assert page.inner_text("#status").startswith(s)
        if i == 2:
            page.reload()
        if i == 3:
            assert "1 reuse" in page.inner_text("#registry")
    page.click("#reset")
    assert page.inner_text("#count") == "2"
    page.select_option("#scenario", "9")
    page.click("#finish")
    assert "ROLLED BACK" in page.inner_text("#status")
    assert page.inner_text("#count") == "2"
    page.click("#tour [data-i='2']")
    page.select_option("#rule", "amount")
    page.click("#process")
    page.click("#play")
    assert page.inner_text("#play") == "Play"
    page.click("#next")
    assert "Five rows" in page.inner_text("#scene")
    page.click("#rail button:text-is('Reject')")
    assert "Total 80" in page.inner_text("#scene")
    page.click("#finish")
    assert page.inner_text("#count") == "3"
    page.click("#scene button")
    assert "REUSE" in page.inner_text("#status")
    page.click("#finish")
    page.click("#back")
    page.click("#next")
    assert "1 reuse" in page.inner_text("#registry")
    page.click("#reset")
    page.select_option("#scenario", "1")
    for n in range(1, 5):
        page.click("#next")
        assert page.locator(".nodes div").count() == n
    page.fill("#ticket", "Build a spaceship")
    page.click("#finish")
    assert "BLOCK" in page.inner_text("#status")
    page.locator("#inputs input").nth(4).fill("0")
    assert "No payback" in page.inner_text("#outputs")
    page.set_viewport_size({"width": 375, "height": 800})
    assert page.evaluate("document.documentElement.scrollWidth") <= 375
    for case, branch in [
        ("known", "Reuse"),
        ("combine", "Compose"),
        ("novel", "Generate"),
        ("denied", "Block"),
    ]:
        page.click("#" + case)
        assert page.inner_text("#focusName") == branch
        page.click("#wave")
        assert page.inner_text("#focusName") == (
            "Block" if case == "denied" else "Reuse"
        )
        assert page.evaluate("document.documentElement.scrollWidth") <= 375
    page.click("#library")
    assert page.inner_text("#focusName") == "Capability library"
    assert not errors, errors
    browser.close()
server.shutdown()
