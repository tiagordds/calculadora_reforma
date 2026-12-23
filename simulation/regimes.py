"""Coordinate four independent assessments of the same company's activity."""
from decimal import localcontext

from parameters import quarter
from simulation import actual, presumed
from simulation.quick import simulate_quick
from simulation.regime_summary import basket, cards
from tax.money import cents

EDITION = "comparador-01"
FILES = ("simulation/regimes.py", "simulation/regime_summary.py", "web/regime_form.py",
         "web/regimes.py")
CONVENTION = ("Receita por competência, após devoluções, cancelamentos e descontos incondicionais, "
              "com ICMS ou ISS próprios e sem IBS, CBS ou IPI cobrados por fora. "
              "Mesmo volume por atividade nas quatro trajetórias.")


def monthly_groups(data, real):
    rows = []
    for g in real.get("groups", []):
        slot = g["id"]
        fiscal = g["months"][2]
        price = g["price"]
        # The regular producers do not derive an industrial selling price including IPI.
        if g["activity"] == "industry":
            price = None
        if price is not None:
            price = cents(price)
        traditional = data[slot + "_traditional"]
        if traditional is not None:
            origin = "Receita própria informada para o tradicional"
        elif price is not None:
            traditional = price
            origin = "Mesmo volume e preço · receita fiscal mais débitos de IBS e CBS, ao centavo por grupo"
        else:
            traditional = fiscal
            origin = "Hipótese nominal de receita tradicional · preço final sem conciliação"
        annex = {"commerce": "I", "industry": "II", "service": data[slot + "_annex"] or "unknown"}[g["activity"]]
        exclusion_origin = "Hipótese aceita de base máxima"
        if g["exclusion"] is not None:
            exclusion_origin = "Informada"
        elif data[slot + "_base"] is not None:
            exclusion_origin = "Base própria informada"
        rows.append(dict(id=slot, activity=g["activity"], description=g["description"], annex=annex,
                         fiscal=fiscal, fiscal_origin=g["origins"][2], price=price,
                         base=g["regular_base"], base_origin=g["base_origin"] if g["regular_base"] is not None else "Desconhecida",
                         exclusion=g["exclusion"], exclusion_origin=exclusion_origin,
                         traditional=traditional, traditional_origin=origin,
                         same_price=price is not None and traditional == price))
    return rows


def simple_input(template, data, groups, regime, real):
    hybrid = regime == "hybrid"
    total = data[regime + "_rbt"]
    history = {m: data[regime + "_" + m] for m in template["history"]}
    # January is the overlap between Q1 and this edition's historical window.
    if (hybrid and total is None and history["2027-01"] is None and real.get("groups")
            and real["months"][0] is not None and all(g["origins"][0] == "informada" for g in real["groups"])):
        history["2027-01"] = real["months"][0]
    rows = [dict(id=g["id"], annex=g["annex"], description=g["description"], treatment="ordinary",
                 revenue=g["fiscal"] if hybrid else g["traditional"],
                 origin=g["fiscal_origin"] if hybrid else g["traditional_origin"]) for g in groups]
    payload = dict(template, regime=regime, income=data["income"] if total is None else total,
                   unit=data["unit"] if total is None else "annual", groups=rows, history=history,
                   payroll={key: data["fs_" + key] for key in template["payroll"]},
                   local_status=data["local_status"], employer_profile=data["employer_profile"],
                   employee_base=data["employees"], individual_base=data["individuals"],
                   rat_percent=data["rat"] if data["fap"] == 1 else "")
    if hybrid:
        payload.update(meaning="fiscal", hy_option=data["hy_option"], hy_purchase=data["purchases"],
                       hy_cbs=data["cbs_rate"], hy_cbs_mode="unknown" if data["cbs_unknown"] else "assumed",
                       hy_credit_mode="declared" if any(data[t+"_credit"] is not None for t in ("cbs", "ibs"))
                       else "unknown")
        payload.update({"hy_month_" + m: v for m, v in history.items()})
        for g in groups:
            key = g["id"]
            payload["hy_base_" + key] = data[key + "_base"]
            payload["hy_exclusion_" + key] = data[key + "_exclusion"]
        for tax in ("ibs", "cbs"):
            for name in ("credit", "opening", "adjustment", "reversal"):
                payload[f"hy_{tax}_{name}"] = data[f"{tax}_{name}"]
    return payload


def calculate(data, traditional_template, presumed_inputs, actual_inputs):
    with localcontext() as context:
        context.prec = 50
        special = data["activity"] == "special" or (data["activity"] == "mixed" and any(
            v == "special" for k, v in data.items() if k.endswith("_activity")))
        if special:
            # The native quarterly contracts qualify ordinary companies only.
            presumed_inputs = dict(presumed_inputs, activity="special")
            actual_inputs = dict(actual_inputs, activity="special")
        lp = presumed.simulate(presumed_inputs)
        real = actual.simulate(actual_inputs)
        groups = monthly_groups(data, real)
        engines = {}
        for regime in ("traditional", "hybrid"):
            if special:
                engines[regime] = dict(state="Atividade fora da cobertura", reasons=[
                    "Confirme o tratamento da atividade antes de apurar o Simples."])
            elif data["activity"] == "mixed" and not groups:
                engines[regime] = dict(state="Receitas por segregar", reasons=[
                    "Informe os grupos da empresa para calcular as parcelas de março."])
            else:
                engines[regime] = simulate_quick(simple_input(traditional_template, data, groups, regime, real))
        engines.update(presumed=lp, actual=real)
        return dict(edition=EDITION, period=quarter.PERIOD, quarter=["2027-01", "2027-03"],
                    inputs=data, software_sha256=quarter.digest(FILES), convention=CONVENTION,
                    scope="Atividade especial ou a confirmar no CNPJ." if special else "Receitas ordinárias declaradas.",
                    rounding="Síntese mensal e cesta regular em centavos por componente, metade para cima. "
                             "As memórias individuais conservam valores analíticos e arredondamento próprios.",
                    history_assumption="Média nominal estimada separadamente em cada trajetória até informar a janela fiscal própria.",
                    groups=groups, same_march_price=bool(groups) and all(g["same_price"] for g in groups),
                    cards=cards(engines, data, groups), basket=basket(engines, groups),
                    producers=engines, validation="Pendente de homologação fiscal")
