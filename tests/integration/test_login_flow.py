from tests.fixtures.sample_data import offline_market_data
from tests.fixtures.users import authenticated_user


def test_user_can_log_in_and_log_out(
    client, authenticated_user, offline_market_data
):
    response = client.post(
        "/login",
        data={"username": "flow_user", "password": "valid-password"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"MOST ACTIVELY TRADED STOCKS" in response.data
    assert b"Log Out" in response.data

    response = client.get("/logout", follow_redirects=True)

    assert response.status_code == 200
    assert b"MOST ACTIVELY TRADED STOCKS" in response.data
    assert b"Log In" in response.data


def test_invalid_credentials_do_not_log_user_in(client, authenticated_user):
    response = client.post(
        "/login",
        data={"username": "flow_user", "password": "incorrect-password"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Welcome back" in response.data
    assert b"Log Out" not in response.data
