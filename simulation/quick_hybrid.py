"""Monthly private domestic sales under a single regular IBS/CBS election."""
from decimal import Decimal, localcontext

from parameters import comparison, quick, quarter
from parameters.catalog import CatalogError
from simulation.quick import SOFTWARE_HASH, resolve_revenues, simulate_quick
from tax.credits import AccountError, account
from tax.option import election
from tax.service_regular import service_turnover
from tax.regular import das_portion, debits_on_base, sales
from tax.traditional import CENT, POLICY

ZERO = Decimal(0)
ALIASES = {"industry":"II", "legal":"IV", "resale":"I", "software":"factor", "service":"unknown"}


def total(values):
    values = list(values)
    return sum(sorted(values), ZERO) if values and None not in values else None


def regular_group(value, exclusion, meaning, rates, ordinary, iss_percent):
    result = dict(value=value, exclusion=exclusion, revenue=value if meaning == "fiscal" else None,
                  price=value if meaning == "price" else None, base=None, cbs=None, ibs=None, pending=[])
    if value is None or not ordinary or exclusion is None or exclusion > value:
        reason = ("Informe o valor de março." if value is None else "Tratamento regular integral fora do recorte."
                  if not ordinary else "Informe as exclusões da base." if exclusion is None
                  else "As exclusões superam o valor do grupo. Confira a composição.")
        result["pending"].append(reason)
        return result
    if iss_percent is not None:
        result["iss_assumed_percent"] = iss_percent
        share = iss_percent / 100
        if meaning == "price":
            result.update(service_turnover(value, None, None, share, exclusion, *rates))
            if result.get("issue"):
                result["pending"].append(result["issue"])
            return result
        result["iss_excluded"] = value * share
        exclusion += result["iss_excluded"]
        if exclusion > value:
            result["pending"].append("O ISS e as demais exclusões excedem a receita fiscal.")
            return result
    if meaning == "price":
        result.update(sales(value, exclusion, *rates))
    else:
        result.update(debits_on_base(value-exclusion, *rates))
        result["price"] = value + result["debit"] if result["debit"] is not None else None
    return result


def on_reported_base(value, basis, meaning, rates, exclusion, share):
    row = dict(value=value, base=basis, revenue=value if meaning == "fiscal" else None,
               price=value if meaning == "price" else None, exclusion=exclusion, pending=[])
    debits = debits_on_base(basis, *rates)
    if debits["debit"] is not None and value is not None:
        if meaning == "price":
            row["revenue"] = value - debits["debit"]
        else:
            row["price"] = value + debits["debit"]
    revenue = row["revenue"]
    if row["price"] is not None and basis > row["price"] + CENT/2:
        return dict(row, cbs=None, ibs=None, revenue=value if meaning == "fiscal" else None,
                    pending=["A base informada supera o preço final. Confira os valores."])
    if revenue is not None:
        difference = revenue - basis
        expected = exclusion
        if share is not None:
            expected = (exclusion or ZERO) + revenue * share / 100
        if difference.quantize(CENT) < 0 or (expected is not None and
                expected.quantize(CENT) != difference.quantize(CENT)):
            return dict(row, cbs=None, ibs=None, revenue=value if meaning == "fiscal" else None,
                        pending=["A base informada não reconcilia com a venda e as exclusões ao centavo."])
        row["exclusion"] = difference
    if value is None:
        row["pending"].append("Informe a venda do grupo para calcular a receita fiscal.")
    return dict(row, **debits)


def retained(amounts):
    if amounts is None:
        return None
    # Consolidated C09 rows carry the original analytical values.
    values = dict(amounts, effective_percent=amounts.get("effective_percent"))
    result = das_portion(values | {"rows":[dict(row, effective_percent=row.get("effective_percent", ZERO))
                                         for row in amounts["rows"]]}, True)
    if values["effective_percent"] is None:
        result["rows"] = [r for r in amounts["rows"] if r["tax"] not in ("IBS","CBS")]
        result.pop("effective_percent")
        result.pop("global_percent")
    return result


def credit_accounts(data, debits):
    ledgers = {}
    for tax, debit in debits.items():
        prefix = "hy_" + tax + "_"
        declared = data["hy_credit_mode"] == "declared"
        credit = data[prefix+"credit"] if declared else None
        movements = [data[prefix+key] or ZERO for key in ("opening","adjustment","reversal")]
        try:
            ledgers[tax] = account(debit, credit, *movements, None, declared) if declared else account(
                debit, None, None, None, None, None, False)
        except AccountError as exc:
            ledgers[tax] = dict(net=None, debit=debit, error=str(exc))
        ledgers[tax].update(assessed=data[prefix+"assessed"], credit_origin=(
            "apropriação empresarial declarada" if declared and credit is not None else "desconhecida"))
    return ledgers


def option_status(data, rules):
    selected = data["hy_option"] or "unknown"
    state = election(dict(option_date=data["hy_request"], cancel_date=data["hy_cancel"],
                          option_status=selected, decision_date=data["period"], refund="unknown"), data["period"], rules)
    if selected in ("future","absent"):
        state.update(active=False, status="Avaliação futura, sem opção aplicável declarada em março." if selected == "future"
                     else "Sem opção disponível declarada para março.")
    elif data["hy_request"] is None:
        if data["hy_cancel"]:
            state.update(active=None, status="Cancelamento informado sem a data do pedido. Confira a vigência.")
        elif selected == "active":
            state.update(active=True, status="Opção vigente declarada para o semestre, sem comprovação.")
    return state


def economic_inputs(data, regular_rates, meaning):
    mixed = data["annex"] == "mixed"
    hybrid_history = {m:data["hy_month_"+m] for m in data["history"]}
    history_input = dict(data, history=hybrid_history, revenue=None)
    if data["hy_average"] is not None:
        history_input.update(income=data["hy_average"], unit="monthly")
    history = resolve_revenues(history_input)
    average = resolve_revenues(dict(data, history=hybrid_history))["average"]
    current = data["hy_month"]
    if not mixed and current is None:
        current = average
    groups = data["groups"] if mixed else [dict(id="single", annex=ALIASES.get(data["annex"],data["annex"]),
        treatment="ordinary", revenue=current, description="", origin="estimada" if data["hy_month"] is None else "informada")]
    regular = {}
    fiscal = []
    for group in groups:
        gid = group["id"]
        override = data.get("hy_value_"+gid)
        value = group["revenue"] if override is None else override
        x = data.get("hy_exclusion_"+gid) if mixed else data["hy_exclusion"]
        reported = x is not None
        if not reported and data["hy_base_mode"] != "reported":
            x = ZERO
        ordinary = group["treatment"] == "ordinary" and data["annex"] != "legal"
        share = data["hy_iss"] if not mixed and group["annex"] in ("III","IV","V","factor") else None
        basis = data.get("hy_base_"+gid) if mixed else data["hy_base"]
        if basis is not None and ordinary:
            row = on_reported_base(value, basis, meaning, regular_rates, x if reported else None, share)
        else:
            row = regular_group(value, x, meaning, regular_rates, ordinary, share)
        row["base_origin"] = "informada" if basis is not None else "derivada" if row["base"] is not None else "desconhecida"
        row.update(id=gid, description=group["description"], annex_input=group["annex"],
                   value_origin="informada" if override is not None else group["origin"],
                   exclusion_origin="informada" if reported else "conciliação com base informada" if basis is not None else "hipótese de base máxima" if x is not None else "desconhecida")
        regular[gid] = row
        fiscal.append(dict(group, revenue=row["revenue"], origin="derivada do preço" if meaning == "price" else row["value_origin"]))
    known = sum((r["value"] for r in regular.values() if r["value"] is not None), ZERO)
    summed = total(r["value"] for r in regular.values())
    mismatch = mixed and current is not None and (known > current or summed is not None and current != summed)
    history.pop("revenue")
    history.pop("revenue_origin")
    return history, regular, fiscal, mismatch


def business_case(case, regular, external, data, premises, mismatch):
    portion = retained(case.get("amounts"))
    das = portion["exact"] if portion and case["das"] is not None and not mismatch else None
    groups = []
    for group in case["groups"]:
        rows = group.get("federal_rows")
        amounts = group.get("amounts")
        if amounts is None and rows:
            amounts = dict(rows=rows, gross=group["federal_subtotal"])
        groups.append(dict(id=group["id"], annex=group["annex"], band=group.get("band"),
                           annex_origin=group.get("annex_origin"), iss_capped=(amounts or {}).get("iss_capped"),
                           removed_rows=[r for r in (amounts or {}).get("rows",[]) if r["tax"] in ("IBS","CBS")],
                           pending=(["Confira ICMS ou ISS e os efeitos do sublimite. IBS e CBS seguem nas contas regulares."]
                                    if rows else group["pending"]), retained=retained(amounts)))
    debits = {tax:total(r[tax] for r in regular.values()) for tax in ("ibs","cbs")}
    ledgers = credit_accounts(data, debits)
    gross = total([das,*debits.values()])
    net = total([das,*(a["net"] for a in ledgers.values())])
    price = total(r["price"] for r in regular.values())
    outside = sum(external["components"].values(),ZERO) if external and not external["pending"] else (
        None if external else ZERO)
    sensitivities = []
    levels = [Decimal(v) for v in premises["sensitivities"]]
    if data["hy_sensitivity"] is not None and data["hy_sensitivity"] not in levels:
        levels.append(data["hy_sensitivity"])
    if gross is not None:
        for level in levels:
            credits = {tax:amount*level/100 for tax,amount in debits.items()}
            sensitivities.append(dict(percent=level, credits=credits, obligation=gross-sum(credits.values())))
    territorial_pending = bool(data["local_status"] or any("federal_rows" in g for g in case["groups"]))
    return dict(branch=case["branch"], groups=groups, retained=portion, das=das, accounts=ledgers, territorial_pending=territorial_pending,
                gross=gross, net=net, sensitivities=sensitivities, price=price, external=outside,
                gross_percent=100*gross/price if gross is not None and price else None,
                covered_gross=None if territorial_pending else total([gross,outside]),
                covered_net=None if territorial_pending else total([net,outside]))


def traditional_reference(base, regular, groups):
    prices = [regular[g["id"]]["price"] for g in groups]
    price = total(prices)
    if price is None or (base["revenue"] is not None and base["revenue"] != price.quantize(CENT)):
        return dict(reason="Reconcilie o preço final e a receita tradicional para comparar as trajetórias.")
    basket = [dict(g, revenue=p, origin="preço final mantido") for g,p in zip(groups,prices)]
    result = simulate_quick(dict(base, groups=basket, annex="mixed", revenue=price, regime="traditional"))
    return dict(price=price, history=result.get("history"), reasons=result["reasons"],
                scenarios=[dict(branch=c["branch"], das=c["das"]) for c in result.get("company_cases",[])])


def simulate_current(data):
    updated = data["edition"] == quarter.EDITION
    base = {k:v for k,v in data.items() if not k.startswith("hy_") and k != "meaning"}
    base["edition"] = quick.GROUP_REVISION
    def assumptions():
        premises = quick.load_assumptions(quick.HYBRID_REVISION)
        if updated:
            return dict(premises, revision=quarter.EDITION, reviewed=quarter.REVIEWED,
                        default_cbs=str(quarter.CBS), hybrid=quarter.HYBRID_SCOPE)
        return premises

    if data["regime"] != "hybrid":
        result = simulate_quick(base)
        result.update(inputs=data, software="quick-06.1" if updated else "quick-04.1")
        try:
            result["assumptions"] = assumptions()
        except CatalogError as exc:
            return dict(state="Parâmetros indisponíveis", reasons=[str(exc)], inputs=data)
        result["editions"][quick.HYBRID_REVISION] = quick.HYBRID_DIGEST
        return result
    memory = dict(inputs=data, software="quick-04.1", software_sha256=SOFTWARE_HASH, engines=[], guide=None,
                  nature="Cenário hipotético", completeness="Parcial", eligibility="Opção não confirmada",
                  validation="Pendente de homologação fiscal", state="Simulação híbrida parcial", reasons=[],
                  editions={quick.HYBRID_REVISION:quick.HYBRID_DIGEST}, hybrid_cases=[])
    try:
        premises = memory["assumptions"] = assumptions()
        if data["period"].strftime("%Y-%m") != premises["qualified_period"] or not data["accepted"]:
            memory["reasons"].append("Selecione março de 2027 e aceite as premissas para calcular o cenário híbrido.")
            return memory
        rules = comparison.regular_rules(data["period"])
        if updated:
            cbs, origin = quarter.cbs_rate(data["hy_cbs"], data["hy_cbs_mode"] == "unknown")
            memory.update(rate_review=quarter.REGULAR, software="quick-06.1",
                          sources=rules["sources"])
            memory["editions"][quarter.EDITION] = quarter.digest(("parameters/quarter.py",))
            memory["editions"][comparison.REVISION] = comparison.RULE_HASH
        else:
            review = memory["rate_review"] = quick.load_regular_review()
            if review["extends"] != comparison.REVISION or review["cbs_applicable"] != rules["cbs_applicable"]:
                raise CatalogError("Revisão da taxa regular incompatível.")
            memory["editions"][quick.REGULAR_REVIEW] = quick.REVIEW_DIGEST
            memory["editions"][comparison.REVISION] = comparison.RULE_HASH
            memory["sources"] = rules["sources"]
            cbs, origin = comparison.cbs_rate(rules, data["hy_cbs"] if data["hy_cbs"] is not None else Decimal(premises["default_cbs"]), data["hy_cbs_mode"] != "unknown")
        rates = cbs, Decimal(rules["ibs_state"]), Decimal(rules["ibs_city"])
        memory.update(cbs_percent=cbs, cbs_origin=origin, ibs_state=rates[1], ibs_city=rates[2],
                      option=option_status(data,rules), meaning=data["meaning"] or "fiscal")
        memory["eligibility"] = memory["option"]["status"]
        with localcontext(POLICY):
            history, regular, groups, mismatch = economic_inputs(data, rates, memory["meaning"])
            memory.update(regular=regular, hybrid_history=history, mismatch=mismatch, acquisitions=dict(
                potential_cost=data["hy_purchase"], purchase_base=data["hy_purchase_base"],
                supplier=data["hy_supplier"] or "unknown", estimated_credit=None))
            if mismatch:
                memory["reasons"].append("O valor híbrido declarado de março diverge da distribuição dos grupos.")
            fiscal_total = total(g["revenue"] for g in groups)
            if memory["meaning"] == "fiscal" and data["hy_month"] is not None:
                fiscal_total = data["hy_month"]
            assessment = simulate_quick(dict(base, annex="mixed", groups=groups, revenue=fiscal_total,
                                            income=None, history=history["series"], regime="traditional"))
            memory["editions"].update(assessment["editions"])
            memory.update(legal_parameters=assessment.get("legal_parameters"), das_sources=assessment.get("sources"),
                          fiscal_groups=groups, rbt12r=history["total"],
                          regular_validity=[rules["start"], rules["end"]], consulted=premises["reviewed"])
            for key in ("factor","fs12","known_payroll","known_calendar_revenue","rate_basis","external"):
                if key in assessment:
                    memory[key] = assessment[key]
            memory["reasons"].extend(assessment["reasons"])
            if assessment["state"] == "Parâmetros indisponíveis":
                memory["state"] = assessment["state"]
            cases = assessment.get("company_cases") or [dict(branch=None,groups=[],das=None)]
            for case in cases:
                memory["hybrid_cases"].append(business_case(case,regular,assessment.get("external"),data,premises,mismatch))
            if data["hy_reference"] == "fixed" and not mismatch:
                memory["reference"] = traditional_reference(base, regular, groups)
            if regular and all(c["gross"] is not None for c in memory["hybrid_cases"]):
                memory["state"] = "Estimativa bruta híbrida"
                memory["completeness"] = ("Bruta e após créditos no recorte" if all(
                    c["covered_net"] is not None for c in memory["hybrid_cases"]) else "Bruta para DAS, CBS e IBS")
    except CatalogError as exc:
        memory.update(state="Parâmetros indisponíveis")
        memory["reasons"].append(str(exc))
    return memory
