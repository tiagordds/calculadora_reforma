"""Exercise both trajectories without JavaScript or a fiscal backend."""
import json
import sys
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from check_traditional import submit


def run(origin, output):
    output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as driver:
        browser = driver.chromium.launch(channel="chrome")
        for width in (320,1366):
            context = browser.new_context(java_script_enabled=False, viewport={"width":width,"height":900})
            page = context.new_page()
            page.goto(origin + "/simular/")
            page.locator("#id_income").fill("100000")
            page.locator("#id_regime").select_option("hybrid")
            page.locator("#id_annex").select_option("I")
            page.locator("#id_accepted").check()
            submit(page,"Estimar tributos",200)
            expect(page.locator("#result-heading")).to_have_text("Estimativa bruta híbrida")
            expect(page.get_by_text("R$ 17.957,13",exact=True).first).to_be_visible()
            page.locator("#id_meaning").select_option("price")
            page.get_by_text("Refinar a trajetória híbrida, opção e créditos",exact=True).click()
            page.locator("#id_hy_cbs").fill("10")
            page.locator("#id_hy_exclusion").fill("2700")
            page.locator("#id_hy_credit_mode").select_option("declared")
            page.locator("#id_hy_cbs_credit").fill("1500")
            page.locator("#id_hy_ibs_credit").fill("15")
            submit(page,"Recalcular estimativa",200)
            expect(page.get_by_text("R$ 14.202,31",exact=True).first).to_be_visible()
            raw = page.locator("pre").text_content()
            assert json.loads(raw)["engines"] == []
            (output / f"hibrido-{width}.json").write_text(raw+"\n",encoding="utf-8")
            page.locator("#id_regime").select_option("traditional")
            submit(page,"Recalcular estimativa",200)
            expect(page.locator(".summary strong")).to_have_text("R$ 8.825,00")
            page.locator("#id_regime").select_option("hybrid")
            submit(page,"Recalcular estimativa",200)
            expect(page.get_by_text("R$ 14.202,31",exact=True).first).to_be_visible()
            print(f"Chrome {browser.version} · {width}px · híbrido e troca de trajetória · JS desligado")
            context.close()
        browser.close()


if __name__ == "__main__":
    run(sys.argv[1],Path(sys.argv[2]))
