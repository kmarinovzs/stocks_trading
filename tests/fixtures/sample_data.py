import pytest


SAMPLE_MARKET_MOVERS = {
    "top_gainers": [{"ticker": "AAPL", "price": "189.50"}],
    "top_losers": [{"ticker": "TSLA", "price": "175.25"}],
    "most_active": [{"ticker": "MSFT", "price": "420.10"}],
}

SAMPLE_STOCK_DATA = {
    "symbol": "AAPL",
    "price": "189.50",
    "latest_day": "2025-01-15",
    "change": "1.25%",
}


@pytest.fixture
def offline_market_data(monkeypatch):
    from app.operations import routes

    monkeypatch.setattr(
        routes.market_data_service,
        "get_market_movers",
        lambda: SAMPLE_MARKET_MOVERS,
    )
    monkeypatch.setattr(
        routes.market_data_service,
        "get_stock_data",
        lambda symbol: {**SAMPLE_STOCK_DATA, "symbol": symbol},
    )
    return SAMPLE_MARKET_MOVERS


@pytest.fixture
def registration_data():
    return {
        "level": "intermediate",
        "email": "new_user@example.com",
        "username": "new_user",
        "password": "valid-password",
        "confirmation": "valid-password",
    }
