from decimal import localcontext

from parameters import presumed as rules, quarter
from simulation.company import FILES as SHARED_FILES, ZERO, consumption, employer, revenue_groups, territorial
from tax.presumed import assess, cents

FILES = SHARED_FILES + ("parameters/presumed.py", "tax/presumed.py", "simulation/presumed.py", "web/presumed_form.py")


def simulate(data):
    with localcontext() as ctx:
        ctx.prec = 50
        return calculate(data)


def calculate(data):
    digest = quarter.digest(FILES)
    pending = []
    result = dict(edition=data['edition'], software_sha256=digest, inputs=data,
                  sources=rules.SOURCES, pending=pending, engines=[], state="Estimativa condicional")
    result["parameters"] = dict(period=rules.PERIOD, reviewed="2026-12-07", threshold=rules.QUARTER_LIMIT,
                                irpj=rules.IRPJ_RATE, surtax=rules.SURTAX_RATE, surtax_limit=rules.SURTAX_LIMIT,
                                csll=rules.CSLL_RATE, irpj_uplift=rules.IRPJ_UPLIFT,
                                ibs_state_percent=rules.IBS_STATE, ibs_city_percent=rules.IBS_CITY,
                                rounding="Centavo, metade para cima no tributo consolidado e na provisão.")
    eligibility = data["eligibility"] or "hypothetical"
    if data["prior_income"] is not None and data["prior_income"] > 6500000 * (data["prior_months"] or 12):
        eligibility = "incompatible"
    result["eligibility"] = {"declared": "Declarada", "unknown": "Desconhecida",
                             "hypothetical": "Hipotética", "incompatible": "Incompatível · cenário contrafactual"}[eligibility]
    if not data["accepted"] or not data["activity"]:
        pending.append("Selecione a atividade e aceite as premissas para calcular.")
        return result
    if data["activity"] == "special":
        pending.append("Confirme o tipo de serviço, os materiais empregados, requisitos sanitários ou modalidade de transporte antes de escolher um coeficiente.")
        return result
    mixed = data["activity"] == "mixed"
    if data["edition"] == quarter.EDITION:
        rate, result["cbs_origin"] = quarter.cbs_rate(data["cbs_rate"], data["cbs_unknown"])
        result["rate_review"] = quarter.REGULAR
        result["sources"] = dict(rules.SOURCES, cbs=quarter.REGULAR["resolution"])
    else:
        rate = data["cbs_rate"] if data["cbs_rate"] is not None else rules.CBS_ASSUMPTION
        if data["cbs_unknown"]:
            rate = None
    groups, regular_bases, _ = revenue_groups(data, rate, pending)
    if not groups or pending:
        pending.append("Complete a segregação das receitas para consolidar o CNPJ.")
        return result
    march = sum(g["months"][2] for g in groups)
    if data["edition"] == rules.EDITION and mixed and data["income"] is not None:
        monthly = data["income"] / (12 if data["unit"] == "annual" else 1)
        if all("média estimada" in g["origins"] for g in groups) and all(data[g["id"]+"_average"] is not None for g in groups):
            if cents(sum(data[g["id"]+"_average"] for g in groups)) != cents(monthly):
                pending.append("Concilie as médias dos grupos com o faturamento empresarial.")
                return result
    profit = assess(groups, data["additions"] or ZERO)
    result.update(profit=profit, march=march)
    if (profit["total"] is not None and not data["additions_unknown"] and not data["additions"]
            and all(len(set(g["months"])) == 1 for g in groups)):
        result["annual_projection"] = profit["total"] * 4
    if profit["csll"] is None:
        pending.append("CSLL acima do limite trimestral depende do tratamento da transição de março da LC 239/2026.")
    if data["additions_unknown"]:
        pending.append("IRPJ e CSLL abrangem somente as receitas identificadas.")
    known = profit["known_monthly"]
    known += consumption(data, regular_bases, rate, result)
    known += territorial(data, groups, result)
    known += employer(data, result)
    result.update(known=known, effective=cents(100 * known / march) if march else None,
                  state="Estimativa parcial" if pending else "Estimativa no recorte declarado")
    return result
