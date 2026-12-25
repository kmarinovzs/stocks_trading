from app.operations.models import Stock
from app.seed_tickers import seed_tickers_from_csv


def test_seed_tickers_imports_csv_rows(app, app_db, tmp_path, monkeypatch):
    csv_path = tmp_path / "listing_status.csv"
    csv_path.write_text(
        "symbol,name,status\nAAPL,Apple Inc.,Active\n"
        "MSFT,Microsoft Corporation,Active\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(
        "app.seed_tickers.os.path.join", lambda *parts: str(csv_path)
    )

    seed_tickers_from_csv()

    stocks = Stock.query.order_by(Stock.symbol).all()
    assert [(stock.symbol, stock.name, stock.status) for stock in stocks] == [
        ("AAPL", "Apple Inc.", "Active"),
        ("MSFT", "Microsoft Corporation", "Active"),
    ]
