"""Price functions of the shop. Rules: docs/pricing.md"""


def parse_price(text):
    """Price typed by a supplier -> cents."""
    number = text.replace('EUR', '').strip().replace(',', '.')
    return round(float(number) * 100)


def percent_of(amount, percent):
    """Percentage of an amount, in whole cents."""
    return round(amount * float(percent) / 100)


def line_total(quantity, tiers):
    """Total of one order line with quantity prices."""
    price = None
    for minimum, tier_price in tiers:
        if quantity >= minimum:
            price = tier_price
    return quantity * price


def apply_vouchers(total, vouchers):
    """What is left to pay after the vouchers."""
    raise NotImplementedError


def split_discount(discount, amounts):
    """Share of a discount for each order line."""
    raise NotImplementedError


def sale_price(day, regular, periods):
    """Price on one day, with sale periods."""
    for first, last, price in periods:
        if first <= day < last:
            return price
    return regular
