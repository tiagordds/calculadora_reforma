"""One company, one complete quarter, domestic ordinary activities."""
from decimal import Decimal, ROUND_HALF_UP

from parameters import presumed as rules


def cents(value):
    return value.quantize(Decimal(".01"), rounding=ROUND_HALF_UP)


def assess(groups, additions):
    revenue = sum(g["quarter"] for g in groups)
    excess = max(0, revenue - rules.QUARTER_LIMIT)
    irpj_base = csll_base = additions
    rows = []
    for group in groups:
        irpj, csll = rules.COEFFICIENTS[group["activity"]]
        amount = group["quarter"]
        share = excess * amount / revenue if excess else Decimal(0)
        income_base = amount * irpj + share * irpj * rules.IRPJ_UPLIFT
        irpj_base += income_base
        csll_base += amount * csll
        rows.append(dict(group, excess=share, irpj_coefficient=irpj, csll_coefficient=csll,
                         irpj_base=income_base, ordinary_csll_base=amount * csll))
    ordinary = cents(irpj_base * rules.IRPJ_RATE)
    additional = cents(max(0, irpj_base - rules.SURTAX_LIMIT) * rules.SURTAX_RATE)
    # The CSLL uplift changes within Q1. Do not invent a transitional allocation.
    csll = None if excess else cents(csll_base * rules.CSLL_RATE)
    total = ordinary + additional + csll if csll is not None else None
    return dict(groups=rows, revenue=revenue, excess=excess, irpj_base=irpj_base,
                csll_base=None if excess else csll_base, irpj=ordinary, additional=additional,
                csll=csll, total=total, monthly=cents(total / 3) if total is not None else None,
                known_monthly=cents((ordinary + additional + (csll or 0)) / 3))
