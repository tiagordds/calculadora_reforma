from decimal import Decimal, localcontext
from hashlib import sha256
from pathlib import Path

from parameters import presumed as rules
from tax.credits import AccountError, account
from tax.presumed import assess, cents
from tax.regular import debits_on_base, sales

ZERO = Decimal(0)
FILES = ("parameters/presumed.py", "tax/presumed.py", "tax/regular.py", "tax/credits.py",
         "simulation/presumed.py", "web/presumed_form.py", "web/traditional_form.py")


def simulate(data):
    with localcontext() as ctx:
        ctx.prec = 50
        return calculate(data)


def calculate(data):
    root = Path(__file__).resolve().parents[1]
    digest = sha256()
    for name in FILES:
        digest.update(name.encode() + b"\0" + (root / name).read_bytes().replace(b"\r\n", b"\n"))
    pending = []
    result = dict(edition=rules.EDITION, software_sha256=digest.hexdigest(), inputs=data,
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
    slots = [f"g{i}" for i in range(1, 13)] if mixed else ["single"]
    groups = []
    regular_bases = []
    rate = data["cbs_rate"] if data["cbs_rate"] is not None else rules.CBS_ASSUMPTION
    if data["cbs_unknown"]:
        rate = None
    for slot in slots:
        activity = data[slot + "_activity"] if mixed else data["activity"]
        if not activity:
            if any(v is not None and v != "" for k, v in data.items() if k.startswith(slot + "_")):
                pending.append("Identifique a atividade do grupo " + slot)
            continue
        average = data[slot + "_average"] if mixed else data["income"]
        if not mixed and data["unit"] == "annual" and average is not None:
            average /= 12
        months = [data[slot + "_" + m] for m in ("jan", "feb", "mar")]
        origins = ["média estimada" if v is None else "informada" for v in months]
        months = [average if v is None else v for v in months]
        if None in months:
            pending.append("Informe a média ou os três meses do grupo " + slot)
            continue
        base = data[slot + "_base"]
        exclusion = data[slot + "_exclusion"] or ZERO
        price = data[slot + "_price"]
        inferred = months[2] - exclusion if price is None else sales(
            price, exclusion, rate, rules.IBS_STATE, rules.IBS_CITY)["base"]
        if base is None:
            base = inferred
        elif inferred is not None and (data[slot + "_exclusion"] is not None or price is not None) and cents(base) != cents(inferred):
            base = None
        regular_bases.append(base if base is not None and base >= 0 else None)
        group_debits = debits_on_base(base, rate, rules.IBS_STATE, rules.IBS_CITY) if regular_bases[-1] is not None else {}
        groups.append(dict(id=slot, description=data.get(slot+"_description", ""), activity=activity,
                           months=months, origins=origins, quarter=sum(months), regular_base=regular_bases[-1], debits=group_debits))
    if not groups or pending:
        pending.append("Complete a segregação das receitas para consolidar o CNPJ.")
        return result
    march = sum(g["months"][2] for g in groups)
    if mixed and data["income"] is not None:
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


def consumption(data, regular_bases, rate, result):
    known = ZERO
    pending = result["pending"]
    base = None if None in regular_bases else sum(regular_bases)
    debits = debits_on_base(base, rate, rules.IBS_STATE, rules.IBS_CITY) if base is not None else {}
    result.update(accounts={}, sensitivity={}, regular_base=base, cbs_rate=rate)
    for tax in ("ibs", "cbs"):
        debit = cents(debits[tax]) if debits.get(tax) is not None else None
        credit = data[tax+"_credit"]
        try:
            ledger = account(debit, credit, data[tax+"_opening"] or ZERO, data[tax+"_adjustment"] or ZERO,
                             data[tax+"_reversal"] or ZERO, None, credit is not None)
        except AccountError as exc:
            ledger = dict(debit=debit, net=None)
            pending.append(f"{tax.upper()} · {exc}")
        result["accounts"][tax.upper()] = ledger
        if debit is not None:
            result["sensitivity"][tax.upper()] = [cents(debit * p / 100) for p in (100, 75, 50)]
        if ledger["net"] is None:
            pending.append(tax.upper() + " líquido depende da base e dos créditos.")
        else:
            known += ledger["net"]
    return known


def territorial(data, groups, result):
    known = ZERO
    pending = result["pending"]
    activities = {g["activity"] for g in groups}
    applicable = {"icms": bool(activities & {"commerce", "industry"}), "iss": "service" in activities,
                  "ipi": "industry" in activities}
    result["territorial"] = {}
    for tax, active in applicable.items():
        if not active:
            continue
        value, basis, percent, credit = [data[tax+"_"+k] for k in ("net", "base", "rate", "credit")]
        gross = cents(basis * percent / 100) if None not in (basis, percent) else None
        balance = None
        if gross is not None and tax == "iss":
            computed = gross
        elif gross is not None and credit is not None:
            computed = max(ZERO, gross - credit)
            balance = max(ZERO, credit - gross)
        else:
            computed = None
        if value is None:
            value = computed
        result["territorial"][tax.upper()] = dict(debit=gross, due=value, closing=balance)
        if value is None:
            pending.append(tax.upper() + " depende da incidência e apuração local ou por produto.")
        else:
            known += value
    return known


def employer(data, result):
    known = ZERO
    pending = result["pending"]
    payroll = data["payroll"]
    if payroll is None and data["ordinary_payroll"]:
        employees, individuals = data["employees"], data["individuals"]
        components = dict(CPP=cents((employees + individuals) * Decimal(".20"))
                          if None not in (employees, individuals) else None,
                          RAT=cents(employees * Decimal(data["rat"]) * data["fap"] / 100)
                          if employees is not None and data["rat"] and data["fap"] is not None else None,
                          terceiros=data["third_parties"])
        result["payroll_components"] = components
        known += sum(v for v in components.values() if v is not None)
        if None not in components.values():
            payroll = sum(components.values())
    elif payroll is not None:
        known += payroll
    result["payroll"] = payroll
    if payroll is None:
        pending.append("Contribuições patronais de março em aberto.")
    return known
