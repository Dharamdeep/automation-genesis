"""Local Chromium regression for both simulated loops."""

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
    page.set_default_timeout(4000)
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.goto(f"http://127.0.0.1:{server.server_port}")

    page.wait_for_selector("#hList button")
    assert "140 min" in page.locator("#hList button").first.inner_text()
    page.select_option("#hMetric", "tickets")
    page.locator("#hList button").first.click()
    assert "recurring" in page.inner_text("#hTitle")
    page.locator("#hList button").filter(has_text="Duplicate").click()
    page.click("#outcomes button:last-child")
    assert page.inner_text("#focusName") == "Recommend"

    def start(i: int):
        page.select_option("#scenario", str(i))
        page.click("#process")

    def next_action(n=1):
        for _ in range(n):
            page.locator("#controls button").first.click()

    for i, tag in enumerate(
        [
            "REUSE",
            "COMPOSE",
            "TRIAGE",
            "TRIAGE",
            "BLOCK",
            "TRIAGE",
            "TRIAGE",
            "REUSE",
            "BLOCK",
            "REUSE",
        ]
    ):
        start(i)
        assert page.inner_text("#status").startswith(tag)
        if i == 1:
            next_action(4)
            page.locator("#controls button").last.click()
            assert "declined" in page.inner_text("#scene")
        if i == 5:
            next_action(3)
            assert "REJECTED" in page.inner_text("#status")
        if i == 9:
            next_action()
            assert "failed" in page.inner_text("#scene")
    start(2)
    next_action(4)
    page.locator("#controls button").last.click()
    assert page.inner_text("#count") == "2"
    start(2)
    next_action(6)
    assert page.inner_text("#count") == "2"
    next_action()
    assert page.inner_text("#count") == "3"
    assert "rollout" in page.inner_text("#hTitle")
    next_action(2)
    assert "CLOSED" in page.inner_text("#status")
    page.click("#reset")
    assert page.inner_text("#count") == "2"
    page.locator("#inputs input").nth(4).fill("0")
    assert "No payback" in page.inner_text("#outputs")
    for width in [1440, 1024, 820, 390, 320]:
        page.set_viewport_size({"width": width, "height": 900})
        for id in ["known", "novel", "combine", "denied"]:
            page.click("#" + id)
            assert page.evaluate("document.documentElement.scrollWidth") <= width
        page.locator("#offline button").last.click()
        assert page.inner_text("#focusName") == "Release"
    assert not errors, errors
    browser.close()
server.shutdown()
