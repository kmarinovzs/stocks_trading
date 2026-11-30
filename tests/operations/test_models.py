import pytest
from sqlalchemy.exc import IntegrityError
from app.operations.models import Transaction, Stock
from app.auth.models import User
from datetime import datetime, timezone

def test_stock_model(app_db):
    stock = Stock(symbol="NVDA", name="NVIDIA CORPORATION", status=None)
    app_db.session.add(stock)

    with pytest.raises(IntegrityError):
        app_db.session.commit()


def test_stock_model_boolean_in_string_column(app_db):
    
    stock = Stock(symbol="AAPL", name="APPLE INC", status=True)
    app_db.session.add(stock)
    
    
    app_db.session.flush()
    
    
    app_db.session.expire(stock)
    
    
    assert isinstance(stock.status, str)
    assert stock.status == "1"


def test_transaction_model_requires_not_null_fields(app_db):
    # get existing test user
    user = User.query.first()

    # Missing required `date` should raise IntegrityError on commit
    trans = Transaction(user_id=user.id, symbol="AAPL", date=None, transaction_type="buy", amount=100.0, count=1)
    app_db.session.add(trans)

    with pytest.raises(IntegrityError):
        app_db.session.commit()


def test_transaction_count_string_conversion(app_db):
    user = User.query.first()

    # Simulate form input providing shares as a string
    trans = Transaction(user_id=user.id, symbol="AAPL", date=datetime.now(timezone.utc), transaction_type="buy", amount=150.0, count="10")
    app_db.session.add(trans)
    app_db.session.flush()
    app_db.session.expire(trans)

    assert isinstance(trans.count, int)
    assert trans.count == 10


def test_transaction_negative_count_commits(app_db):
    user = User.query.first()

    # A sell transaction stores negative `count` — commit should succeed
    trans = Transaction(user_id=user.id, symbol="TSLA", date=datetime.now(timezone.utc), transaction_type="sell", amount=500.0, count=-5)
    app_db.session.add(trans)
    app_db.session.commit()

    # ensure it was persisted and has the expected negative count
    found = Transaction.query.filter_by(id=trans.id).first()
    assert found is not None
    assert found.count == -5