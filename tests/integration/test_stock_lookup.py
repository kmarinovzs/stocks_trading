from tests.fixtures.sample_data import offline_market_data
from tests.fixtures.stocks import sample_stock


def test_search_tickers_returns_matching_stocks(client, sample_stock):
    response = client.get("/search_tickers?q=app")

    assert response.status_code == 200
    assert b"AAPL" in response.data
    assert b"Apple Inc." in response.data


def test_stock_lookup_shows_market_data_without_live_api(
    client, sample_stock, offline_market_data
):
    response = client.get(f"/stock_query/{sample_stock.id}")

    assert response.status_code == 200
    assert b"AAPL" in response.data
    assert b"189.50 USD" in response.data
    assert b"2025-01-15" in response.data
    assert b"1.25%" in response.data
    assert b"data:image/png;base64," in response.data
