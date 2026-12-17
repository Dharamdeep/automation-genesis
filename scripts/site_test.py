"""Local Chromium regression for omnichannel intake and four support layers."""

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

    page.wait_for_selector("#cxChannels button")
    assert page.is_visible(".hero .art img")
    page.click('nav a[href="#walkthrough"]')
    page.wait_for_selector("#walkNext:enabled")
    for step in range(7):
        assert page.inner_text("#walkCount").startswith("2" if step < 5 else "3")
        assert page.locator("#walkAgents span").count() == (2 if step < 5 else 3)
        assert page.inner_text("#repoCount") == ("2" if step < 5 else "3")
        if step == 2:
            assert "Transaction 2" in page.inner_text("#walkText")
        if step == 4:
            page.click("#walkHold")
            assert page.inner_text("#repoCount") == "2"
            page.click("#walkNext")
            assert page.inner_text("#walkNext") == "Approve automation"
        if step == 6:
            assert "without another approval" in page.inner_text("#walkLabel")
        page.click("#walkNext")
    assert page.inner_text("#walkCount").startswith("2")
    for button in page.locator("#views button").all():
        button.click()
        links = page.locator("#suggestions a")
        assert links.count() == 3
        for link in links.all():
            assert page.locator(link.get_attribute("href")).count() == 1
    assert "First build" in page.inner_text("#suggestions")
    assert not page.locator('#value, a[href="#value"]').count()
    page.click("#views button:first-child")
    assert page.inner_text("#explore h2") == "Find a demo"
    assert page.locator("#explore input").count() == 0
    page.locator("#suggestions a", has_text="Repair a duplicate report").click()
    assert page.input_value("#cxExample") == "build"
    page.wait_for_selector("#seedNext:enabled")
    assert "0 workflows" in page.inner_text("#seedCount").lower()
    page.click("#seedNext")
    assert "4 of 4" in page.inner_text("#seedCRM")
    assert "2 of 2" in page.inner_text("#seedCache")
    page.click("#seedNext")
    assert "2 agents" in page.inner_text("#seedCount").lower()
    page.evaluate(
        "() => { window.Audio=class{play(){return Promise.reject()} pause(){}} }"
    )
    for channel, scenario in enumerate(["reuse", "compose", "build", "prevent"]):
        page.locator("#cxChannels button").nth(channel).click()
        page.select_option("#cxExample", scenario)
        assert page.is_visible("#cxForm") == (channel in (1, 3))
        if channel == 1:
            assert page.inner_text("#cxCategory") == "Access request"
            assert page.inner_text("#cxActions button") == "Submit request →"
        if channel == 3:
            assert "L1 Support" in page.inner_text("#cxMail")
            assert "Hi L1 Support Team" in page.input_value("#cxBody")
            assert page.inner_text("#cxActions button") == "Send email →"
        for _ in range(15):
            if page.inner_text("#cxState") == "Closed":
                break
            page.locator("#cxActions button").first.click()
        assert page.inner_text("#cxState") == "Closed"
        assert "Verified" in page.inner_text("#cxTools")
        if scenario == "build":
            assert "Reused automatically" in page.inner_text("#cxGate")
            assert page.inner_text("#repoCount") == "3"
            assert "Reused" in page.inner_text("#repoStatus")
            assert "verified" in page.inner_text("#repoHistory")
            assert page.locator("#cxAttempts .retry").count() == 2
            assert "ledger" in page.inner_text("#cxGuide")
        if channel in (1, 3):
            assert page.inner_text("#cxReceipt")
    page.click("#cxAgain")
    page.wait_for_selector("#hList button")
    assert "140 min" in page.locator("#hList button").first.inner_text()
    page.select_option("#hMetric", "tickets")
    page.locator("#hList button").first.click()
    assert "recurring" in page.inner_text("#hTitle")
    page.locator("#hList button").filter(has_text="Duplicate").click()
    assert page.locator(".flow article").count() == 4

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
            next_action()
            assert "REJECTED" in page.inner_text("#status")
        if i == 9:
            next_action()
            assert "failed" in page.inner_text("#scene")
    start(2)
    next_action(2)
    page.locator("#controls button").last.click()
    assert page.inner_text("#count") == "2"
    start(2)
    next_action(2)
    assert page.inner_text("#count") == "2"
    next_action()
    assert page.inner_text("#count") == "3"
    assert "newly released" in page.inner_text("#repeatFix")
    assert "rollout" in page.inner_text("#hTitle")
    next_action()
    assert "CLOSED" in page.inner_text("#status")
    page.click("#reset")
    assert page.inner_text("#count") == "2"
    for width in [1440, 1024, 820, 390, 320]:
        page.set_viewport_size({"width": width, "height": 900})
        for id in ["known", "novel", "combine", "repeatFix"]:
            page.click("#" + id)
            actual = page.evaluate("document.documentElement.scrollWidth")
            assert actual <= width, f"{id} at {width}px rendered {actual}px wide"
            assert (
                page.input_value("#scenario")
                == {"known": "0", "novel": "2", "combine": "1", "repeatFix": "3"}[id]
            )
    page.add_style_tag(content="#tour button {font-family: 'DejaVu Sans', sans-serif}")
    assert page.evaluate("document.documentElement.scrollWidth") <= 320
    assert page.locator("#tour button").evaluate_all(
        "(buttons) => buttons.every(b => b.scrollWidth <= b.clientWidth)"
    )
    assert not errors, errors
    browser.close()
server.shutdown()
