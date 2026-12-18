from decimal import Decimal, ROUND_HALF_UP


def cents(value):
    return value.quantize(Decimal(".01"), rounding=ROUND_HALF_UP)
