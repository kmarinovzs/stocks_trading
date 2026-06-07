import os
import csv
from flask import current_app
from app.operations.models import Stock
from extensions import db

def seed_tickers_from_csv():
    csv_path = os.path.join(current_app.root_path, 'data', 'listing_status.csv')

    with open(csv_path, mode="r", encoding="utf-8") as file:
        rows = csv.DictReader(file)

        for row in rows:
            exists = Stock.query.filter_by(name=row["symbol"]).first()

            if not exists:
                stock = Stock(symbol=row["symbol"], name=row["name"], status=row["status"])
                db.session.add(stock)
            try:
                db.session.commit()
            except Exception as e:
                print(f"Error: {e}")
                db.session.rollback()