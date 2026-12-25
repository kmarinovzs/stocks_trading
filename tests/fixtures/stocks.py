import pytest

from app.operations.models import Stock
from extensions import db


@pytest.fixture
def sample_stock(app_db):
    stock = Stock(symbol="AAPL", name="Apple Inc.", status="Active")
    db.session.add(stock)
    db.session.commit()
    return stock


@pytest.fixture
def stock_catalog(app_db):
    stocks = [
        Stock(symbol="AAPL", name="Apple Inc.", status="Active"),
        Stock(symbol="MSFT", name="Microsoft Corporation", status="Active"),
        Stock(symbol="NVDA", name="NVIDIA Corporation", status="Active"),
    ]
    db.session.add_all(stocks)
    db.session.commit()
    return stocks
