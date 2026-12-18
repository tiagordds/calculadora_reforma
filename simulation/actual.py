"""Quarterly actual profit scenarios, independent of the March payment calendar."""
from decimal import Decimal, localcontext

from parameters import quarter as rules
from simulation.company import FILES, consumption, employer, revenue_groups, territorial
from tax.actual import assess
from tax.money import cents

PRODUCERS = FILES + ("simulation/actual.py", "tax/actual.py", "web/actual_form.py")
EXPENSES = ("sold", "operating", "financial", "other_expenses", "wages", "charges", "tax_expense")
ELIGIBILITY = {"": "A confirmar", "option": "Opção declarada", "mandatory": "Obrigatoriedade declarada",
               "scenario": "Hipótese de planejamento"}


def determine(data, result):
    pending = result["pending"]
    revenue = result["quarter"]
    if data["mode"] == "margin":
        if revenue is None:
            pending.append("Informe o faturamento ou os três meses para estimar as margens.")
            return []
        margins = rules.MARGINS if data["margin"] is None else [data["margin"]]
        return [(margin, cents(revenue * margin / 100), cents(revenue * margin / 100)) for margin in margins]

    if data["mode"] == "build":
        if revenue is None or data["other_income"] is None or any(data[k] is None for k in EXPENSES):
            pending.append("Complete as receitas e todas as despesas trimestrais, inclusive os zeros confirmados.")
            return []
        accounting = cents(revenue + data["other_income"] - sum(data[k] for k in EXPENSES))
    else:
        accounting = data["accounting"]
    if accounting is None:
        pending.append("Informe o resultado contábil do trimestre antes dos dois tributos.")
        return []
    result["accounting"] = accounting
    bases = []
    for tax in ("irpj", "csll"):
        addition, exclusion = data[tax + "_add"], data[tax + "_exclude"]
        if data["no_adjustments"]:
            addition = exclusion = Decimal(0)
        if None in (addition, exclusion):
            pending.append("Complete adições e exclusões de " + tax.upper() + " ou confirme a ausência de ajustes.")
            bases.append(None)
        else:
            bases.append(accounting + addition - exclusion)
    return [(None, *bases)] if any(v is not None for v in bases) else []


def simulate(data):
    with localcontext() as context:
        context.prec = 50
        return calculate(data)


def calculate(data):
    pending = []
    result = dict(inputs=data, edition=rules.EDITION, software_sha256=rules.digest(PRODUCERS), engines=[],
                  sources=rules.SOURCES, parameters=rules.INCOME, rate_review=rules.REGULAR,
                  mode=data["mode"], pending=pending, scenarios=[], technical="Sucesso",
                  eligibility=ELIGIBILITY[data["eligibility"]], validation="Pendente de homologação fiscal",
                  nature="Cenário hipotético" if data["mode"] == "margin" else "Estimativa",
                  completeness="Não calculado", state="Dados necessários",
                  convention="Receita sem IBS, CBS ou IPI por fora. Ajustes e saldos por tributo. Valores trimestrais antes de retenções.",
                  payment=None)
    if not data["accepted"] or not data["activity"]:
        pending.append("Selecione a atividade e aceite as premissas do Lucro Real trimestral.")
        return result
    if data["activity"] == "special":
        result["state"] = "Atividade fora da cobertura"
        pending.append("Confirme o enquadramento da operação em uma atividade ordinária.")
        return result
    rate, result["cbs_origin"] = rules.cbs_rate(data["cbs_rate"], data["cbs_unknown"])
    groups, bases, identified_groups = revenue_groups(data, rate, pending)
    average = data["income"]
    if average is not None and data["unit"] == "annual":
        average /= 12
    mixed = data["activity"] == "mixed"
    if mixed and not groups:
        pending.append("Informe as receitas por atividade para identificar os tributos de março.")
    complete = bool(groups) and identified_groups
    result["groups"] = groups
    if complete:
        months = [sum(values) if None not in values else None for values in zip(*(g["months"] for g in groups))]
    elif mixed and not groups and average is not None:
        months = [average] * 3
    else:
        months = [None] * 3
    result.update(months=months, march=months[2], quarter=sum(months) if None not in months else None,
                  monthly_origin="Grupos" if complete else "Média empresarial" if months[0] is not None else "Desconhecida")
    scenarios = determine(data, result)
    known = employer(data, result)
    if groups:
        known += consumption(data, bases if complete else [None], rate, result)
        known += territorial(data, groups, result)
    if data["irpj_opening"] is None or data["csll_opening"] is None:
        pending.append("Informe os saldos fiscais anteriores separadamente. Use zero para declarar inexistência.")
    identified = result["payroll"] is not None or any(
        v is not None for v in result.get("payroll_components", {}).values())
    identified |= any(a["net"] is not None for a in result.get("accounts", {}).values())
    identified |= any(a["due"] is not None for a in result.get("territorial", {}).values())
    result["march_known"] = known if identified else None
    for margin, irpj, csll in scenarios:
        row = assess(irpj, csll, data["irpj_opening"], data["csll_opening"])
        monthly = row["after"]["monthly"]
        subtotal = monthly + known if monthly is not None else None
        row.update(margin=margin, subtotal=subtotal,
                   revenue_percent=cents(100 * subtotal / months[2]) if months[2] and subtotal is not None else None)
        result["scenarios"].append(row)
    if not scenarios and not identified and not any(
            a["debit"] is not None for a in result.get("accounts", {}).values()):
        return result
    result["completeness"] = "Parcial" if pending else "Completo no recorte"
    result["state"] = "Estimativa parcial" if pending else "Estimativa no recorte declarado"
    return result
