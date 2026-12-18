"""Rates in percent for consumption and fractions for income taxes."""
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path

EDITION = "rapida-06"
PERIOD = "2027-03"
REVIEWED = "2026-12-12"
CBS_REFERENCE = D("10.5")
CBS_REDUCTION = D("0.1")
CBS = CBS_REFERENCE - CBS_REDUCTION
IBS_STATE = IBS_CITY = D("0.05")
MARGINS = (D(10), D(20), D(30))
IRPJ = D(".15")
ADDITIONAL = D(".10")
LIMIT = D(20000) * 3
CSLL = D(".09")
LOSS_LIMIT = D(".30")
HYBRID_SCOPE = ("Opção empresarial simulada e vendas privadas ordinárias a taxas integrais. "
                "A média estima a receita fiscal do histórico híbrido. Informe receita sem IBS e CBS ou preço final. "
                "CBS incidente de 10,4% após transição, salvo hipótese personalizada. "
                "Base máxima com exclusões zero e créditos em aberto até o refinamento.")
REGULAR = dict(revision="regular-quick-2027-02", reviewed=REVIEWED, qualified_period=PERIOD,
               reference_percent=CBS_REFERENCE, reduction_points=CBS_REDUCTION, cbs_applicable=CBS,
               ibs_state=IBS_STATE, ibs_city=IBS_CITY,
               scope="Operações privadas ordinárias, sem lei específica divergente, redução ou regime especial.",
               resolution="https://legis.senado.gov.br/norma/44612226",
               law="https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp214compilado.htm")
INCOME = dict(revision="actual-2027-q1-01", start="2027-01-01", end="2027-03-31", reviewed=REVIEWED,
              irpj=IRPJ, csll=CSLL, additional=ADDITIONAL, threshold=LIMIT, loss_limit=LOSS_LIMIT,
              rounding="Metade para cima ao centavo por base ajustada, tributo e provisão. Truncar o teto de compensação.")
SOURCES = dict(income="https://www.planalto.gov.br/ccivil_03/leis/l9249.htm",
               quarter="https://www.planalto.gov.br/ccivil_03/leis/l9430.htm",
               csll="https://www.planalto.gov.br/ccivil_03/leis/l7689.htm",
               losses="https://www.planalto.gov.br/ccivil_03/leis/l9065.htm",
               adjustments="https://www.planalto.gov.br/ccivil_03/decreto-lei/del1598.htm",
               eligibility="https://www.planalto.gov.br/ccivil_03/leis/l9718compilada.htm",
               employer="https://www.planalto.gov.br/ccivil_03/leis/l8212compilado.htm")


def cbs_rate(custom, unknown):
    if unknown:
        return None, "Em aberto por escolha do usuário"
    if custom is not None:
        return custom, "Hipótese personalizada de taxa incidente"
    return CBS, "Derivada da Resolução 61/2026 e da LC 214, arts. 14 e 347"


def digest(files):
    root = Path(__file__).resolve().parents[1]
    value = sha256()
    for name in files:
        value.update(name.encode() + b"\0" + (root / name).read_bytes().replace(b"\r\n", b"\n"))
    return value.hexdigest()
