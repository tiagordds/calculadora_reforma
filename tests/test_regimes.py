"""March company examples. Expected amounts come from hand calculations and the quick 03–06 references."""
import json
from decimal import Decimal as D
from io import StringIO
from pathlib import Path
from urllib.parse import urlencode

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError

PATH = "/simular/comparar/"
BASE = dict(edition="rapida-06", comparison_edition="comparador-01", unit="monthly", income="100000",
            activity="commerce", accepted="on", period="2027-03", mode="margin")


def post(client, fields):
    return client.post(PATH, urlencode(fields), content_type="application/x-www-form-urlencoded")


def run(client, **changes):
    response = post(client, BASE | changes)
    assert response.status_code == 200, response.context["form"].errors
    return response.context["memory"]


@pytest.mark.parametrize("unit,income", [("monthly", "100000"), ("annual", "1200000")])
def test_first_four_regimes(client, unit, income):
    memory = run(client, unit=unit, income=income)
    sn, hybrid, lp, real = memory["cards"]
    assert memory["same_march_price"] and memory["groups"][0]["price"] == 110500
    # RBT12 1.2M, effective 8.825%; group price includes the regular debits.
    assert sn["cases"][0]["subtotal"] == D("9751.63")
    assert hybrid["cases"][0]["subtotal"] == D("7457.13")
    assert lp["cases"][0]["subtotal"] == 2280
    assert [r["before_monthly"] for r in real["cases"]] == [2400, 4800, 8200]
    assert [r["subtotal"] for r in real["cases"]] == [None] * 3
    assert real["nature"] == "Cenário hipotético"
    assert all(r["values"] == {"CBS": 10400, "IBS": 100} for r in memory["basket"]["rows"])
    assert "brutos" in memory["basket"]["basis"] and len(memory["basket"]["rows"]) == 3
    assert "ranking" not in memory and "difference" not in memory


def test_refined_and_unknown_accounts(client):
    first = run(client)["producers"]
    refined = run(client, ibs_credit="0", cbs_credit="2500", icms_net="0", payroll="0",
                  single_exclusion="10000", single_base="90000", lp_eligibility="declared")
    lp = refined["producers"]["presumed"]
    assert lp["eligibility"] == "Declarada" and lp["payroll"] == 0
    assert first["presumed"]["payroll"] is None and first["actual"]["accounts"]["IBS"]["net"] is None
    assert lp["accounts"]["IBS"]["appropriated"] == 0 and lp["accounts"]["IBS"]["net"] == 90
    assert lp["known"] == 2280 + 90 + 6860
    assert refined["groups"][0]["traditional"] == 109450
    assert [row["subtotal"] for row in refined["basket"]["rows"]] == [6950] * 3
    assert "líquidos" in refined["basket"]["basis"]


def test_mixed_company_and_factor_refinement(client):
    shared = dict(activity="mixed", g2_activity="commerce", g2_average="60000", g7_activity="service",
                  g7_annual="480000", g7_annex="factor", payroll="3000", cbs_credit="500")
    first = run(client, **shared)
    refined = run(client, **shared, fs_wages="300000", fs_pro_labore="36000", fs_cpp="0", fs_fgts="0")
    for key in ("traditional", "hybrid"):
        for m, branches in ((first, ["III", "V"]), (refined, ["III"])):
            producer = m["producers"][key]
            cases = producer.get("company_cases", producer.get("hybrid_cases"))
            assert [case["branch"] for case in cases] == branches
            assert all([g["id"] for g in case["groups"]] == ["g2", "g7"] for case in cases)
    lp = refined["producers"]["presumed"]
    assert lp["profit"]["revenue"] == 300000
    assert [g["quarter"] for g in lp["profit"]["groups"]] == [180000, 120000]
    assert lp["profit"]["irpj_base"] == 52800 and lp["profit"]["csll_base"] == 60000
    assert lp["known"] == 4440 + 9900 + 3000
    assert sum(g["traditional"] for g in refined["groups"]) == 110500


def test_quarterly_csll_and_compensations(client):
    above = run(client, single_jan="1050000.01")["producers"]["presumed"]
    assert above["profit"]["revenue"] == D("1250000.01") and above["profit"]["csll"] is None
    assert any("CSLL" in reason for reason in above["pending"])
    inputs = dict(mode="accounting", accounting="80000", irpj_add="20000", irpj_exclude="10000",
                  csll_add="5000", csll_exclude="0", irpj_opening="20000")
    partial = run(client, **inputs)
    row = partial["producers"]["actual"]["scenarios"][0]
    assert row["before"]["total"] == 24150 and row["after"]["csll"] is None
    assert row["after"]["irpj"] == 10500 and row["after"]["additional"] == 1000
    assert partial["cards"][3]["cases"][0]["subtotal"] == D("3833.33")
    row = run(client, **inputs, csll_opening="0")["producers"]["actual"]["scenarios"][0]
    assert row["after"]["total"] == 19150
    assert row["accounts"]["CSLL"]["used"] == 0 and row["accounts"]["IRPJ"]["used"] == 20000


def test_industry_unknown_price_and_special(client):
    for changes in (dict(activity="industry"), dict(cbs_unknown="on")):
        result = run(client, **changes)
        assert not result["same_march_price"] and not result["basket"]["rows"]
        assert result["groups"][0]["traditional"] == 100000 and result["groups"][0]["price"] is None
        assert "nominal" in result["groups"][0]["traditional_origin"]
    own_price = run(client, single_traditional="115000", standing="absent")
    assert not own_price["same_march_price"] and own_price["groups"][0]["traditional"] == 115000
    assert "Impedimento" in own_price["cards"][0]["eligibility"]
    special = run(client, activity="special")
    assert not special["basket"]["rows"] and not special["groups"]
    assert all(c["completeness"] == "Não calculado" for c in special["cards"])
    assert all(c["pending"] for c in special["cards"])


def test_sixth_band_and_january_history(client):
    m = run(client, traditional_rbt="3900000", hybrid_rbt="3900000", local_status="unknown")
    assert m["producers"]["traditional"]["company_cases"][0]["das"] is None
    assert m["producers"]["hybrid"]["hybrid_cases"][0]["territorial_pending"]
    assert all(c["cases"][0]["subtotal"] > 0 and c["pending"] for c in m["cards"][:2])
    m = run(client, single_jan="80000", single_feb="90000", **{"traditional_2027-01": "95000"})
    assert m["producers"]["traditional"]["history"]["total"] == 1195000
    assert m["producers"]["hybrid"]["hybrid_history"]["total"] == 1180000
    assert m["producers"]["actual"]["quarter"] == 270000


def test_mixed_special_group_requires_confirmation(client):
    m = run(client, activity="mixed", g1_activity="commerce", g1_average="60000",
            g2_activity="special", g2_average="40000")
    assert m["inputs"]["g1_average"] == 60000 and m["inputs"]["g2_average"] == 40000
    assert all(c["completeness"] == "Não calculado" for c in m["cards"])
    assert not m["basket"]["rows"]


def test_missing_simple_parameters_preserves_quarterly_results(client, monkeypatch):
    from parameters import quick
    from parameters.catalog import CatalogError

    def unavailable(*args):
        raise CatalogError("Parâmetro sintético indisponível.")

    monkeypatch.setattr(quick, "load_assumptions", unavailable)
    response = post(client, BASE)
    assert response.status_code == 503
    sn, hybrid, lp, real = response.context["memory"]["cards"]
    assert sn["technical"] == hybrid["technical"] == "Parâmetros indisponíveis"
    assert lp["cases"][0]["subtotal"] == 2280 and real["cases"][2]["before_monthly"] == 8200


def test_custom_margin_and_build(client):
    m = run(client, mode="build", other_income="0", sold="120000", operating="60000", financial="5000",
            other_expenses="5000", wages="10000", charges="0", tax_expense="0", no_adjustments="on",
            payroll="10000", irpj_opening="0", csll_opening="0")
    assert m["producers"]["actual"]["accounting"] == 100000
    assert m["cards"][3]["cases"][0]["subtotal"] == D("19333.33")
    m = run(client, margin="5", irpj_opening="0", csll_opening="0")
    assert len(m["cards"][3]["cases"]) == 1 and m["cards"][3]["cases"][0]["subtotal"] == 1200


@pytest.mark.parametrize("extra,field", [
    (dict(income="-1"), "income"), (dict(accepted=""), "accepted"), (dict(period="2027-02"), "period"),
    (dict(single_base="100001"), "single_base"), (dict(single_exclusion="110000"), "single_exclusion"),
    (dict(activity="mixed", g3_average="200"), "g3_activity"),
    (dict(activity="mixed", g2_activity="commerce", g2_average="200"), "income"),
    (dict(cbs_unknown="fake"), "cbs_unknown"), (dict(injected="yes"), "__all__"),
])
def test_server_validation_preserves_other_fields(client, extra, field):
    response = post(client, BASE | dict(payroll="123") | extra)
    assert response.status_code == 400 and field in response.context["form"].errors
    assert response.context["form"]["payroll"].value() == "123"
    assert response.context["memory"] is None


def test_private_entry_and_replay(client, tmp_path):
    assert PATH.encode() in client.get("/simular/").content
    response = client.get(PATH)
    assert response.status_code == 200 and "no-store" in response["Cache-Control"]
    assert "noindex" in response["X-Robots-Tag"] and b"csrfmiddlewaretoken" in response.content
    assert client.get(PATH + "?income=123").status_code == 400
    assert post(client, [*BASE.items(), ("income", "0")]).status_code == 400
    memory = run(client, income="0", payroll="0")
    output = tmp_path / "comparison.json"
    output.write_text(json.dumps(memory, default=str), encoding="utf8")
    call_command("replay_regimes", output)
    memory["cards"][1]["cases"][0]["subtotal"] = "9999"
    output.write_text(json.dumps(memory, default=str), encoding="utf8")
    with pytest.raises(CommandError, match="divergiu"):
        call_command("replay_regimes", output)


@pytest.mark.parametrize("name", ["rapida01/refinado", "rapida02/advocacia", "rapida03/empresa",
                                 "rapida04/hibrido", "rapida05/comercio", "rapida06/margens",
                                 "rapida06/ajustes", "rapida06/compensacao"])
def test_archived_quick_editions(name):
    root = Path(__file__).resolve().parents[1] / "docs/evidencias"
    call_command("replay_quick", root / (name + ".json"), stdout=StringIO())


@pytest.mark.parametrize("name", ["comercio", "mista"])
def test_archived_comparison(name):
    root = Path(__file__).resolve().parents[1] / "docs/evidencias/comparador01"
    call_command("replay_regimes", root / (name + ".json"), stdout=StringIO())


def test_twelve_groups_and_half_cent_debits(client):
    groups = {}
    for i in range(1, 13):
        groups[f"g{i}_activity"] = "commerce"
        groups[f"g{i}_average"] = "10000"
    m = run(client, activity="mixed", income="120000", **groups)
    assert len(m["groups"]) == 12 and sum(g["price"] for g in m["groups"]) == 132600
    assert m["producers"]["actual"]["quarter"] == 360000
    m = run(client, income="5", cbs_rate="1.1", cbs_credit="0", ibs_credit="0")
    assert all(r["values"] == {"CBS": D("0.06"), "IBS": D("0.01")} for r in m["basket"]["rows"])
    assert m["cards"][1]["cases"][0]["parts"]["IBS líquido"] == D("0.01")
