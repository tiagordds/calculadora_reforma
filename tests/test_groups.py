import json
from decimal import Decimal
from urllib.parse import urlencode

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError

BASE = dict(edition="rapida-03", income="100000", unit="monthly", regime="traditional",
            period="2027-03", annex="mixed", accepted="yes")


def payload(rows, **fields):
    data = BASE | fields
    data["group_ids"] = ",".join(k for k, *_ in rows)
    for key, annex, revenue in rows:
        data.update({key+"_annex": annex, key+"_revenue": revenue, key+"_treatment": "ordinary"})
    return data


def send(client, data):
    return client.post("/simular/", urlencode(data), content_type="application/x-www-form-urlencoded")


def run(client, rows, **fields):
    response = send(client, payload(rows, **fields))
    assert response.status_code == 200
    return response.context["memory"]


@pytest.mark.parametrize("payroll,expected", [
    ({}, [10507, 12925]),
    (dict(wages="335999.99", pro_labore="0", cpp="0", fgts="0"), [12925]),
    (dict(wages="336000", pro_labore="0", cpp="0", fgts="0"), [10507]),
    (dict(wages="336000"), [10507])])
def test_common_factor(client, payroll, expected):
    m = run(client, [("g1","I","60000"), ("g2","factor","20000"), ("g3","factor","20000")], **payroll)
    assert [c["das"] for c in m["company_cases"]] == expected
    for c in m["company_cases"]:
        assert c["groups"][1]["annex"] == c["groups"][2]["annex"]
        assert c["groups"][0]["amounts"]["monthly"] == 5295


def test_concurrent_iv(client):
    c = run(client, [("g1","II","60000"), ("g2","IV","40000")], employer_profile="ordinary",
            employee_base="10000", individual_base="3000", rat_percent="2")
    estimate, = c["company_cases"]
    assert [g["amounts"]["monthly"] for g in estimate["groups"]] == [5595,4274]
    assert estimate["das"] == 9869 and estimate["total"] is None
    assert c["external"]["components"] == {}


@pytest.mark.parametrize("annex,value", [("I",8825), ("II",9325), ("III",13030), ("IV",10685), ("V",19075)])
def test_single_equivalent(client, annex, value):
    c, = run(client, [("g1",annex,"100000")])["company_cases"]
    assert c["das"] == value


def test_pool_rounding_and_order(client):
    rows = [("g1","I","0.01"), ("g2","I","0.01"), ("g3","I","0.01")]
    estimates = [run(client, r)["company_cases"][0] for r in
                 (rows, list(reversed(rows)), [("g2","I","0.03")])]
    assert all(c["das"] == Decimal("0.01") for c in estimates)
    assert estimates[0]["amounts"]["activity_residue"] == Decimal("0.02")
    assert estimates[0]["amounts"]["rows"] == estimates[-1]["amounts"]["rows"]


def test_partial_and_limits(client):
    rows = [("g1","I","60000"), ("g2","unknown","")]
    c, = run(client, rows)["company_cases"]
    assert c["das"] is None and c["amounts"]["monthly"] == 5295
    m = run(client, [("g1","I","60000")], revenue="80000")
    assert m["group_reconciliation"]["mismatch"] and m["company_cases"][0]["total"] is None
    c, = run(client, [("g1","II","60000")], income="350000")["company_cases"]
    assert c["das"] is None and c["groups"][0]["federal_subtotal"] is not None
    m = run(client, [("g1","unknown","4900000"), ("g2","factor","")])
    assert m["known_calendar_revenue"]["2027"] > 4800000 and not m.get("company_cases")
    data = payload(rows)
    data["g1_treatment"] = "special"
    assert send(client,data).context["memory"]["company_cases"][0]["amounts"] is None


def test_form_edits_and_replay(client, tmp_path):
    rows = [("g1","II","60000"), ("g2","IV","40000")]
    data = payload(rows, g2_description="Advocacia")
    response = send(client, data | {"edit":"add"})
    assert response.context["form"]["group_ids"].value() == "g1,g2,g3"
    response = send(client, data | {"edit":"g1"})
    assert response.context["form"]["group_ids"].value() == "g2"
    assert response.context["form"]["g2_description"].value() == "Advocacia"
    assert send(client, data | {"group_ids":"g1,g1"}).status_code == 400
    assert send(client, data | {"group_ids":"g13"}).status_code == 400
    response = send(client, data | {"annex":"I"})
    assert response.context["memory"]["scenarios"][0]["amounts"]["monthly"] == 8825
    assert response.context["form"]["g2_revenue"].value() == "40000"
    raw = send(client,data).context["replay"]
    file = tmp_path / "replay.json"
    file.write_text(raw,encoding="utf-8")
    call_command("replay_quick",file)
    altered = json.loads(raw)
    altered["company_cases"][0]["das"] = "0"
    file.write_text(json.dumps(altered),encoding="utf-8")
    with pytest.raises(CommandError):
        call_command("replay_quick",file)


def test_five_annexes_and_exclusive_payroll_once(client):
    rows = [(f"g{i}", a, "20000") for i, a in enumerate(("I","II","III","IV","V"), 1)]
    case, = run(client, rows)["company_cases"]
    assert case["das"] == 12188 and case["total"] is None
    iv = run(client, [("g1","IV","50000"),("g2","IV","50000")], employer_profile="ordinary",
             employee_base="10000", individual_base="3000", rat_percent="2")
    assert iv["company_cases"][0]["total"] == 13485


def test_history_refinement_and_reported_impediment(client):
    rows = [("g1","I","60000"),("g2","III","40000")]
    memory = run(client,rows, local_status="outside", **{"month_2026-02":"80000"})
    case, = memory["company_cases"]
    assert memory["rate_basis"] == 1180000 and memory["history"]["origins"]["2026-02"] == "informada"
    assert case["das"] > 0 and case["total"] is None and case["annual"] is None
    assert {r["tax"] for r in case["amounts"]["rows"]}.isdisjoint({"ISS","ICMS","IBS"})


def test_incomplete_history_keeps_exclusive_iv_contributions(client):
    memory = run(client,[("g1","IV","50000")], income="", employer_profile="ordinary",
                 employee_base="0", individual_base="3000")
    assert sum(memory["external"]["components"].values()) == 600 and not memory.get("company_cases")


def test_full_editor_and_zero_factor(client):
    rows = [(f"g{i}", "factor", "0") for i in range(1,13)]
    data = payload(rows, income="0", wages="0", pro_labore="0", cpp="0", fgts="0")
    memory = send(client,data).context["memory"]
    case, = memory["company_cases"]
    assert memory["factor"]["annex"] == "V" and case["das"] == 0
    assert send(client,data | {"edit":"add"}).status_code == 400
