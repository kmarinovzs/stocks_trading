from app.filters import init_filters, price_formatter


def test_price_formatter_adds_grouping_and_two_decimal_places():
    assert price_formatter("1234.5") == "1,234.50 USD"


def test_price_formatter_handles_negative_amounts():
    assert price_formatter("-12.345") == "-12.35 USD"


def test_init_filters_registers_currency_filter(app):
    init_filters(app)

    assert app.jinja_env.filters["currency"] is price_formatter
