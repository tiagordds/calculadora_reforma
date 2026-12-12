"""Qualified first-quarter parameters, reviewed 2026-12-07."""
from decimal import Decimal as D

EDITION = "rapida-05"
PERIOD = "2027-03"
COEFFICIENTS = {
    "commerce": (D(".08"), D(".12")),
    "industry": (D(".08"), D(".12")),
    "service": (D(".32"), D(".32")),
}
QUARTER_LIMIT = D("1250000")
SURTAX_LIMIT = D("60000")
IRPJ_RATE = D(".15")
SURTAX_RATE = D(".10")
CSLL_RATE = D(".09")
IRPJ_UPLIFT = D(".20")
IBS_STATE = IBS_CITY = D(".05")
CBS_ASSUMPTION = D("10")
SOURCES = {
    "income": "https://www.planalto.gov.br/ccivil_03/leis/l9249.htm",
    "quarter": "https://www.planalto.gov.br/ccivil_03/leis/l9430.htm",
    "csll": "https://www.planalto.gov.br/ccivil_03/leis/l7689.htm",
    "threshold": "https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp224.htm",
    "uplift": "https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp239.htm",
    "consumption": "https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp214.htm",
    "cbs": "https://www25.senado.leg.br/web/atividade/materias/-/materia/176221",
}
