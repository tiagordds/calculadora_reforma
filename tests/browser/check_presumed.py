"""Exercise the initial submission and in-place refinement without JavaScript."""
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright
from check_traditional import submit


def run(origin, directory):
    directory.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as driver:
        browser = driver.chromium.launch(channel="chrome")
        for width in (320, 1366):
            context = browser.new_context(java_script_enabled=False, viewport={"width": width, "height": 900})
            page = context.new_page()
            page.goto(origin + "/simular/")
            page.locator("#id_regime").select_option("presumed")
            page.locator("#id_income").fill("100000")
            assert not page.locator("#id_annex").is_visible()
            page.locator("#id_activity").select_option("commerce")
            page.locator("#id_lp_accept").check()
            submit(page, "Estimar tributos", 200)
            assert json.loads(page.locator("pre").text_content())["profit"]["total"] == "6840.00"
            page.get_by_text("Refinar receitas e bases de consumo por atividade", exact=True).click()
            page.get_by_text("Receitas da atividade", exact=True).click()
            page.locator("#id_single_mar").fill("120000")
            submit(page, "Recalcular estimativa", 200)
            raw = page.locator("pre").text_content()
            assert json.loads(raw)["profit"]["revenue"] == "320000"
            (directory / f"presumido-{width}.json").write_text(raw + "\n", encoding="utf-8")
            print(f"Chrome {browser.version}, {width}px, sem JavaScript")
            context.close()
        browser.close()


if __name__ == "__main__":
    run(sys.argv[1], Path(sys.argv[2]))
