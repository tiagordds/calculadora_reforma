"""Independent ordinary IRPJ and CSLL loss ledgers for a complete quarter."""
from decimal import Decimal, ROUND_DOWN

from parameters import quarter as rules
from tax.money import cents

ZERO = Decimal(0)


def loss_account(adjusted, opening):
    if adjusted is None:
        return dict(adjusted=None, opening=opening, generated=None, limit=None, used=None,
                    base=None, remaining=None, closing=None)
    positive = max(ZERO, adjusted)
    generated = max(ZERO, -adjusted)
    limit = (positive * rules.LOSS_LIMIT).quantize(Decimal(".01"), rounding=ROUND_DOWN)
    used = min(limit, opening) if opening is not None else (ZERO if not limit else None)
    return dict(adjusted=adjusted, opening=opening, generated=generated, limit=limit, used=used,
                base=positive - used if used is not None else None,
                remaining=opening - used if opening is not None else None,
                closing=opening - used + generated if opening is not None else None)


def taxes(irpj_base, csll_base):
    ordinary = cents(irpj_base * rules.IRPJ) if irpj_base is not None else None
    additional = cents(max(ZERO, irpj_base - rules.LIMIT) * rules.ADDITIONAL) if irpj_base is not None else None
    csll = cents(csll_base * rules.CSLL) if csll_base is not None else None
    total = ordinary + additional + csll if None not in (ordinary, csll) else None
    return dict(irpj=ordinary, additional=additional, csll=csll, total=total,
                monthly=cents(total / 3) if total is not None else None)


def assess(irpj, csll, irpj_opening, csll_opening):
    accounts = dict(IRPJ=loss_account(irpj, irpj_opening), CSLL=loss_account(csll, csll_opening))
    before = taxes(max(ZERO, irpj) if irpj is not None else None,
                   max(ZERO, csll) if csll is not None else None)
    after = taxes(accounts["IRPJ"]["base"], accounts["CSLL"]["base"])
    return dict(accounts=accounts, before=before, after=after)
