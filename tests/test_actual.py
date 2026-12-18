"""Independent arithmetic from Prompt 19, cases A–F, in reais."""
import json
from decimal import Decimal as D
from urllib.parse import urlencode

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError

BASE = dict(edition="rapida-06", regime="actual", activity="commerce", income="100000",
            period="2027-03", unit="monthly", mode="margin", accepted="on")


def post(client, data):
    return client.post("/simular/", urlencode(data), content_type="application/x-www-form-urlencoded")


def run(client, **changes):
    response = post(client, BASE | changes)
    assert response.status_code == 200
    return response.context["memory"]


@pytest.mark.parametrize("unit,income", [("monthly", "100000"), ("annual", "1200000")])
def test_first_submission(client, unit, income):
    data = BASE | dict(unit=unit, income=income, annex="unknown", actual_accept="on")
    del data["mode"], data["accepted"]
    result = post(client, data).context["memory"]
    assert result["quarter"] == 300000 and result["march"] == 100000
    assert [row["before"]["monthly"] for row in result["scenarios"]] == [2400, 4800, 8200]
    assert result["march_known"] is None and result["payroll"] is None
    assert result["accounts"]["CBS"]["net"] is None
    assert result["territorial"]["ICMS"]["due"] is None
    assert all(row["after"]["total"] is None for row in result["scenarios"])


@pytest.mark.parametrize("margin,expected", [
    ("5", (15000, 2250, 0, 1350, 3600, 1200)), ("10", (30000, 4500, 0, 2700, 7200, 2400)),
    ("20", (60000, 9000, 0, 5400, 14400, 4800)), ("30", (90000, 13500, 3000, 8100, 24600, 8200)),
    ("40", (120000, 18000, 6000, 10800, 34800, 11600)), ("0", (0, 0, 0, 0, 0, 0)),
    ("-10", (-30000, 0, 0, 0, 0, 0))])
def test_margins(client, margin, expected):
    row, = run(client, margin=margin, irpj_opening="0", csll_opening="0", accounting="99")["scenarios"]
    assert (row["accounts"]["IRPJ"]["adjusted"], *row["after"].values()) == expected
    assert row["before"] == row["after"]


@pytest.mark.parametrize("opening,used,remaining", [("20000", 20000, 0), ("30000", 30000, 0), ("80000", 30000, 50000)])
def test_loss_limit(client, opening, used, remaining):
    row, = run(client, mode="accounting", accounting="100000", no_adjustments="on",
               irpj_opening=opening, csll_opening="80000")["scenarios"]
    assert row["accounts"]["IRPJ"]["used"] == used
    assert row["accounts"]["IRPJ"]["remaining"] == remaining
    assert row["accounts"]["CSLL"]["closing"] == 50000
    if used == 30000:
        assert row["after"]["total"] == 17800 and row["after"]["additional"] == 1000


def test_different_adjustments_and_loss(client):
    row, = run(client, mode="accounting", accounting="80000", irpj_add="20000", irpj_exclude="10000",
               csll_add="5000", csll_exclude="0", irpj_opening="0", csll_opening="0")["scenarios"]
    assert tuple(row["after"].values()) == (13500, 3000, 7650, 24150, 8050)
    row, = run(client, mode="accounting", accounting="-30.000,00", no_adjustments="on",
               irpj_opening="15", csll_opening="0")["scenarios"]
    assert row["after"]["total"] == 0
    assert row["accounts"]["IRPJ"]["closing"] == 30015
    assert row["accounts"]["CSLL"]["generated"] == 30000
    row, = run(client, mode="accounting", accounting="-100", irpj_add="200", irpj_exclude="0")["scenarios"]
    assert row["before"]["irpj"] == 15 and row["before"]["csll"] is None


@pytest.mark.parametrize("amount,extra", [("59999.99", "0"), ("60000", "0"), ("60000.01", "0"), ("60000.05", "0.01")])
def test_additional_boundary(client, amount, extra):
    row, = run(client, mode="accounting", accounting=amount, no_adjustments="on")["scenarios"]
    assert row["before"]["additional"] == D(extra)


def test_group_distribution(client):
    result = run(client, activity="mixed", g1_activity="commerce", g1_average="60000",
                 g5_activity="service", g5_annual="480000", margin="20")
    assert result["scenarios"][0]["before"]["monthly"] == 4800
    assert result["groups"][1]["origins"] == ["derivada do ano"] * 3
    groups = {}
    for i in range(1, 13):
        groups[f"g{i}_activity"] = "industry"
        groups[f"g{i}_average"] = "10000"
    result = run(client, activity="mixed", income="120000", g3_jan="0", g1_mar="20000", margin="25",
                 cbs_credit="2500", **groups)
    assert result["quarter"] == 360000 and result["march"] == 130000
    assert result["scenarios"][0]["before"]["additional"] == 3000
    assert result["accounts"]["CBS"]["net"] == 11020
    assert "IPI" in result["territorial"]
    assert run(client, activity="mixed")["scenarios"][0]["before"]["monthly"] == 2400


def test_build_does_not_duplicate(client):
    fields = dict(mode="build", accounting="-100", other_income="2000", sold="100000", wages="50000",
                  operating="50000", financial="1000", other_expenses="1000", charges="10000", tax_expense="10000",
                  payroll="10000", purchases="200000", no_adjustments="on", cbs_credit="2500", ibs_credit="25")
    result = run(client, **fields)
    assert result["accounting"] == 80000
    assert result["march_known"] == 17975
    assert run(client, **(fields | {"sold": ""}))["scenarios"] == []
    assert run(client, mode="accounting", accounting="80000")["scenarios"] == []
    assert run(client, single_mar="0", irpj_opening="0", csll_opening="0")["scenarios"][0]["revenue_percent"] is None


@pytest.mark.parametrize("fields", [dict(mode="bogus"), dict(margin="NaN"), dict(irpj_opening="-1"),
                                   dict(accounting="--5"), dict(period="2027-02"), dict(g13_average="1"),
                                   dict(activity="mixed", g1_average="0", g1_annual="1"),
                                   dict(mode="build", no_adjustments="on", irpj_add="2")])
def test_bad_requests(client, fields):
    assert post(client, BASE | fields).status_code == 400


def test_current_rates_and_replay(client, tmp_path):
    for regime in ("presumed", "actual", "hybrid"):
        if regime == "hybrid":
            data = dict(edition="rapida-06", regime=regime, annex="I", income="100000", unit="monthly",
                        accepted="yes", period="2027-03", hy_credit_mode="declared", hy_cbs_credit="2500", hy_ibs_credit="25")
        else:
            data = BASE | dict(regime=regime, cbs_credit="2500", ibs_credit="25")
            if regime == "presumed":
                del data["mode"]
        result = post(client, data).context["memory"]
        accounts = result["hybrid_cases"][0]["accounts"] if regime == "hybrid" else result["accounts"]
        assert sorted((a["debit"], a["net"]) for a in accounts.values()) == [(100, 75), (10400, 7900)]
        path = tmp_path / "memory.json"
        path.write_text(json.dumps(result, default=str), encoding="utf8")
        call_command("replay_quick", path)

        saved = json.loads(path.read_text(encoding="utf8"))
        saved["rate_review"]["reference_percent"] = "10"
        path.write_text(json.dumps(saved), encoding="utf8")
        with pytest.raises(CommandError):
            call_command("replay_quick", path)
    assert run(client, cbs_rate="10")["accounts"]["CBS"]["debit"] == 10000
    assert run(client, cbs_unknown="on")["accounts"]["IBS"]["debit"] == 100


def test_partial_quarter_preserves_march(client):
    result = run(client, income="", single_mar="100000", mode="accounting", accounting="-10",
                 no_adjustments="on", icms_net="100", payroll="0")
    assert result["groups"][0]["origins"] == ["desconhecida", "desconhecida", "informada"]
    assert result["quarter"] is None and result["accounts"]["CBS"]["debit"] == 10400
    assert result["march_known"] == 100 and result["scenarios"][0]["after"]["total"] == 0
    assert run(client, activity="special")["completeness"] == "Não calculado"
    assert post(client, BASE | dict(accepted="bogus")).status_code == 400


def test_confirmed_zero_and_complete_coverage(client):
    result = run(client, margin="20", irpj_opening="0", csll_opening="0", ibs_credit="25",
                 cbs_credit="2500", icms_net="1500", ordinary_payroll="on", employees="10000",
                 individuals="2000", rat="2", fap="1,5", third_parties="100")
    assert result["march_known"] == 12275 and result["scenarios"][0]["subtotal"] == 17075
    assert result["completeness"] == "Completo no recorte"
    assert result["groups"][0]["price"] == 110500
    assert run(client)["accounts"]["CBS"]["opening"] is None
    assert run(client, income="")["completeness"] == "Não calculado"
    assert run(client, margin="0", income="0")["scenarios"][0]["after"]["total"] == 0
