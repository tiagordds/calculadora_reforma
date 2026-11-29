import json
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from urllib.parse import urlencode

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import Client
from django.urls import reverse

from parameters import quick
from parameters.catalog import CatalogError

D = Decimal
URL = "/simular/"
BASE = dict(edition="rapida-01", unit="monthly", income="100000", regime="traditional",
            annex="I", period="2027-03", accepted="yes")
MONTHS = [f"2026-{n:02}" for n in range(2, 13)] + ["2027-01"]


def post(client, **fields):
    return client.post(URL, urlencode(BASE | fields), content_type="application/x-www-form-urlencoded")


# Independent transcription of DOU 24/11/2026 pp. 39, 40, 42. Nominal in basis points,
# deduction in reais. Reference uses integer half-up cents and rational arithmetic.
TABLES = {
    "I": [(400, 0), (730, 5940), (950, 13860), (1070, 22500), (1430, 87300)],
    "III": [(600, 0), (1120, 9360), (1350, 17640), (1600, 35640), (2100, 125640)],
    "V": [(1550, 0), (1800, 4500), (1950, 9900), (2050, 17100), (2300, 62100)],
}


@pytest.mark.parametrize("annex", TABLES)
@pytest.mark.parametrize("band,turnover", [(1, "0.01"), (1, "180000"), (2, "180000.01"), (2, "360000"),
    (3, "360000.01"), (3, "720000"), (4, "720000.01"), (4, "1800000"),
    (5, "1800000.01"), (5, "3600000")])
def test_independent_band_boundaries(client, annex, band, turnover):
    memory = post(client, annex=annex, unit="annual", income=turnover, revenue="10000").context["memory"]
    case, = memory["scenarios"]
    nominal, deduction = TABLES[annex][band - 1]
    rate = Fraction(nominal, 10000) - deduction / Fraction(turnover)
    exact_cents = 1000000 * rate
    expected = (exact_cents + Fraction(1, 2)) // 1
    assert case["band"]["number"] == band
    assert case["amounts"]["monthly"] * 100 == expected
    assert memory["history"]["total"] == D(turnover)
    assert case["annual"] == D(expected) * 12 / 100


def test_one_submit_and_refine(client):
    assert reverse("quick") == URL
    assert "Iniciar simulação rápida" in client.get("/").content.decode()
    first = post(client)
    case, = first.context["memory"]["scenarios"]
    assert case["amounts"]["monthly"] == 8825 and case["effective"] == D("8.825")
    assert case["annual"] == 105900
    real = {"month_" + m: "100000" for m in MONTHS}
    real["month_2026-02"] = "80000"
    refined = post(client, **real, revenue="100000")
    memory = refined.context["memory"]
    assert memory["history"]["total"] == 1180000 and memory["history"]["origin"] == "informada"
    assert memory["scenarios"][0]["amounts"]["monthly"] == D("8793.22")
    assert refined.context["form"]["income"].value() == "100000"
    assert memory["engines"] == []
    assert "no-store" in refined["Cache-Control"] and "noindex" in refined["X-Robots-Tag"]
    partial_series = post(client, **{"month_2026-02": "0"}).context["memory"]["history"]
    assert partial_series["total"] == 1100000 and partial_series["origin"] == "mista"
    assert partial_series["origins"]["2026-02"] == "informada"


@pytest.mark.parametrize("annex", ["factor", "software"])
def test_factor_hypotheses_and_limit(client, annex):
    def run(**payroll):
        return post(client, annex=annex, **payroll).context["memory"]
    initial = run(wages="0")
    assert [s["amounts"]["monthly"] for s in initial["scenarios"]] == [13030, 19075]
    assert initial["state"] == "Cenários hipotéticos" and "factor" not in initial
    for wages, expected in [("335999.99", "V"), ("336000", "III"), ("0", "V")]:
        refined = run(wages=wages, pro_labore="0", cpp="0", fgts="0")
        assert refined["factor"]["annex"] == expected
        assert len(refined["scenarios"]) == 1
    assert run(income="0", wages="1", pro_labore="0", cpp="0", fgts="0")["factor"]["percent"] == 28
    guaranteed = run(wages="336000")
    assert [s["annex"] for s in guaranteed["scenarios"]] == ["III"]
    assert guaranteed["known_payroll"] == 336000 and "factor" not in guaranteed


def test_rate_without_revenue_and_zero_month(client):
    real = {"month_" + m: "100000" for m in MONTHS}
    partial = post(client, income="", **real).context["memory"]
    assert partial["state"] == "Parcial" and partial["scenarios"][0]["effective"] == D("8.825")
    assert "amounts" not in partial["scenarios"][0]
    zero = post(client, income="", revenue="0", **real).context["memory"]
    assert zero["scenarios"][0]["amounts"]["monthly"] == 0
    assert post(client, annex="resale", income="0", revenue="10000").context["memory"]["scenarios"][0]["amounts"]["monthly"] == 400
    incomplete = post(client, income="", revenue="0", **{"month_2026-02": "100"}).context["memory"]
    assert incomplete["history"]["total"] is None and incomplete["history"]["known_months"] == 1
    assert incomplete["history"]["revenue"] == 0


@pytest.mark.parametrize("fields", [dict(regime=v) for v in ("hybrid", "presumed", "actual")] + [
    dict(period="2027-04"), dict(annex="unknown"), dict(annex="II"), dict(annex="IV"),
    dict(accepted=""), dict(income="3600000.01", unit="annual"), dict(revenue="3600000")])
def test_outside_or_missing(client, fields):
    memory = post(client, **fields).context["memory"]
    assert memory["reasons"] and memory["scenarios"] == []


def test_incomplete_history_already_outside(client):
    inputs = {"income": "", "month_2026-02": "2000000", "month_2027-01": "1700000"}
    memory = post(client, **inputs).context["memory"]
    assert memory["state"] == "Não calculável" and "quinta faixa" in memory["reasons"][0]


def test_iss_cap_and_projection_limit(client):
    case, = post(client, income="300000", annex="III").context["memory"]["scenarios"]
    amounts = case["amounts"]
    # (3.6M × 21% - 125640) / 12 = 52530. ISS limited to 15000.
    assert amounts["monthly"] == 52530 and amounts["iss_capped"]
    allocation = {row["tax"]: row["displayed"] for row in amounts["rows"]}
    assert allocation["ISS"] == 15000 and allocation["CBS"] == D("8706.96")
    case, = post(client, revenue="310000").context["memory"]["scenarios"]
    assert case["annual"] is None


def test_private_and_input_errors(client, monkeypatch):
    assert post(Client(enforce_csrf_checks=True)).status_code == 403
    assert client.get(URL + "?x=1").status_code == 400
    assert client.post(URL, {}).status_code == 415
    assert post(client, income="1e3").status_code == 400
    assert post(client, unrecognized=1).status_code == 400
    assert post(client, income="1" * 66000).status_code == 413
    repeated = urlencode(BASE) + "&income=1"
    assert client.post(URL, repeated, content_type="application/x-www-form-urlencoded").status_code == 400

    def unavailable():
        raise CatalogError("Edição indisponível.")
    monkeypatch.setattr(quick, "load_assumptions", unavailable)
    assert client.get(URL).status_code == 503


def test_replay_and_tampering(client, tmp_path):
    record = tmp_path / "quick.json"
    for fields in (dict(annex="unknown"), dict(annex="factor"), dict(annex="III", income="0"),
                   dict(unit="annual", income="1200000.01"), {"month_2026-02": "0"}):
        saved = post(client, **fields).context["replay"]
        record.write_text(saved, encoding="utf-8")
        call_command("replay_quick", record)
    altered = json.loads(saved)
    altered["scenarios"][0]["amounts"]["monthly"] = "0"
    record.write_text(json.dumps(altered), encoding="utf-8")
    with pytest.raises(CommandError):
        call_command("replay_quick", record)


def test_browser_memory():
    archive = Path(__file__).resolve().parents[1] / "docs/evidencias/rapida01/refinado.json"
    call_command("replay_quick", archive)
