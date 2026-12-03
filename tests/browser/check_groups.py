"""Run the same synthetic enterprise journey without client-side JavaScript."""
import json
import sys
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from check_traditional import submit


def run(origin, output):
    output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as driver:
        browser = driver.chromium.launch(channel="chrome")
        for width in (320, 1366):
            ctx = browser.new_context(java_script_enabled=False, viewport={"width": width, "height": 900})
            page = ctx.new_page()
            page.goto(origin + "/simular/")
            page.locator("#id_income").fill("100000")
            page.locator("#id_annex").select_option("I")
            page.locator("#id_accepted").check()
            submit(page, "Estimar tributos", 200)
            expect(page.locator(".summary strong")).to_have_text("R$ 8.825,00")
            page.locator("#id_annex").select_option("mixed")
            submit(page, "Recalcular estimativa", 200)
            for key, annex, revenue in [("g1", "II", "60000"), ("g2", "IV", "40000")]:
                page.locator(f"#id_{key}_annex").select_option(annex)
                page.locator(f"#id_{key}_revenue").fill(revenue)
            submit(page, "Adicionar grupo", 200)
            expect(page.locator("#id_g3_annex")).to_be_visible()
            submit(page, "Remover grupo g3", 200)
            expect(page.locator(".summary strong")).to_have_text("R$ 9.869,00")
            raw = page.locator("pre").text_content()
            data = json.loads(raw)
            assert data["company_cases"][0]["total"] is None
            (output / f"empresa-{width}.json").write_text(raw + "\n", encoding="utf-8")
            page.locator("#id_annex").select_option("I")
            submit(page, "Recalcular estimativa", 200)
            expect(page.locator("#id_g2_revenue")).to_have_value("40000")
            print(f"Chrome {browser.version}, {width}px, JS desligado, OK")
            ctx.close()
        browser.close()


if __name__ == "__main__":
    run(sys.argv[1], Path(sys.argv[2]))
