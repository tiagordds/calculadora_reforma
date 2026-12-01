"""Exercise the quick form with JavaScript disabled in desktop and mobile Chrome."""
import argparse
import json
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
            page.goto(origin + "/")
            page.keyboard.press("Tab")
            expect(page.get_by_role("link", name="Iniciar simulação rápida")).to_be_focused()
            page.keyboard.press("Enter")
            expect(page).to_have_url(origin + "/simular/")
            page.get_by_label("Faturamento da empresa").fill("100.000,00")
            page.get_by_label("Anexo do Simples").select_option("I")
            page.get_by_role("checkbox").check()
            submit(page, "Estimar tributos", 200)
            expect(page.locator("#result-heading")).to_be_focused()
            expect(page.locator(".summary strong")).to_have_text("R$ 8.825,00")
            page.get_by_text("Informar receitas reais", exact=True).click()
            page.get_by_label("Receita de 02/2026").fill("80000")
            submit(page, "Recalcular estimativa", 200)
            expect(page.locator(".summary strong")).to_have_text("R$ 8.793,22")
            page.get_by_label("Anexo do Simples").select_option("factor")
            submit(page, "Recalcular estimativa", 200)
            expect(page.locator(".summary strong")).to_have_count(2)
            page.get_by_text("Informar folha e pró-labore", exact=True).click()
            for key, value in dict(wages="300000", pro_labore="30400", cpp="0", fgts="0").items():
                page.locator("#id_" + key).fill(value)
            submit(page, "Recalcular estimativa", 200)
            expect(page.locator("#result-heading")).to_be_focused()
            expect(page.locator(".quick-case h3")).to_have_text("Anexo III · faixa 4")
            page.get_by_text("Memória de cálculo, premissas e fontes").click()
            raw = page.locator("pre").inner_text()
            memory = json.loads(raw)
            assert memory["engines"] == [] and memory["history"]["total"] == "1180000.00"
            assert memory["fs12"] == "330400" and memory["inputs"]["history"]["2026-02"] == "80000"
            assert page.locator("html").evaluate("e => e.scrollWidth === e.clientWidth")
            (output / f"refinado-{width}.json").write_text(raw + "\n", encoding="utf-8")
            page.get_by_label("Anexo do Simples").select_option("industry")
            submit(page, "Recalcular estimativa", 200)
            expect(page.locator(".quick-case h3")).to_have_text("Anexo II · faixa 4")
            assert json.loads(page.locator("pre").text_content())["history"]["total"] == "1180000.00"
            page.get_by_label("Anexo do Simples").select_option("legal")
            submit(page, "Recalcular estimativa", 200)
            expect(page.locator("#result-heading")).to_have_text("Parcial")
            page.get_by_text("Refinar a contribuição patronal de março", exact=True).click()
            page.locator("#id_employer_profile").select_option("ordinary")
            page.locator("#id_employee_base").fill("0")
            page.locator("#id_individual_base").fill("3000")
            submit(page, "Recalcular estimativa", 200)
            expect(page.locator("#result-heading")).to_have_text("Estimativa condicional")
            case, = json.loads(page.locator("pre").text_content())["scenarios"]
            assert case["complete"] and case["external"]["components"]["RAT sobre empregados e avulsos"] == "0.00"
            (output / f"advocacia-{width}.json").write_text(page.locator("pre").text_content() + "\n", encoding="utf-8")
            page.get_by_label("Faturamento da empresa").fill("350000")
            submit(page, "Recalcular estimativa", 200)
            expect(page.locator(".quick-case h3")).to_have_text("Anexo IV · faixa 6")
            expect(page.get_by_text("DAS integral em aberto.", exact=False).first).to_be_visible()
            print(f"Chrome {browser.version} · {width}px · fluxo completo · JavaScript desligado")
            ctx.close()
        browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("origin")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    run(args.origin, args.output)
