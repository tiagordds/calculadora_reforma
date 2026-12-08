import json
from decimal import Decimal as D
from urllib.parse import urlencode

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError


BASE = dict(edition="rapida-04", regime="hybrid", period="2027-03", accepted="yes", unit="monthly",
            income="100000", annex="I")


def request(client, **fields):
    return client.post("/simular/", urlencode(BASE | fields), content_type="application/x-www-form-urlencoded")


def run(client, **fields):
    response = request(client, **fields)
    assert response.status_code == 200
    return response.context["memory"]


def cents(value):
    return value.quantize(D(".01"))


@pytest.mark.parametrize("annex,rate,kept", [
    ("I","8.825","0.845"), ("II","9.325","0.86"), ("III","13.03","0.834"),
    ("IV","10.685","0.77"), ("V","19.075","0.8085")])
def test_first_estimate(client, annex, rate, kept):
    memory = run(client, annex=annex)
    case, = memory["hybrid_cases"]
    assert case["das"] == 1000*D(rate)*D(kept)
    assert case["gross"] == case["das"] + 10100 and case["net"] is None
    assert case["accounts"]["ibs"]["debit"] == 100
    assert [s["obligation"] for s in case["sensitivities"]] == [
        case["gross"], case["gross"]-2525, case["gross"]-5050]
    assert memory["engines"] == [] and memory["guide"] is None
    if annex == "IV":
        assert case["covered_gross"] is None


def test_c01_price_and_accounts(client):
    m = run(client, meaning="price", hy_exclusion="2700", hy_cbs_credit="1500", hy_ibs_credit="15",
            hy_credit_mode="declared", hy_reference="fixed")
    c, = m["hybrid_cases"]
    assert cents(m["regular"]["single"]["base"]) == D("88374.21")
    assert cents(c["gross"]) == D("15717.31") and cents(c["net"]) == D("14202.31")
    assert m["reference"]["scenarios"][0]["das"] == 8825


def test_c08_iss_and_history(client):
    m = run(client, annex="factor", meaning="price", hy_iss="4.226639", wages="335999.99",
            cpp="0", pro_labore="0", fgts="0", **{"hy_month_2027-01":"90000", "month_2027-01":"81000"})
    assert m["factor"]["annex"] == "III" and m["rate_basis"] == 1190000
    assert cents(m["hybrid_cases"][0]["gross"]) == D("18709.52")
    assert m["inputs"]["history"]["2027-01"] == 81000


def test_c09(client):
    m = run(client, annex="mixed", meaning="price", group_ids="g1,g2", g1_annex="I", g2_annex="factor",
            g1_revenue="60000", g2_revenue="40000", g1_treatment="ordinary", g2_treatment="ordinary",
            hy_exclusion_g1="4950", hy_exclusion_g2="1465", hy_credit_mode="declared",
            hy_cbs_credit="100", hy_ibs_credit="0", wages="335999.99", pro_labore="0", cpp="0", fgts="0",
            **{"hy_month_2027-01":"90000"})
    c, = m["hybrid_cases"]
    assert cents(c["das"]) == D("8045.44") and cents(c["gross"]) == D("16630.44")
    assert cents(c["net"]) == D("16530.44") and c["branch"] == "III"


def test_partial_unknown_rate_and_limits(client):
    c, = run(client, hy_base_mode="reported")["hybrid_cases"]
    assert c["das"] and c["gross"] is None
    c, = run(client, hy_cbs_mode="unknown")["hybrid_cases"]
    assert c["das"] and c["accounts"]["ibs"]["debit"] == 100 and c["gross"] is None
    c, = run(client, income="350000")["hybrid_cases"]
    assert c["retained"]["displayed"] > 0 and c["das"] is None
    c, = run(client, annex="III", income="300000")["hybrid_cases"]
    assert next(r["displayed"] for r in c["retained"]["rows"] if r["tax"] == "ISS") == 15000
    c, = run(client, annex="IV", employer_profile="ordinary", employee_base="0", individual_base="3000")["hybrid_cases"]
    assert c["covered_gross"] == c["gross"] + 600


def test_surplus_no_cross_use(client):
    c, = run(client, hy_credit_mode="declared", hy_ibs_credit="500", hy_cbs_credit="0",
             hy_ibs_opening="12", hy_ibs_reversal="2")["hybrid_cases"]
    assert c["accounts"]["ibs"]["closing"] == 410 and c["accounts"]["cbs"]["net"] == 10000
    assert c["net"] == c["das"]+10000
    c, = run(client, hy_cbs_credit="0", hy_credit_mode="declared", hy_ibs_credit="0")["hybrid_cases"]
    assert c["net"] == c["gross"]


@pytest.mark.parametrize("status,fields,active", [("unknown",{},None), ("future",{},False),
    ("absent",{},False), ("active",{},True), ("active",{"hy_request":"2026-11-20"},False),
    ("active",{"hy_request":"2026-10-15","hy_cancel":"2026-11-03"},False)])
def test_option(client,status,fields,active):
    m = run(client,hy_option=status,**fields)
    assert m["option"]["active"] is active and m["hybrid_cases"][0]["gross"] > 0


def test_all_slots_partial_and_replay(client,tmp_path):
    fields = dict(annex="mixed", group_ids=",".join(f"g{i}" for i in range(1,13)))
    for i in range(1,13):
        fields.update({f"g{i}_annex":"factor",f"g{i}_revenue":"1000",f"g{i}_treatment":"ordinary"})
    r = request(client, **fields)
    assert [c["branch"] for c in r.context["memory"]["hybrid_cases"]] == ["III","V"]
    assert all(c["accounts"]["cbs"]["debit"] == 1200 for c in r.context["memory"]["hybrid_cases"])
    file = tmp_path/"hybrid.json"
    file.write_text(r.context["replay"],encoding="utf-8")
    call_command("replay_quick",file)
    changed = json.loads(file.read_bytes())
    changed["hybrid_cases"][1]["gross"] = "0"
    file.write_text(json.dumps(changed),encoding="utf-8")
    with pytest.raises(CommandError):
        call_command("replay_quick",file)
    fields["g3_treatment"] = "special"
    m = run(client,**fields)
    assert m["hybrid_cases"][0]["gross"] is None and m["regular"]["g1"]["cbs"] == 100
    assert request(client,hy_cbs="101").status_code == 400


def test_reported_base_even_without_cbs_or_reconciled_price(client):
    m = run(client,meaning="price",hy_cbs_mode="unknown",hy_base="90000")
    r = m["regular"]["single"]
    assert r["ibs"] == 90 and r["cbs"] is None and r["revenue"] is None
    assert m["hybrid_cases"][0]["das"] is None
    m = run(client,hy_base="90000",hy_exclusion="8000")
    assert m["regular"]["single"]["pending"] and m["hybrid_cases"][0]["gross"] is None


def test_order_and_declared_total(client):
    fields = dict(annex="mixed",meaning="price",g1_annex="II",g1_revenue="60000",g1_treatment="ordinary",
                  g2_annex="IV",g2_revenue="40000",g2_treatment="ordinary",hy_exclusion_g1="5000",
                  hy_value_g2="39000",hy_base_g2="34000", hy_credit_mode="declared",hy_cbs_credit="25",hy_ibs_credit="10")
    first,second = [run(client,group_ids=ids,**fields)["hybrid_cases"][0] for ids in ("g1,g2","g2,g1")]
    assert first["gross"] == second["gross"] and first["net"] == second["net"]
    assert cents(first["net"]) == cents(first["gross"]) - 35
    assert first["covered_gross"] is None
    assert run(client,group_ids="g1,g2",hy_month="100000",**fields)["hybrid_cases"][0]["gross"] is None
