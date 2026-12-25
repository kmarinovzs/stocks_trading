def test_seed_tickers_command_calls_seed_function(app, monkeypatch):
    from app import commands

    called = []
    monkeypatch.setattr(
        commands, "seed_tickers_from_csv", lambda: called.append(True)
    )

    result = app.test_cli_runner().invoke(args=["seed-tickers"])

    assert result.exit_code == 0
    assert called == [True]
