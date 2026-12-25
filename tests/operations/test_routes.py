import pytest
from app.operations.models import Transaction, Stock
from app.auth.models import User

def test_buy_route_get(client, app_db):
    client.post("/login", data ={
        "username": "test_username",
        "password": "test_password"
    }, follow_redirects=True)

    response = client.post("/buy", data={
        "ticker": "NVDA",
        "shares": "-1000"
    }, follow_redirects=False)

    assert response.status_code == 302
    assert response.headers["Location"] == "/"
    

def test_negative_credit_cancel(client, app_db):
    client.post("/login", data ={
        "username": "test_username",
        "password": "test_password"
    }, follow_redirects=True)

    user = User.query.first()
    user.credit -= 100000
    app_db.session.commit()

    response = client.post("/buy", data={
    "ticker": "TSLA",
    "shares": "100"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"The cost exceeds your current available deposit!" in response.data
