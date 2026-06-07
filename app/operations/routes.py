from flask import render_template, request, redirect
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import current_user
from extensions import db, mail
from sqlalchemy import func
import requests
from .models import Stock

from app.blueprint import main_bp


@main_bp.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        pass
    
    return render_template("index.html")
    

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
    API_KEY = '81GE6INSFVNEN5ZG'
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




