"""Run after building the UI and starting the API (requires Playwright)."""

import os
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
    p = b.new_page(viewport={"width": 1400, "height": 980})
    p.set_default_timeout(8000)
    errors = []
    p.on("pageerror", lambda err: errors.append(str(err)))
    p.goto(os.getenv("COUNTERCASE_URL", "http://127.0.0.1:8000"))

    def ready():
        p.get_by_text("Wrong answer", exact=True).first.wait_for()
        p.wait_for_selector("[aria-label=Challenge]:enabled")

    ready()
    for lang in ["cpp", "python", "java"]:
        p.get_by_label("Language").select_option(lang)
        ready()
        for key in [
            "profit",
            "atleast",
            "alternating",
            "rising",
            "last",
            "exact",
            "first",
            "maximum",
            "shortest",
        ]:
            p.get_by_label("Challenge").select_option(key)
            ready()
    p.get_by_text("Use reduced input").click()
    p.locator("textarea").fill("return 1;")
    p.get_by_text("Test input").click()
    p.get_by_text("Checks passed").wait_for()
    p.get_by_text("1 saved").wait_for()
    p.get_by_role("button", name="Measure steps").click()
    p.get_by_role("region", name="Performance results").wait_for()
    assert p.locator(".profile-table tbody tr").count() == 4
    p.reload()
    ready()
    p.get_by_text("1 saved").wait_for()
    p.get_by_text("Restore", exact=True).click()
    p.get_by_text("Checks passed").wait_for()
    assert p.locator("textarea").input_value() == "return 1;"
    p.get_by_label("Challenge").select_option("profit")
    ready()
    p.get_by_text("Restore", exact=True).click()
    p.get_by_text("Checks passed").wait_for()
    assert p.get_by_label("Challenge").input_value() == "shortest"
    p.get_by_text("Clear", exact=True).click()
    p.get_by_text("0 saved").wait_for()
    p.set_viewport_size({"width": 375, "height": 820})
    assert p.evaluate("document.documentElement.scrollWidth") == 375
    assert not errors, errors
    print(
        "27 starters, persistence, restore across challenges, profiling, mobile passed"
    )
    b.close()
