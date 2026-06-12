def price_formatter(number: str):
    num = float(number)
    try:
        return f"{num:,.2f} USD"
    except (ValueError, TypeError):
        return num
    
def init_filters(app):
    app.jinja_env.filters["currency"] = price_formatter