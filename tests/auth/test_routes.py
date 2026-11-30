import pytest

from app.auth.models import User


def test_login_route_response(client):
    response = client.get("/login")

    assert response.status_code == 200


def test_login_route_data_input(client, app_db):
    response = client.post("/login", data={
        "username": "test_username",
        "password": "test_password"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Log Out" in response.data
    assert b"Dashboard" in response.data
    assert b"MOST ACTIVELY TRADED STOCKS" in response.data



def test_register_route_response(client):
    response = client.get("/register")

    assert response.status_code == 200


def test_register_route_data_input(client, app_db):
    response = client.post("/register", data={
        "level": "intermediate",
        "email": "new_email@example.com",
        "username": "new_username",
        "password": "new_password",
        "confirmation": "new_password",

    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Welcome back" in response.data


def test_logout_route_response(client):
    client.post("/login", data={
        "username": "test_username",
        "password": "test_password"
    }, follow_redirects=True)

    response = client.get("/logout", follow_redirects=True)

    assert response.status_code == 200
    assert b"Index" in response.data
    assert b"MOST ACTIVELY TRADED STOCKS" in response.data


def test_logout_route_response_no_redirects(client):   
    client.post("/login", data={
        "username": "test_username",
        "password": "test_password"
    }, follow_redirects=False)

    response = client.get("/logout", follow_redirects=False)
    assert response.status_code == 302
    assert response.headers["Location"] == "/"