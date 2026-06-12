from flask import render_template, request, redirect, flash, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import current_user, login_required
from extensions import db, mail
from sqlalchemy import func
import requests
from requests_cache import CachedSession
import datetime
from datetime import timedelta
from .models import Stock, Transaction
import os
from dotenv import load_dotenv
from app.blueprint import main_bp

load_dotenv()

API_KEY = os.environ.get("API_KEY")

av_session = CachedSession(
    cache_name='alphavantage_cache',
    expire_after=timedelta(days=1)
)
    

@main_bp.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        pass
    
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

    results = Stock.query.filter(Stock.name.ilike(search_term)).limit(10).all()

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
    return render_template("portfolio.html")


@main_bp.route("/buy", methods=["POST"])
@login_required
def buy():
    ticker = request.form.get("ticker")
    shares = request.form.get("shares")

    if not ticker or not shares:
        flash("Symbol or shares count is not valid")
    else:
        transaction = Transaction(user_id=current_user.id, symbol=ticker, date=datetime.now(), type="buy", amount=shares)

    try:
        db.session.add(transaction)
        db.session.commit()
    except Exception as e:
        print(f"Error: {e}")
        db.session.rollback()
        return redirect(url_for("main.index"))