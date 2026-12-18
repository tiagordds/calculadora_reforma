"""March operations, monthly accounts and employer obligations shared by profit regimes."""
from decimal import Decimal

from parameters import quarter as rules
from tax.credits import AccountError, account
from tax.money import cents
from tax.regular import debits_on_base, sales

ZERO = Decimal(0)
FILES = ("parameters/quarter.py", "tax/regular.py", "tax/credits.py", "tax/money.py",
         "simulation/company.py", "web/company_form.py", "web/traditional_form.py", "web/group_form.py")


def revenue_groups(data, rate, pending):
    mixed = data["activity"] == "mixed"
    slots = [f"g{i}" for i in range(1, 13)] if mixed else ["single"]
    groups = []
    regular_bases = []
    identified = True
    averages = []
    for slot in slots:
        activity = data[slot + "_activity"] if mixed else data["activity"]
        if not activity:
            if any(v is not None and v != "" for k, v in data.items() if k.startswith(slot + "_")):
                identified = False
                pending.append("Identifique a atividade do grupo " + slot)
            continue
        average = data[slot + "_average"] if mixed else data["income"]
        annual = data.get(slot + "_annual") if mixed else None
        if annual is not None:
            average = annual / 12
        elif not mixed and data["unit"] == "annual" and average is not None:
            average /= 12
        averages.append(average)
        months = [data[slot + "_" + m] for m in ("jan", "feb", "mar")]
        origin = "média estimada"
        if data["edition"] == rules.EDITION and (annual is not None or not mixed and data["unit"] == "annual"):
            origin = "derivada do ano"
        origins = [origin if v is None else "informada" for v in months]
        months = [average if v is None else v for v in months]
        if None in months:
            pending.append("Informe a média ou os três meses do grupo " + slot)
            if data["regime"] != "actual":
                continue
            origins = ["desconhecida" if value is None else source for value, source in zip(months, origins)]
        base = data[slot + "_base"]
        exclusion = data[slot + "_exclusion"] or ZERO
        price = data[slot + "_price"]
        if price is None:
            inferred = months[2] - exclusion if months[2] is not None else None
        else:
            inferred = sales(price, exclusion, rate, rules.IBS_STATE, rules.IBS_CITY)["base"]
        if base is None:
            base = inferred
        elif inferred is not None and (data[slot + "_exclusion"] is not None or price is not None) and cents(base) != cents(inferred):
            base = None
        if base is not None and base < 0:
            base = None
        regular_bases.append(base)
        group_debits = debits_on_base(base, rate, rules.IBS_STATE, rules.IBS_CITY) if base is not None else {}
        groups.append(dict(id=slot, description=data.get(slot+"_description", ""), activity=activity,
                           months=months, origins=origins, quarter=sum(months) if None not in months else None,
                           regular_base=base, debits=group_debits))
        if data["edition"] == rules.EDITION:
            debit = group_debits.get("debit")
            if price is None and debit is not None and months[2] is not None:
                price = months[2] + debit
            groups[-1].update(price=price, fiscal_revenue=months[2], exclusion=data[slot + "_exclusion"],
                              base_origin="Informada" if data[slot + "_base"] is not None else "Derivada",
                              price_origin="Informado" if data[slot + "_price"] is not None else "Derivado")
    if mixed and data["edition"] == rules.EDITION and groups and data["income"] is not None:
        monthly = data["income"] / (12 if data["unit"] == "annual" else 1)
        if None not in averages and cents(sum(averages)) != cents(monthly):
            pending.append("Concilie a média da empresa com as médias dos grupos.")
            identified = False
    return groups, regular_bases, identified


def consumption(data, regular_bases, rate, result):
    known = ZERO
    pending = result["pending"]
    base = None if None in regular_bases else sum(regular_bases)
    debits = debits_on_base(base, rate, rules.IBS_STATE, rules.IBS_CITY) if base is not None else {}
    result.update(accounts={}, sensitivity={}, regular_base=base, cbs_rate=rate)
    for tax in ("ibs", "cbs"):
        debit = cents(debits[tax]) if debits.get(tax) is not None else None
        credit = data[tax+"_credit"]
        movements = [data[tax + "_" + name] for name in ("opening", "adjustment", "reversal")]
        if credit is not None or data["edition"] != rules.EDITION:
            movements = [value if value is not None else ZERO for value in movements]
        try:
            ledger = account(debit, credit, *movements, None, credit is not None)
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
