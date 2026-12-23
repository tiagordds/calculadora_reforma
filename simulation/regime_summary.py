"""Comparable monthly amounts and their coverage, without imputing missing components."""
from tax.money import cents


def known_sum(values):
    amounts = [v for v in values if v is not None]
    return sum(amounts) if amounts else None


def simple_cases(memory, hybrid, pending):
    cases = []
    external = memory.get("external") or {}
    contributions = external.get("components", {})
    pending.extend(external.get("pending", []))
    for case in memory.get("hybrid_cases" if hybrid else "company_cases", []):
        parts = {}
        if hybrid:
            portion = case["retained"]
            parts["DAS remanescente" if case["das"] is not None else "Parcela conhecida do DAS remanescente"] = (
                portion["displayed"] if portion else None)
            for tax, ledger in case["accounts"].items():
                parts[tax.upper() + " líquido"] = cents(ledger["net"]) if ledger["net"] is not None else None
                if ledger["net"] is None:
                    pending.append(ledger.get("error") or f"Confira a base e os créditos de {tax.upper()}.")
            if case["territorial_pending"]:
                pending.append("Confira as parcelas de ICMS ou ISS fora do DAS.")
        else:
            parts["DAS" if case["das"] is not None else "Parcela conhecida do DAS"] = (
                case["amounts"]["monthly"] if case["amounts"] else None)
        parts.update(contributions)
        for group in case["groups"]:
            pending.extend(group["pending"])
        if not case["groups"]:
            pending.append("DAS depende da identificação da receita, da faixa e do anexo.")
        branch = case["branch"]
        cases.append(dict(label="Fator R · Anexo " + branch if branch else "Março",
                          parts=parts, subtotal=known_sum(parts.values())))
    if not cases and contributions:
        cases.append(dict(label="Março", parts=contributions, subtotal=known_sum(contributions.values())))
    return cases


def coverage(regime, groups):
    if not groups:
        return "Incidências por identificar."
    if regime in ("traditional", "hybrid"):
        scope = ("Os tributos abrangidos estão na composição do DAS."
                 if regime == "traditional" else "IBS e CBS têm contas externas ao DAS remanescente.")
        if all(g["annex"] not in ("IV", "unknown") for g in groups):
            scope += " Previdência patronal externa ao DAS não aplicável neste recorte."
        return scope
    activities = {g["activity"] for g in groups}
    absent = []
    if "industry" not in activities:
        absent.append("IPI")
    if "service" not in activities:
        absent.append("ISS")
    if not activities.intersection(("commerce", "industry")):
        absent.append("ICMS")
    return "Fora da incidência no recorte declarado · " + ", ".join(absent) + "." if absent else ""


def cards(engines, data, groups):
    result = []
    titles = dict(traditional="Simples Nacional tradicional", hybrid="Simples Nacional híbrido",
                  presumed="Lucro Presumido", actual="Lucro Real trimestral")
    for regime, memory in engines.items():
        pending = list(memory.get("reasons", memory.get("pending", [])))
        eligibility = memory.get("eligibility", "A confirmar")
        if regime == "traditional":
            eligibility = {"": "A confirmar", "declared": "Opção declarada",
                           "absent": "Impedimento declarado · cenário contrafactual"}[data["standing"]]
        if regime in ("traditional", "hybrid"):
            cases = simple_cases(memory, regime == "hybrid", pending)
            for group in memory.get("regular", {}).values():
                pending.extend(group["pending"])
        elif regime == "presumed":
            cases = [dict(label="Provisão conhecida e obrigações líquidas de março", subtotal=memory.get("known"))]
        else:
            cases = []
            for row in memory["scenarios"]:
                after = row["after"]
                profit = known_sum(after[k] for k in ("irpj", "additional", "csll"))
                provision = cents(profit / 3) if profit is not None else None
                parts = {"Provisão após compensações · parcelas conhecidas": provision,
                         "Obrigações identificadas de março": memory["march_known"]}
                label = "Resultado trimestral"
                if row["margin"] is not None:
                    label = f"Margem hipotética de {row['margin']:f}%".replace(".", ",")
                cases.append(dict(label=label, parts=parts, subtotal=known_sum(parts.values()),
                                  before_monthly=row["before"]["monthly"]))
            if not cases and memory.get("march_known") is not None:
                cases.append(dict(label="Obrigações identificadas de março", subtotal=memory["march_known"]))
        has_value = any(c["subtotal"] is not None for c in cases)
        scope = memory.get("completeness", memory["state"])
        if not has_value:
            has_debit = any(g.get("ibs") is not None or g.get("cbs") is not None
                            for g in memory.get("regular", {}).values())
            scope = "Parcial" if memory.get("scenarios") or memory.get("accounts") or has_debit else "Não calculado"
        if pending and has_value and scope != "Completa por cenário":
            scope = "Parcial"
        technical = "Parâmetros indisponíveis" if memory["state"] == "Parâmetros indisponíveis" else "Sucesso"
        result.append(dict(regime=regime, title=titles[regime], cases=cases, completeness=scope,
                           technical=technical, nature=memory.get("nature", "Estimativa condicional"),
                           eligibility=eligibility, coverage=coverage(regime, groups),
                           pending=list(dict.fromkeys(pending))))
    return result


def basket(engines, groups):
    hybrid, lp, real = (engines[k] for k in ("hybrid", "presumed", "actual"))
    result = dict(rows=[], period="2027-03", taxes=["IBS", "CBS"],
                  excluded="DAS, tributos sobre o lucro, ICMS, ISS, IPI e contribuições patronais.")
    hy_cases = hybrid.get("hybrid_cases")
    regular = hybrid.get("regular", {})
    if (not groups or not hy_cases or hybrid.get("state") == "Parâmetros indisponíveis"
            or not lp.get("accounts") or not real.get("accounts")
            or any(g["price"] is None or g["base"] is None or regular[g["id"]]["base"] is None
                   or regular[g["id"]]["pending"] or cents(regular[g["id"]]["base"]) != cents(g["base"])
                   for g in groups)):
        return dict(result, reason="Preço, base ou segregação ainda não conciliados para a cesta regular.")
    accounts = [
        ("Simples híbrido", {t.upper(): a for t, a in hy_cases[0]["accounts"].items()}),
        ("Lucro Presumido", lp["accounts"]), ("Lucro Real", real["accounts"]),
    ]
    if any(a[t]["debit"] is None for _, a in accounts for t in result["taxes"]):
        return dict(result, reason="Débitos de IBS e CBS em aberto em pelo menos uma trajetória.")
    net = all(a[t]["net"] is not None for _, a in accounts for t in result["taxes"])
    key = "net" if net else "debit"
    result["basis"] = "Valores líquidos após créditos" if net else "Débitos brutos antes dos créditos"
    for label, ledger in accounts:
        values = {t: cents(ledger[t][key]) for t in result["taxes"]}
        result["rows"].append(dict(label=label, values=values, subtotal=sum(values.values())))
    return result
