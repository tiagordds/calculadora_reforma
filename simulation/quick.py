"""Aggregate monthly DAS under an explicit ordinary-revenue hypothesis."""
from decimal import Decimal, localcontext
from hashlib import sha256
from pathlib import Path

from parameters import quick, retail, services
from parameters.catalog import CatalogError, DIGESTS
from simulation.history import build_series
from tax.quick import employer_contributions
from tax.services import factor_r, service_das
from tax.traditional import POLICY, assess, band_for, das_cents, rate_numerator


def software_digest():
    root = Path(__file__).resolve().parents[1]
    digest = sha256()
    for name in ("parameters/quarter.py", "parameters/catalog.py", "parameters/quick.py", "parameters/retail.py",
                 "parameters/services.py", "simulation/history.py", "simulation/quick_hybrid.py", "tax/regular.py", "tax/option.py",
                 "tax/service_regular.py", "tax/credits.py", "parameters/comparison.py", "web/hybrid_form.py", "simulation/groups.py", "simulation/mixed.py", "web/group_form.py", "simulation/quick.py",
                 "tax/quick.py", "tax/services.py", "tax/traditional.py", "web/traditional_form.py", "web/quick.py"):
        digest.update(name.encode() + b"\0" + (root / name).read_bytes().replace(b"\r\n", b"\n"))
    return digest.hexdigest()


def origin(value):
    return "desconhecida" if value is None else "informada"


SOFTWARE_HASH = software_digest()


def resolve_revenues(data):
    series = data["history"].copy()
    average = None
    estimates = {}
    if data["income"] is not None:
        estimated = build_series(dict(income=data["income"], unit=data["unit"], mode="estimated",
                                      accept_history=True, history={}), data["period"])
        average, estimates = estimated["average"], estimated["series"]
    origins = {}
    for month, value in series.items():
        origins[month] = origin(value)
        if value is None and month in estimates:
            series[month] = estimates[month]
            origins[month] = "estimada"
    complete = None not in series.values()
    origins_used = set(origins.values())
    history_origin = next(iter(origins_used)) if len(origins_used) == 1 else "mista"
    period_value = data["revenue"]
    return dict(series=series, origins=origins, total=sum(series.values()) if complete else None,
                known_months=sum(v is not None for v in data["history"].values()),
                origin=history_origin, average=average,
                revenue=period_value if period_value is not None else average,
                revenue_origin="estimada" if period_value is None and average is not None else origin(period_value))


def assess_annex(annex, revenue, basis, band, rules):
    if annex in ("I", "II") or band["number"] == 6:
        return assess(revenue, basis, band)
    return service_das(revenue, basis, band, rules)


def scenario(annex, basis, revenue, band, rules, annex_origin):
    effective = rate_numerator(basis, band) * 100 / basis
    result = dict(annex=annex, annex_origin=annex_origin, band=band, effective=effective)
    if revenue is not None:
        amounts = assess_annex(annex, revenue, basis, band, rules)
        annual = amounts.pop("annual", amounts["monthly"] * 12)
        result.update(amounts=amounts, annual=annual if revenue * 12 <= Decimal(rules["annual_sublimit"]) else None)
    return result


def simulate_quick(data):
    if data["edition"] in (quick.HYBRID_REVISION, "rapida-06"):
        from simulation.quick_hybrid import simulate_current
        return simulate_current(data)
    legacy = data["edition"] == quick.LEGACY_REVISION
    memory = dict(inputs=data, software="quick-01.1" if legacy else "quick-02.1", software_sha256=SOFTWARE_HASH, engines=[],
                  input_origins={k: origin(v) for k, v in data.items() if k not in ("history", "payroll")},
                  payroll_origins={k: origin(v) for k, v in data["payroll"].items()},
                  history_input_origins={k: origin(v) for k, v in data["history"].items()},
                  editions={data["edition"]: quick.LEGACY_DIGEST if legacy else quick.DIGEST}, sources={}, scenarios=[], reasons=[],
                  state="Não calculável", eligibility="Elegibilidade não confirmada",
                  validation="Pendente de homologação fiscal", guide=None)
    memory["input_origins"]["edition"] = "revisão fixada pelo servidor"
    memory["input_origins"]["annex"] = "desconhecida" if data["annex"] == "unknown" else "informada"
    memory["rounding"] = "Decimal, 34 dígitos, metade para cima ao centavo e mínimo positivo de R$ 0,01."
    current = data["edition"] == quick.GROUP_REVISION
    grouped = current and data["annex"] == "mixed"
    if current:
        memory.update(software="quick-03.1", editions={quick.GROUP_REVISION: quick.GROUP_DIGEST})
    if not legacy:
        memory.update(nature="Estimativa condicional", completeness="Sem valor calculado")
        memory["input_origins"]["local_status"] = "informada" if data["local_status"] else "hipótese do recorte"
        for key in ("employer_profile", "rat_percent"):
            memory["input_origins"][key] = origin(data[key] or None)
    reasons = memory["reasons"]
    try:
        assumptions = quick.load_assumptions(data["edition"])
        memory["assumptions"] = assumptions
        if data["period"].strftime("%Y-%m") != assumptions["qualified_period"]:
            reasons.append("A única competência qualificada é março de 2027.")
        if data["regime"] != "traditional":
            reasons.append("A estimativa rápida deste regime é futura. O regime habilitado é o Simples tradicional.")
        if reasons:
            return memory
        activity_questions = {
            "service": "Qual serviço gera a receita? Selecione advocacia, serviço sujeito ao Fator R ou o anexo confirmado pela contabilidade.",
            "mixed": "Separe a receita do mês por atividade. O exemplo misto detalhado cobre revenda e software em Florianópolis.",
            "unknown": "Selecione a descrição que corresponde à receita da empresa ou confirme o anexo com a contabilidade.",
        }
        if not legacy and not grouped and data["annex"] in activity_questions:
            reasons.append(activity_questions[data["annex"]])
            memory["state"] = "Parcial"
            return memory
        if not data["accepted"]:
            reasons.append("Para usar a estimativa, confira as condições e marque o aceite se forem aplicáveis.")
            return memory
        history = memory["history"] = resolve_revenues(data)
        annex = data["annex"]
        if legacy and annex in ("II", "IV"):
            reasons.append("Os anexos II e IV ficam fora da cobertura desta edição.")
            return memory
        if annex == "unknown":
            reasons.append("Confira o anexo com a contabilidade ou indique se sua atividade está sujeita ao Fator R.")
            memory["state"] = "Parcial"
            return memory

        rules = services.load_rules()
        memory["editions"][services.REVISION] = services.DIGEST
        memory["legal_parameters"] = dict(origin="oficial", start=rules["start"], end=rules["end"],
                                          consulted=rules["consulted"], sublimit=rules["annual_sublimit"],
                                          zero_rate_basis=rules["zero_rate_basis"], threshold=rules["threshold"])
        memory["sources"]["national"] = {k: rules["sources"][k] for k in ("activity", "history", "exceptions", "transition", "tables")}
        annexes = rules["annexes"].copy()
        if grouped:
            from simulation.groups import reconcile
            reconcile(data, history, memory)
        if annex in ("I", "resale") or grouped:
            trade = retail.load_retail(data["period"])
            annexes["I"] = trade["bands"]
            memory["editions"].update({retail.BASE: DIGESTS[retail.BASE], retail.REVISION: retail.DIGEST})
            memory["sources"]["retail"] = trade["source"]
        if not legacy:
            tables = quick.load_tables(data["period"])
            rules.update(tables=tables)
            memory["editions"][quick.TABLE_REVISION] = quick.TABLE_DIGEST
            memory["sources"]["expansion"] = tables["sources"]
            memory["legal_parameters"].update(annual_limit=tables["annual_limit"], expansion_consulted=tables["consulted"])
            annexes.update(tables["annexes"])
            for name, bands in annexes.items():
                annexes[name] = [b for b in bands if b["number"] < 6] + [tables["federal_sixth"][name]]
            if annex in ("IV", "legal"):
                rules["capped_remainder_percent"] = tables["iv_capped_remainder_percent"]
        with localcontext(POLICY):
            calculate(data, history, annexes, rules, memory)
    except CatalogError as exc:
        memory.update(state="Parâmetros indisponíveis")
        reasons.append(str(exc))
    return memory


def calculate(data, history, annexes, rules, memory):
    reasons = memory["reasons"]
    total = history["total"]
    revenue = history["revenue"]
    limit = Decimal(rules["annual_sublimit"])
    annual_known = {}
    for month, value in history["series"].items():
        if value is not None:
            annual_known[month[:4]] = annual_known.get(month[:4], 0) + value
    year = str(data["period"].year)
    if "group_reconciliation" in memory:
        revenue = memory["group_reconciliation"]["screening_revenue"]
    if revenue is not None:
        annual_known[year] = annual_known.get(year, 0) + revenue
    memory["known_calendar_revenue"] = annual_known
    tables = rules.get("tables")
    if tables:
        national_limit = Decimal(tables["annual_limit"])
        if any(value > national_limit for value in annual_known.values()):
            reasons.append("A soma conhecida de um ano civil supera R$ 4,8 milhões. Confira o mês do excesso, a abertura e os efeitos sobre a permanência no Simples.")
            return
    calendar_excess = any(value > limit for value in annual_known.values())
    if calendar_excess:
        if not tables:
            reasons.append("As receitas consideradas já superam o sublimite em um ano civil. Revise os dados e o recolhimento fora do DAS.")
            return
        reasons.append("A soma conhecida de um ano civil supera o sublimite de R$ 3,6 milhões. Confira a receita do ano anterior, o acumulado até março e o mês em que ocorreu o excesso para definir os efeitos.")
    known_history = sum(value for value in history["series"].values() if value is not None)
    if tables and known_history > national_limit:
        reasons.append("A receita dos doze meses supera a sexta faixa de R$ 4,8 milhões. Confira separadamente os limites do ano civil.")
        return
    if not tables and known_history > limit:
        reasons.append("A receita dos doze meses supera o teto da quinta faixa de R$ 3,6 milhões.")
        return
    if total is None:
        if data["annex"] == "mixed":
            from simulation.groups import company_contributions
            memory["external"] = company_contributions(data, data["groups"], rules)
            memory["completeness"] = "Parcial"
        if tables and data["annex"] in ("IV", "legal") and data["employer_profile"] == "ordinary":
            external = employer_contributions(data, tables)
            if external["components"]:
                memory["scenarios"].append(dict(
                    annex="IV", annex_origin="declarada sob condição", external=external,
                    calculated_total=sum(external["components"].values()), complete=False,
                    pending=["DAS: falta determinar a faixa."] + external["pending"]))
                memory["completeness"] = "Parcial"
        reasons.append("Informe o faturamento médio ou complete os doze meses da janela para determinar a faixa.")
        memory["state"] = "Parcial"
        return
    basis = total if total else Decimal(rules["zero_rate_basis"])
    memory["rate_basis"] = basis
    if data["annex"] == "mixed":
        from simulation.groups import calculate_groups
        calculate_groups(data, history, memory, basis, annexes, rules, calendar_excess)
        return
    selected, annex_origin = select_annex(data["annex"], data, total, rules, memory)
    for name in selected:
        band = band_for(basis, annexes[name])
        case = scenario(name, basis, revenue, band, rules, annex_origin)
        if tables:
            summarize_case(case, data, revenue, rules, basis, calendar_excess)
        memory["scenarios"].append(case)
    if revenue is None:
        reasons.append("A alíquota já está disponível. Informe a receita de março ou a média para estimar o DAS.")
        memory["state"] = "Parcial"
    else:
        memory["state"] = "Cenários hipotéticos" if len(selected) == 2 else "Estimativa condicional"

    if tables:
        complete = all(case["complete"] for case in memory["scenarios"])
        memory["nature"] = "Cenários hipotéticos" if len(selected) > 1 else "Estimativa condicional"
        memory["completeness"] = "Completa por cenário" if complete and len(selected) > 1 else (
            "Completa no recorte" if complete else "Parcial")
        if not complete:
            memory["state"] = "Parcial"


def summarize_case(case, data, revenue, rules, basis, calendar_excess, include_employer=True):
    annex = case["annex"]
    sixth = case["band"]["number"] == 6
    local_tax = "ICMS" if annex in ("I", "II") else "ISS"
    pending = []
    amounts = case.get("amounts")
    subtotal = None
    if sixth or calendar_excess or data["local_status"]:
        pending.append(f"{local_tax} e IBS: conferir acumulados anuais, datas dos efeitos e recolhimento dentro ou fora do DAS.")
        if data["local_status"] == "outside":
            pending[-1] = f"{local_tax} e IBS fora do DAS conforme impedimento informado. A apuração externa depende de dados das operações."
        # In bands 1–5 retain only federal rows of the ordinary assessment.
        # Keep their original analytical values, then round the federal subtotal once.
        if not sixth and not amounts:
            # A unit of revenue recovers the same analytical rates when the month is unknown.
            unit_amounts = assess_annex(annex, Decimal(1), basis, case["band"], rules)
            case["federal_rate"] = sum(row["effective_percent"] for row in unit_amounts["rows"]
                                       if row["tax"] not in (local_tax, "IBS"))
        if amounts and not sixth:
            rows = [row for row in amounts["rows"] if row["tax"] not in (local_tax, "IBS")]
            case["federal_rows"] = rows
            case["federal_rate"] = sum(row["effective_percent"] for row in rows)
            subtotal = das_cents(sum(row["exact"] for row in rows))
        elif sixth:
            case["federal_rate"] = case["effective"]
            if amounts:
                case["federal_rows"] = amounts["rows"]
                subtotal = amounts["monthly"]
        if not include_employer and sixth and amounts:
            case["federal_gross"] = amounts["gross"]
        case.update(federal_subtotal=subtotal, federal_only_das=data["local_status"] == "outside")
        for key in ("effective", "amounts", "annual"):
            case.pop(key, None)
    elif amounts:
        subtotal = amounts["monthly"]
    if revenue is None:
        pending.append("Receita de março para estimar o valor em reais.")
    if annex == "IV" and include_employer:
        external = employer_contributions(data, rules["tables"])
        case["external"] = external
        pending.extend(external["pending"])
        if external["components"]:
            subtotal = (subtotal or Decimal(0)) + sum(external["components"].values())
    case.update(pending=pending, calculated_total=subtotal, complete=not pending,
                covered_percent=100 * subtotal / revenue if not pending and revenue else None)


def select_annex(annex, data, total, rules, memory):
    reasons = memory["reasons"]
    selected, annex_origin = [annex], "informada sob condição"
    if annex == "resale":
        selected, annex_origin = ["I"], "hipótese de revenda ordinária informada"
    if annex == "industry":
        selected, annex_origin = ["II"], "hipótese de venda ordinária de produção própria"
    if annex == "legal":
        selected, annex_origin = ["IV"], "hipótese de prestação exclusiva de serviços advocatícios"
    if annex in ("factor", "software"):
        payroll = data["payroll"]
        missing = [key for key, value in payroll.items() if value is None]
        memory["missing_payroll"] = missing
        if missing:
            known = [value for value in payroll.values() if value is not None]
            floor = sum(known) if known else None
            memory["known_payroll"] = floor
            if floor is not None and factor_r(floor, total, rules)["annex"] == "III":
                selected, annex_origin = ["III"], "derivada do mínimo informado de folha"
                reasons.append("A parcela conhecida da folha já alcança o limiar do Anexo III. Complete a folha para obter o Fator R exato.")
            else:
                selected, annex_origin = ["III", "V"], "hipotética"
                reasons.append("Complete os quatro totais da folha para identificar qual cenário se aplica pelo Fator R.")
        else:
            fs12 = memory["fs12"] = sum(payroll.values())
            factor = memory["factor"] = factor_r(fs12, total, rules)
            selected, annex_origin = [factor["annex"]], "derivada do Fator R sob as condições informadas"
    return selected, annex_origin
