"""Chrome journey with synthetic company data, no scripting on the page."""
import json
import sys
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from check_traditional import submit


def memory(page):
    return json.loads(page.locator("pre").text_content())


def run(origin, output):
    output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as driver:
        browser = driver.chromium.launch(channel="chrome")
        for width in (320, 1366):
            context = browser.new_context(java_script_enabled=False, viewport={"width": width, "height": 900})
            page = context.new_page()
            page.set_default_timeout(4000)
            page.goto(origin + "/simular/")
            page.locator("#id_income").fill("100000")
            page.locator("#id_regime").select_option("actual")
            expect(page.locator("#id_annex")).to_be_hidden()
            page.locator("#id_activity").select_option("commerce")
            page.locator("#id_actual_accept").check()
            submit(page, "Estimar tributos", 200)
            assert [row["before"]["monthly"] for row in memory(page)["scenarios"]] == ["2400.00", "4800.00", "8200.00"]
            expect(page.locator(".quick-case")).to_have_count(3)
            for amount in ("R$ 2.400,00", "R$ 4.800,00", "R$ 8.200,00"):
                assert amount in page.locator("table").inner_text()
            page.get_by_text("Detalhar a margem de 30%", exact=True).click()
            assert "R$ 3.000,00" in page.locator(".quick-case").last.inner_text()
            page.get_by_text("Memória de cálculo, premissas e fontes", exact=True).click()
            assert page.locator("html").evaluate("(el) => el.scrollWidth === el.clientWidth")
            assert "Estimativa parcial" in page.locator("body").inner_text()
            for name in ("margens", "ajustes", "compensacao"):
                if name == "ajustes":
                    page.locator("#id_mode").select_option("accounting")
                    for field, value in dict(accounting=80000, irpj_add=20000, irpj_exclude=10000,
                                             csll_add=5000, csll_exclude=0).items():
                        page.locator("#id_" + field).fill(str(value))
                    submit(page, "Recalcular estimativa", 200)
                    assert memory(page)["scenarios"][0]["before"]["total"] == "24150.00"
                if name == "compensacao":
                    page.locator("#id_accounting").fill("100000")
                    for field in ("irpj_add", "irpj_exclude", "csll_add"):
                        page.locator("#id_" + field).fill("0")
                    page.get_by_text("Compensações e elegibilidade", exact=True).click()
                    for tax in ("irpj", "csll"):
                        page.locator(f"#id_{tax}_opening").fill("80000")
                    submit(page, "Recalcular estimativa", 200)
                    assert memory(page)["scenarios"][0]["after"]["total"] == "17800.00"
                (output / f"{name}-{width}.json").write_text(page.locator("pre").text_content() + "\n", encoding="utf8")
            page.locator("#id_mode").select_option("build")
            for field in ("sold", "operating", "financial", "other_income", "other_expenses", "wages", "charges", "tax_expense"):
                page.locator("#id_" + field).fill("200000" if field == "sold" else "0")
            submit(page, "Recalcular estimativa", 200)
            assert memory(page)["accounting"] == "100000.00"
            page.locator("#id_sold").fill("-1")
            submit(page, "Recalcular estimativa", 400)
            expect(page.get_by_text("Revise os campos indicados")).to_be_visible()
            page.locator("#id_sold").fill("200000")
            page.get_by_text("Trocar regime", exact=True).click()
            submit(page, "Lucro Presumido", 200)
            expect(page.locator("#id_income")).to_have_value("100000")
            expect(page.locator("#id_activity")).to_have_value("commerce")
            page.locator("#id_accepted").check()
            submit(page, "Recalcular estimativa", 200)
            assert "accounting" not in memory(page)["inputs"]
            assert memory(page)["accounts"]["CBS"]["debit"] == "10400.00"
            page.get_by_text("Trocar regime", exact=True).click()
            submit(page, "Simples Nacional tradicional", 200)
            page.locator("#id_annex").select_option("I")
            page.locator("#id_accepted").check()
            submit(page, "Recalcular estimativa", 200)
            expect(page.locator(".summary strong")).to_have_text("R$ 8.825,00")
            page.locator("#id_regime").select_option("hybrid")
            submit(page, "Recalcular estimativa", 200)
            assert memory(page)["cbs_percent"] == "10.4"
            page.locator("#id_regime").select_option("actual")
            page.locator("#id_actual_accept").check()
            submit(page, "Recalcular estimativa", 200)
            assert "annex" not in memory(page)["inputs"]
            assert memory(page)["quarter"] == "300000"
            print(f"Chrome {browser.version}, {width}px, quatro regimes, três modos, sem JavaScript")
            context.close()
        browser.close()


if __name__ == "__main__":
    run(sys.argv[1], Path(sys.argv[2]))
