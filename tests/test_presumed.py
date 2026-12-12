import json
from urllib.parse import urlencode

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError

BASE = dict(edition="rapida-05", regime="presumed", income="100000", unit="monthly", period="2027-03",
            activity="commerce", accepted="on", eligibility="hypothetical")


def estimate(client, **fields):
    response = client.post("/simular/", urlencode(BASE | fields), content_type="application/x-www-form-urlencoded")
    assert response.status_code == 200
    return response.context["memory"]


@pytest.mark.parametrize("activity,expected", [("commerce", (24000, 36000, 3600, 0, 3240, 2280)),
                                               ("industry", (24000, 36000, 3600, 0, 3240, 2280)),
                                               ("service", (96000, 96000, 14400, 3600, 8640, 8880))])
def test_ordinary_quarter(client, activity, expected):
    result = estimate(client, activity=activity, unit="annual", income="1200000")
    assert tuple(result["profit"][k] for k in ("irpj_base", "csll_base", "irpj", "additional", "csll", "monthly")) == expected
    assert result["accounts"]["CBS"]["debit"] == 10000
    assert result["accounts"]["IBS"]["net"] is None


def test_mixed(client):
    result = estimate(client, activity="mixed", g1_activity="commerce", g1_average="60000",
                      g7_activity="service", g7_average="40000", ibs_credit="250")
    assert result["profit"]["total"] == 13320
    assert result["profit"]["monthly"] == 4440
    assert result["accounts"]["IBS"]["closing"] == 150
    assert result["sensitivity"]["CBS"] == [10000, 7500, 5000]


def test_limits_and_real_months(client):
    at = estimate(client, single_jan="450000", single_feb="400000", single_mar="400000")
    assert at["profit"]["excess"] == 0 and at["profit"]["csll"] == 13500
    over = estimate(client, income="500000")
    assert over["profit"]["excess"] == 250000
    assert over["profit"]["irpj_base"] == 124000
    assert over["profit"]["csll"] is None
    assert estimate(client, income="250000")["profit"]["additional"] == 0
    assert estimate(client, additions="50000")["profit"]["additional"] == 1400


def test_refine_and_replay(client, tmp_path):
    result = estimate(client, cbs_credit="1000", ibs_credit="0", icms_base="100000", icms_rate="12",
                      icms_credit="10000", ordinary_payroll="on", employees="10000", individuals="2000",
                      rat="2", fap="1.5", third_parties="100")
    assert result["known"] == 2280 + 9000 + 100 + 2000 + 2800
    assert result["pending"] == []
    path = tmp_path / "memory.json"
    path.write_text(json.dumps(result, default=str), encoding="utf-8")
    call_command("replay_quick", path)
    result["known"] = 0
    path.write_text(json.dumps(result, default=str), encoding="utf-8")
    with pytest.raises(CommandError):
        call_command("replay_quick", path)


def test_partial_and_price(client):
    result = estimate(client, single_price="110100", additions_unknown="on", eligibility="incompatible")
    assert result["regular_base"] == 100000 and result["pending"]
    assert estimate(client, single_exclusion="150000")["known"] == 2280
    assert estimate(client, activity="mixed").get("profit") is None
    assert estimate(client, single_mar="0")["march"] == 0


def test_separate_bases_and_eligibility(client):
    result = estimate(client, cbs_unknown="on", single_base="80000", prior_income="6500000.01", prior_months="1")
    assert result["accounts"]["CBS"]["debit"] is None
    assert result["accounts"]["IBS"]["debit"] == 80
    assert result["eligibility"].startswith("Incompatível")
    assert result["profit"]["irpj_base"] == 24000
    assert estimate(client, activity="special").get("profit") is None


def test_twelve_groups_excess_and_rounding(client):
    groups = {}
    for i in range(1, 13):
        groups[f"g{i}_activity"] = "service" if i % 2 else "industry"
        groups[f"g{i}_average"] = "50000"
    result = estimate(client, activity="mixed", income="600000", **groups)
    assert result["profit"]["excess"] == 550000
    assert result["profit"]["irpj_base"].quantize(1) == 382000
    assert result["profit"]["additional"] == 32200
    assert result["accounts"]["IBS"]["debit"] == 600
    assert estimate(client, income="0.01")["known"] == 0
