from werkzeug.security import check_password_hash

from app.auth.models import User
from tests.fixtures.sample_data import offline_market_data, registration_data


def test_registration_creates_user_and_allows_login(
    client, app_db, registration_data, offline_market_data
):
    response = client.post(
        "/register", data=registration_data, follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Welcome back" in response.data

    user = User.query.filter_by(username="new_user").first()
    assert user is not None
    assert user.email == "new_user@example.com"
    assert user.credit == 50000
    assert check_password_hash(user.password_hash, "valid-password")

    response = client.post(
        "/login",
        data={"username": "new_user", "password": "valid-password"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"MOST ACTIVELY TRADED STOCKS" in response.data
    assert b"Log Out" in response.data


def test_registration_with_mismatched_passwords_is_rejected(client, app_db):
    response = client.post(
        "/register",
        data={
            "level": "beginner",
            "email": "mismatch@example.com",
            "username": "mismatch_user",
            "password": "valid-password",
            "confirmation": "different-password",
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert User.query.filter_by(username="mismatch_user").first() is None
