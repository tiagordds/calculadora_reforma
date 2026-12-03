"""Enterprise assessment for the domestic, single-territory quick estimate."""
from collections import defaultdict
from decimal import Decimal

from simulation.mixed import consolidate
from simulation.quick import scenario, select_annex, summarize_case
from tax.quick import employer_contributions
from tax.traditional import band_for


def reconcile(data, history, memory):
    groups = data["groups"]
    known = sum((g["revenue"] for g in groups if g["revenue"] is not None), Decimal(0))
    summed = bool(groups) and all(g["revenue"] is not None for g in groups)
    declared = data["revenue"]
    mismatch = declared is not None and (known > declared or summed and known != declared)
    if summed and declared is None:
        history.update(revenue=known, revenue_origin="soma dos grupos informados")
    memory["group_reconciliation"] = dict(known=known, summed=summed, mismatch=mismatch,
        screening_revenue=max(known, history["revenue"] or 0))
    if mismatch:
        memory["reasons"].append("Corrija a diferença entre a receita real da competência e os grupos informados.")


def group_case(group, annex, origin, basis, rules, bands, data, excess):
    result = dict(id=group["id"], description=group["description"], revenue=group["revenue"],
                  annex=annex, annex_origin="desconhecida" if annex == "unknown" else origin, complete=False, pending=[])
    if group["treatment"] != "ordinary" or annex == "unknown":
        result["pending"].append("Confirme o anexo e o tratamento ordinário deste grupo.")
        return result
    band = band_for(basis, bands[annex])
    scoped = rules
    if annex == "IV":
        scoped = rules | {"capped_remainder_percent": rules["tables"]["iv_capped_remainder_percent"]}
    case = scenario(annex, basis, group["revenue"], band, scoped, origin)
    summarize_case(case, data, group["revenue"], scoped, basis, excess, include_employer=False)
    case.pop("annual", None)  # Project only the consolidated DAS against enterprise limits.
    result.update(case)
    return result


def analytical_amounts(case):
    if "amounts" in case:
        return case["amounts"]
    if "federal_rows" in case:
        rows = case["federal_rows"]
        gross = case.get("federal_gross", sum(row["exact"] for row in rows))
        return dict(rows=rows, gross=gross, monthly=case["federal_subtotal"])
    return None


def company_contributions(data, groups, rules):
    external = None
    if any(g["annex"] == "IV" for g in groups):
        if all(g["annex"] == "IV" and g["treatment"] == "ordinary" for g in groups):
            external = employer_contributions(data, rules["tables"])
        else:
            external = dict(components={}, pending=["CPP e RAT externos em aberto. Separe as bases de março por vínculo exclusivo ou concomitante."])
    return external


def calculate_groups(data, history, memory, basis, bands, rules, excess):
    groups = data["groups"]
    memory["company_cases"] = []
    memory["state"] = memory["completeness"] = "Parcial"
    if not groups:
        memory["reasons"].append("Informe a receita e o anexo de cada grupo.")
        return
    has_factor = any(g["annex"] == "factor" for g in groups)
    branches, origin = select_annex("factor", data, history["total"], rules, memory) if has_factor else ([None], "")
    memory["rbt12r"] = history["total"]
    external = company_contributions(data, groups, rules)
    memory["external"] = external
    for branch in branches:
        cases = []
        pools = defaultdict(Decimal)
        displayed = Decimal(0)
        for group in groups:
            factor = group["annex"] == "factor"
            annex = branch if factor else group["annex"]
            case = group_case(group, annex, origin if factor else "informada sob condição",
                              basis, rules, bands, data, excess)
            cases.append(case)
            amount = analytical_amounts(case)
            if amount is not None:
                pools[annex] += group["revenue"]
                displayed += amount["monthly"]
        # Apply division and cent policy once to each equivalent treatment.
        pooled = []
        for annex, revenue in sorted(pools.items()):
            combined = dict(id="", description="", treatment="ordinary", revenue=revenue)
            subtotal = group_case(combined, annex, "consolidada", basis, rules, bands, data, excess)
            pooled.append(dict(amounts=analytical_amounts(subtotal)))
        amounts = consolidate(pooled) if pooled else None
        if amounts:
            amounts["activity_residue"] = displayed - amounts["monthly"]
        das_known = (not memory["group_reconciliation"]["mismatch"] and all(
            "amounts" in c or c.get("federal_only_das") and c.get("federal_subtotal") is not None for c in cases))
        das = amounts["monthly"] if das_known else None
        complete = das_known and all(c["complete"] for c in cases) and not (external and external["pending"])
        total = das + sum((external or {}).get("components", {}).values()) if complete else None
        revenue = history["revenue"]
        annual = das * 12 if das_known and not excess and not data["local_status"] and revenue is not None and revenue * 12 <= Decimal(rules["annual_sublimit"]) else None
        memory["company_cases"].append(dict(branch=branch, groups=cases, amounts=amounts, das=das,
            total=total, complete=complete, annual=annual, percent=total * 100 / revenue if complete and revenue else None))
    if all(c["complete"] for c in memory["company_cases"]):
        memory["completeness"] = "Completa por cenário"
        memory["state"] = "Estimativa condicional" if len(branches) == 1 else "Cenários hipotéticos"
    if len(branches) > 1:
        memory["nature"] = "Cenários hipotéticos"
