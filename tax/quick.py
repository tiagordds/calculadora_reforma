"""Ordinary employer contributions for a single Annex IV activity."""
from decimal import Decimal, ROUND_HALF_UP

from tax.traditional import CENT


def employer_contributions(data, tables):
    components = {}
    pending = []
    if data["employer_profile"] != "ordinary":
        return dict(components={}, pending=["CPP e riscos ambientais do trabalho (RAT): confirme o tratamento previdenciário."])
    rate = Decimal(tables["ordinary_cpp_percent"]) / 100
    for key, label in (("employee_base", "CPP sobre empregados e avulsos"),
                       ("individual_base", "CPP sobre contribuintes individuais, inclusive pró-labore")):
        base = data[key]
        if base is None:
            pending.append(label + ": informe a base da competência.")
        else:
            components[label] = (base * rate).quantize(CENT, rounding=ROUND_HALF_UP)
    if data["employee_base"] == 0:
        components["RAT sobre empregados e avulsos"] = Decimal("0.00")
    elif data["employee_base"] is not None and data["rat_percent"] in tables["rat_percent_with_neutral_factor"]:
        rate = Decimal(data["rat_percent"]) / 100
        components["RAT sobre empregados e avulsos"] = (data["employee_base"] * rate).quantize(CENT, rounding=ROUND_HALF_UP)
    else:
        pending.append("RAT: confira a base e a alíquota aplicável ao estabelecimento na folha.")
    return dict(components=components, pending=pending, cpp_percent=tables["ordinary_cpp_percent"],
                rat_percent=data["rat_percent"] or None, rounding="Centavos por componente, metade para cima.")
