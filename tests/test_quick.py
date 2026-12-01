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
BASE = dict(edition="rapida-02", unit="monthly", income="100000", regime="traditional",
            annex="I", period="2027-03", accepted="yes")
MONTHS = [f"2026-{n:02}" for n in range(2, 13)] + ["2027-01"]


def post(client, **fields):
    return client.post(URL, urlencode(BASE | fields), content_type="application/x-www-form-urlencoded")


# Independent transcription of DOU 24/11/2026 pp. 39, 40, 42. Nominal in basis points,
# deduction in reais. Reference uses integer half-up cents and rational arithmetic.
TABLES = {
    "I": [(400, 0), (730, 5940), (950, 13860), (1070, 22500), (1430, 87300)],
    "II": [(450, 0), (780, 5940), (1000, 13860), (1120, 22500), (1470, 85500)],
    "IV": [(450, 0), (900, 8100), (1020, 12420), (1400, 39780), (2200, 183780)],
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
    dict(period="2027-04"), dict(annex="unknown"), dict(annex="service"), dict(annex="mixed"),
    dict(accepted=""), dict(income="4800000.01", unit="annual"), dict(revenue="4800000")])
def test_outside_or_missing(client, fields):
    memory = post(client, **fields).context["memory"]
    assert memory["reasons"] and memory["scenarios"] == []


def test_incomplete_history_already_outside(client):
    inputs = {"income": "", "month_2026-02": "2000000", "month_2027-01": "2900000"}
    memory = post(client, **inputs).context["memory"]
    assert memory["state"] == "Não calculável" and "sexta faixa" in memory["reasons"][0]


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
    for fields in (dict(annex="unknown"), dict(annex="factor"), dict(annex="industry"), dict(annex="legal", employee_base="0"),
                   dict(annex="IV", income="400000"), dict(annex="III", income="0"),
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
    call_command("replay_quick", archive.parent.parent / "rapida02/advocacia.json")

# Independent transcription of the 2027–28 distribution tables (II, IV).
# A first comparison uses all five bands, the next isolates the capped branch.
@pytest.mark.parametrize("basis,shares", [
    ("120000", [1880, 1520, 2126, 4450, 24]),
    ("300000", [1980, 1520, 2473, 4000, 27]),
    ("600000", [2080, 1520, 2374, 4000, 26]),
    ("1200000", [1780, 1920, 2275, 4000, 25]),
    ("1800000.01", [1880, 1920, 2176, 4000, 24]),
])
@pytest.mark.parametrize("annex", ["II", "IV"])
def test_expanded_distribution(client, basis, shares, annex):
    case, = post(client, annex=annex, income=basis, unit="annual", revenue="10000").context["memory"]["scenarios"]
    if annex == "II":
        shares = [550, 350, 1385, 3750, 750, 3200, 15]
    taxes = "IRPJ CSLL CBS CPP IPI ICMS IBS" if annex == "II" else "IRPJ CSLL CBS ISS IBS"
    nominal, deduction = TABLES[annex][case["band"]["number"] - 1]
    rate = Fraction(nominal, 10000) - deduction / Fraction(basis)
    expected = {tax: int(Fraction(1, 2) + 100 * rate * points)
                for tax, points in zip(taxes.split(), shares)}
    assert {r["tax"]: r["displayed"] * 100 for r in case["amounts"]["rows"]} == expected


def test_iv_cap(client):
    case, = post(client, annex="IV", income="300000").context["memory"]["scenarios"]
    # Gross (3.6M * 22% - 183780)/12 = 50685. Split remaining 35685 after ISS.
    expected = dict(IRPJ="11180.11", CSLL="11419.20", CBS="12942.95", ISS="15000", IBS="142.74")
    assert case["amounts"]["monthly"] == 50685
    assert case["amounts"]["iss_capped"]
    assert {row["tax"]: row["displayed"] for row in case["amounts"]["rows"]} == {
        key: D(value) for key, value in expected.items()}


@pytest.mark.parametrize("annex,nominal,deduction,shares", [
    ("I",1890,378000, [1358,1006,3402,4234]), ("II",2990,720000,[853,753,2522,2359,3513]),
    ("III",3290,648000,[3509,1504,1929,3058]), ("IV",3290,828000,[5371,2159,2470]),
    ("V",3040,540000,[3510,1554,1978,2958])])
@pytest.mark.parametrize("basis", ["3600000.01", "4200000", "4800000"])
def test_federal_sixth(client, annex, nominal, deduction, shares, basis):
    result = post(client, annex=annex, income=basis, unit="annual", revenue="10000")
    case, = result.context["memory"]["scenarios"]
    rate = Fraction(nominal, 10000) - deduction / Fraction(basis)
    assert case["federal_subtotal"] * 100 == int(1000000 * rate + Fraction(1, 2))
    rows = case["federal_rows"]
    assert all(row["tax"] not in ("ICMS", "ISS", "IBS") for row in rows)
    assert [row["displayed"] * 100 for row in rows] == [
        int(100 * rate * points + Fraction(1, 2)) for points in shares]
    assert case["complete"] is False and "amounts" not in case and case["covered_percent"] is None
    assert "DAS integral em aberto" in result.content.decode()


def test_calendar_bounds_independent_of_band(client):
    # RBT12 1.2M, calendar lower bound 100k (Jan) + 3.6M (March).
    case, = post(client, revenue="3600000").context["memory"]["scenarios"]
    assert case["band"]["number"] == 4 and case["federal_subtotal"] > 0
    assert case["federal_only_das"] is False
    case, = post(client, local_status="outside").context["memory"]["scenarios"]
    assert case["federal_only_das"] and case["federal_subtotal"] == D("5853.62")
    assert post(client, annex="incompatible").status_code == 400


def test_iv_external_and_refinement(client):
    def run(**changes):
        return post(client, annex="legal", **changes).context["memory"]["scenarios"][0]
    first = run()
    assert first["annex"] == "IV" and first["calculated_total"] == 10685
    assert first["external"]["components"] == {} and not first["complete"]
    assert run(employee_base="10000", individual_base="3000")["calculated_total"] == 10685
    missing = run(employer_profile="ordinary", individual_base="3000")
    assert missing["calculated_total"] == 11285 and not missing["complete"]
    zero = run(employer_profile="ordinary", employee_base="0", individual_base="3000")
    assert zero["calculated_total"] == 11285 and zero["complete"] and zero["covered_percent"] == D("11.285")
    positive = run(employer_profile="ordinary", employee_base="10000", individual_base="3000")
    assert positive["calculated_total"] == 13285 and positive["covered_percent"] is None
    assert any("RAT" in reason for reason in positive["pending"])
    industry = post(client, annex="industry", **{"month_2026-02": "0"}).context["memory"]
    assert industry["history"]["total"] == 1100000 and industry["scenarios"][0]["annex"] == "II"


@pytest.mark.parametrize("percent,rat", [("1", 100), ("2", 200), ("3", 300)])
def test_iv_ordinary_rat_neutral_factor(client, percent, rat):
    result = post(client, annex="IV", employer_profile="ordinary", individual_base="3000",
                  employee_base="10000", rat_percent=percent)
    case, = result.context["memory"]["scenarios"]
    assert case["external"]["components"]["RAT sobre empregados e avulsos"] == rat
    assert case["complete"] and case["calculated_total"] == 13285 + rat
    assert post(client, annex="IV", rat_percent="5").status_code == 400


def test_external_components_without_turnover(client):
    case, = post(client, annex="IV", income="", employer_profile="ordinary", employee_base="10000",
                 individual_base="3000", rat_percent="2").context["memory"]["scenarios"]
    assert not case["complete"] and case["calculated_total"] == 2800 and "amounts" not in case
