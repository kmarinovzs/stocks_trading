from flask import render_template, request, redirect, flash, url_for
from flask_login import current_user, login_required

from app.blueprint import main_bp

from .services import (
    AlphaVantageService,
    StockService,
    PortfolioService,
    TransactionService,
    InsufficientFundsError,
    TransactionPersistenceError
)


# Initialize services

market_data_service = AlphaVantageService()

stock_service = StockService(market_data_service)
portfolio_service = PortfolioService()
transaction_service = TransactionService(market_data_service)


# --------------------------------------------------
# GENERAL ROUTES
# --------------------------------------------------

@main_bp.route("/", methods=["GET"])
def index():

    market_data = market_data_service.get_market_movers()

    return render_template(
        "index.html",
        most_active=market_data["most_active"]
    )


@main_bp.route("/contact")
def contact():
    return render_template("contact.html")


@main_bp.route("/about")
def about():
    return render_template("about.html")


# --------------------------------------------------
# STOCK ROUTES
# --------------------------------------------------

@main_bp.route("/search_tickers", methods=["GET"])
def search_tickers():

    query = request.args.get("q", "").strip()

    if not query:
        return ""

    results = stock_service.search_tickers(query)

    return render_template(
        "partials/search_results.html",
        results=results
    )


@main_bp.route("/stock_query/<int:stock_id>", methods=["GET"])
def stock_query(stock_id):

    result = stock_service.get_stock_data(stock_id)

    return render_template(
        "partials/stock_data.html",
        result=result
    )


# --------------------------------------------------
# PORTFOLIO ROUTES
# --------------------------------------------------

@main_bp.route("/portfolio", methods=["GET", "POST"])
@login_required
def portfolio():

    portfolio_data = portfolio_service.get_portfolio(current_user.id)

    return render_template(
        "portfolio.html",
        user=current_user,
        **portfolio_data
    )


# --------------------------------------------------
# TRANSACTION ROUTES
# --------------------------------------------------

@main_bp.route("/buy", methods=["POST"])
@login_required
def buy():

    ticker = (request.form.get("ticker") or "").strip().upper()
    shares_input = request.form.get("shares")

    try:
        shares = int(shares_input)

        if not ticker or shares <= 0:
            raise ValueError

    except (TypeError, ValueError):
        flash("Symbol or shares count is not valid")
        return redirect(url_for("main.index"))

    try:
        transaction_service.buy(
            user_id=current_user.id,
            symbol=ticker,
            shares=shares
        )

    except InsufficientFundsError:
        flash("The cost exceeds your current available deposit!")
        return redirect(url_for("main.index"))

    except TransactionPersistenceError:
        return redirect(url_for("main.index"))

    return redirect(url_for("main.portfolio"))


@main_bp.route("/sell", methods=["POST"])
@login_required
def sell():

    symbol = (request.form.get("symbol") or "").strip()

    try:
        shares = int(request.form.get("total_count"))

        if not symbol or shares <= 0:
            raise ValueError

    except (TypeError, ValueError):
        flash("Sell operation was not possible.")
        return redirect(url_for("main.portfolio"))

    try:
        transaction_service.sell(
            user_id=current_user.id,
            symbol=symbol,
            shares=shares
        )

    except TransactionPersistenceError:
        flash("Sell operation was not possible.")
        return redirect(url_for("main.portfolio"))

    return redirect(url_for("main.portfolio"))