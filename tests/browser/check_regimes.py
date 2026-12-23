"""Exercise the stateless comparison using synthetic inputs in Chrome with JavaScript disabled."""
import json
from pathlib import Path
import sys

from playwright.sync_api import expect, sync_playwright

from check_traditional import submit


def read_memory(page):
    return json.loads(page.locator("pre").text_content())


def run(origin, directory):
    directory.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as driver:
        browser = driver.chromium.launch(channel="chrome")
        for width in (320, 1366):
            context = browser.new_context(java_script_enabled=False, viewport={"width": width, "height": 900})
            page = context.new_page()
            requests = []
            page.on("request", lambda request: requests.append(request.url))
            page.goto(origin + "/simular/")
            page.get_by_role("link", name="Comparar os quatro enquadramentos").click()
            page.locator("#id_income").fill("100.000,00")
            page.locator("#id_activity").select_option("commerce")
            page.locator("#id_accepted").check()
            submit(page, "Comparar enquadramentos", 200)
            expect(page.locator("#result-heading")).to_be_focused()
            expect(page.locator(".regime-card")).to_have_count(4)
            expect(page.locator(".regime-card").first).to_contain_text("R$ 9.751,63")
            expect(page.locator(".regime-card").last).to_contain_text("R$ 8.200,00")
            initial = page.locator("pre").text_content()
            (directory / f"comercio-{width}.json").write_text(initial + "\n", encoding="utf8")
            page.locator(".regime-card").last.get_by_text("Ver componentes e pendências", exact=True).click()
            expect(page.locator(".regime-card").last.locator("table")).to_be_visible()
            assert page.locator("html").evaluate("(el) => el.scrollWidth === el.clientWidth")
            page.get_by_role("link", name="Voltar aos dados da empresa").click()
            expect(page.locator("#id_income")).to_have_value("100.000,00")
            page.get_by_text("IBS e CBS · base, taxa e créditos", exact=True).click()
            page.locator("#id_cbs_credit").fill("2.500,00")
            page.locator("#id_ibs_credit").fill("0")
            page.locator("#id_income").fill("inválido")
            submit(page, "Aplicar refinamentos", 400)
            expect(page.get_by_role("heading", name="Revise os dados do formulário")).to_be_visible()
            expect(page.locator("#id_cbs_credit")).to_have_value("2.500,00")
            page.locator("#id_income").fill("100000")
            page.locator("#id_activity").select_option("mixed")
            for slot, activity, amount in (("g1", "commerce", "60000"), ("g2", "service", "40000")):
                page.locator("#id_" + slot + "_activity").select_option(activity)
                page.locator("#id_" + slot + "_average").fill(amount)
            page.locator("#id_g2_annex").select_option("factor")
            submit(page, "Aplicar refinamentos", 200)
            first = read_memory(page)
            assert [c["branch"] for c in first["producers"]["traditional"]["company_cases"]] == ["III", "V"]
            page.get_by_text("Simples · histórico, Fator R e opção", exact=True).click()
            for key, amount in (("wages", "336000"), ("pro_labore", "0"), ("cpp", "0"), ("fgts", "0")):
                page.locator("#id_fs_" + key).fill(amount)
            submit(page, "Aplicar refinamentos", 200)
            mixed = read_memory(page)
            assert [c["branch"] for c in mixed["producers"]["traditional"]["company_cases"]] == ["III"]
            assert mixed["producers"]["actual"]["quarter"] == "300000"
            assert mixed["producers"]["presumed"]["accounts"]["CBS"]["net"] == "7900.00"
            (directory / f"mista-{width}.json").write_text(page.locator("pre").text_content() + "\n", encoding="utf8")
            assert all("?" not in url and "100000" not in url for url in requests)
            print(f"Chrome {browser.version}, {width}px, comparação, erro e refinamentos sem JavaScript")
            context.close()
        browser.close()
    for case in ("comercio", "mista"):
        assert (directory / f"{case}-320.json").read_bytes() == (directory / f"{case}-1366.json").read_bytes()


if __name__ == "__main__":
    run(sys.argv[1], Path(sys.argv[2]))
