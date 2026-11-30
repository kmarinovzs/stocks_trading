from flask import render_template, request, redirect, flash, url_for
from flask_login import current_user, login_required
from extensions import db, yf
from sqlalchemy import func, or_
import requests
from requests_cache import CachedSession
from datetime import timedelta, datetime
from .models import Stock, Transaction
from app.auth.models import User
import os
from dotenv import load_dotenv
from app.blueprint import main_bp
from decimal import Decimal
from sqlalchemy.dialects.postgresql import UUID

load_dotenv()

API_KEY = os.environ.get("API_KEY")

av_session = CachedSession(
    cache_name='alphavantage_cache',
    expire_after=timedelta(days=1)
)
    

@main_bp.route("/", methods=["GET"])
def index():
    
    url = f"https://www.alphavantage.co/query?function=TOP_GAINERS_LOSERS&apikey={API_KEY}"
    response = av_session.get(url)
    data = response.json()

    top_gainers = data.get('top_gainers')
    top_losers = data.get('top_losers')
    most_active = data.get('most_actively_traded')

    return render_template("index.html", most_active=most_active)
    

@main_bp.route("/contact")
def contact():
    return render_template("contact.html")


@main_bp.route("/about")
def about():
    return render_template("about.html")
    

@main_bp.route("/search_tickers", methods=["GET"])
def search_tickers():
    q = request.args.get("q", "").strip()

    if not q:
        return ""
    
    search_term = f"%{q}%"

    results = Stock.query.filter(or_(Stock.name.ilike(search_term), Stock.symbol.ilike(search_term))).limit(10).all()

    return render_template("partials/search_results.html", results=results)

    
@main_bp.route("/stock_query/<int:stock_id>", methods=["GET"])
def stock_query(stock_id):

    stock = Stock.query.filter_by(id=stock_id).first()
    SYMBOL = stock.symbol

    url = f'https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={SYMBOL}&apikey={API_KEY}'
    result = {}
    try:
        response = requests.get(url)
        data = response.json()
        print("DEBUG ALPHA VANTAGE RESPONSE:", data)

        quote = data.get("Global Quote", {})

        if quote:
            result["symbol"] = quote.get("01. symbol")
            result["price"] = quote.get("05. price")
            result["latest_day"] = quote.get("07. latest trading day")
            result["change"] = quote.get("10. change percent")

        else:
            print("Error: Could not retrieve data. Check your API key or symbol.")

    except Exception as e:
        print(f"An error occurred: {e}")

    return render_template("partials/stock_data.html", result=result)


@main_bp.route("/portfolio", methods=["GET", "POST"])
@login_required
def portfolio():
    holdings = (db.session.query(Transaction.symbol, func.sum(Transaction.count).label("total_count"))
               .filter(Transaction.user_id==current_user.id).group_by(Transaction.symbol).having(func.sum(Transaction.count) > 0).all())
    current_price = {}
    total_value = {}
    total_holdings = 0
    for row in holdings:
        SYMBOL = row.symbol
        ticker = yf.Ticker(SYMBOL)
        price = ticker.fast_info["last_price"]

        current_price[SYMBOL] = price
        total_value[SYMBOL] = row.total_count * float(price)
        total_holdings += total_value[SYMBOL]
    user = current_user
    for trans in user.transactions:
        print(trans.symbol, trans.date)
    return render_template("portfolio.html", holdings=holdings, current_price=current_price, total_value=total_value, user=user, total_holdings=total_holdings)


@main_bp.route("/buy", methods=["POST"])
@login_required
def buy():
    ticker = request.form.get("ticker").upper()
    shares = request.form.get("shares")

    if not ticker or not shares:
        flash("Symbol or shares count is not valid")
        return redirect(url_for("main.index"))
    else:
        SYMBOL = ticker
        url = f"https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={SYMBOL}&apikey={API_KEY}"

        response = requests.get(url)
        data = response.json()
        quote = data.get("Global Quote", {})

        price = quote.get("05. price")
        total_cost = int(shares) * float(price)
        available = User.query.filter_by(id=current_user.id).first().credit
        if total_cost > available:
            flash("The cost exceeds your current available deposit!")
            return redirect(url_for("main.index"))

        user_id = current_user.id
        

        transaction = Transaction(user_id=user_id, symbol=ticker, date=datetime.now(), transaction_type="buy", amount=total_cost, count=shares)
        user = User.query.filter_by(id=user_id).first()
        user.credit -= Decimal(str(total_cost))

    try:
        db.session.add(transaction)
        db.session.commit()
        return redirect(url_for("main.portfolio"))
    except Exception as e:
        print(f"Error: {e}")
        db.session.rollback()
        return redirect(url_for("main.index"))
    

@main_bp.route("/sell", methods=["POST"])
@login_required
def sell():
    symbol = request.form.get("symbol")
    total_count = int(request.form.get("total_count"))

    ticker = yf.Ticker(symbol)
    price = ticker.fast_info["last_price"]
    total_cost = total_count * float(price)

    transaction = Transaction(user_id=current_user.id, symbol=symbol, date=datetime.now(), transaction_type="sell", amount=total_cost, count=total_count * -1)

    user = User.query.filter_by(id=current_user.id).first()
    user.credit += Decimal(str(total_cost))

    try:
        db.session.add(transaction)
        db.session.commit()
        return redirect(url_for("main.portfolio"))
    except Exception as e:
        db.session.rollback()
        flash("Sell operation was not possible.")
        return redirect(url_for("main.porfolio"))