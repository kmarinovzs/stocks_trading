import os
from datetime import datetime, timedelta
from decimal import Decimal

import base64
import math
from io import BytesIO

from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg

import requests
from dotenv import load_dotenv
from requests_cache import CachedSession
from sqlalchemy import func, or_

from extensions import db, yf
from app.auth.models import User
from .models import Stock, Transaction


load_dotenv()


# Custom exceptions for business-level errors

class InsufficientFundsError(Exception):
    pass


class TransactionPersistenceError(Exception):
    pass


# --------------------------------------------------
# MARKET DATA SERVICE
# --------------------------------------------------

class AlphaVantageService:

    def __init__(self, api_key=None, http_session=None, cached_session=None):
        self.api_key = api_key or os.environ.get("API_KEY")
        self.http_session = http_session or requests

        self.cached_session = cached_session or CachedSession(
            cache_name="alphavantage_cache",
            expire_after=timedelta(days=1)
        )

    def get_market_movers(self):
        url = (
            "https://www.alphavantage.co/query"
            f"?function=TOP_GAINERS_LOSERS&apikey={self.api_key}"
        )

        response = self.cached_session.get(url)
        data = response.json()

        return {
            "top_gainers": data.get("top_gainers"),
            "top_losers": data.get("top_losers"),
            "most_active": data.get("most_actively_traded")
        }

    def get_global_quote(self, symbol):
        url = (
            "https://www.alphavantage.co/query"
            f"?function=GLOBAL_QUOTE&symbol={symbol}&apikey={self.api_key}"
        )

        response = self.http_session.get(url)
        data = response.json()

        return data.get("Global Quote", {})

    def get_stock_data(self, symbol):
        try:
            quote = self.get_global_quote(symbol)

            if not quote:
                return {}

            return {
                "symbol": quote.get("01. symbol"),
                "price": quote.get("05. price"),
                "latest_day": quote.get("07. latest trading day"),
                "change": quote.get("10. change percent")
            }

        except Exception as e:
            print(f"An error occurred: {e}")
            return {}


# --------------------------------------------------
# STOCK SERVICE
# --------------------------------------------------
# --------------------------------------------------
# STOCK CHART SERVICE
# --------------------------------------------------

class StockChartService:

    @staticmethod
    def create_percentage_chart(change):

        try:
            percentage = float(
                str(change).replace("%", "").replace(",", "").strip()
            )

            if not math.isfinite(percentage):
                return None

        except (TypeError, ValueError):
            return None

        # Automatically adjust the gauge scale
        scale_limit = max(
            10,
            math.ceil(abs(percentage) / 5) * 5
        )

        # Determine performance color
        if percentage > 0:
            color = "#16a34a"
        elif percentage < 0:
            color = "#dc2626"
        else:
            color = "#64748b"

        # Create medium-sized figure
        fig = Figure(
            figsize=(5, 2.8),
            dpi=150,
            facecolor="#ffffff"
        )

        canvas = FigureCanvasAgg(fig)
        ax = fig.add_subplot(111)

        ax.set_facecolor("#ffffff")

        # Gauge configuration
        radius = 1.0
        center_angle = math.pi / 2

        # Draw background gauge
        track_angles = [
            math.pi * i / 100
            for i in range(101)
        ]

        track_x = [radius * math.cos(a) for a in track_angles]
        track_y = [radius * math.sin(a) for a in track_angles]

        ax.plot(
            track_x,
            track_y,
            color="#e5e7eb",
            linewidth=15,
            solid_capstyle="round",
            zorder=1
        )

        # Clamp visual value to the gauge scale
        gauge_value = max(
            -scale_limit,
            min(percentage, scale_limit)
        )

        # Calculate value angle
        value_angle = (
            center_angle
            - (gauge_value / scale_limit) * center_angle
        )

        # Draw colored gauge segment
        value_angles = [
            center_angle + (value_angle - center_angle) * i / 60
            for i in range(61)
        ]

        value_x = [radius * math.cos(a) for a in value_angles]
        value_y = [radius * math.sin(a) for a in value_angles]

        if percentage != 0:
            ax.plot(
                value_x,
                value_y,
                color=color,
                linewidth=15,
                solid_capstyle="round",
                zorder=2
            )

        # Add endpoint indicator
        endpoint_x = radius * math.cos(value_angle)
        endpoint_y = radius * math.sin(value_angle)

        ax.scatter(
            endpoint_x,
            endpoint_y,
            s=45,
            color=color,
            edgecolors="#ffffff",
            linewidths=1.5,
            zorder=3
        )

        # Add scale markers
        for angle in [math.pi, center_angle, 0]:

            x1 = radius * math.cos(angle)
            y1 = radius * math.sin(angle)

            x2 = 1.10 * math.cos(angle)
            y2 = 1.10 * math.sin(angle)

            ax.plot(
                [x1, x2],
                [y1, y2],
                color="#9ca3af",
                linewidth=1.2
            )

        # Main percentage display
        display_value = (
            f"{percentage:+.2f}%"
            if percentage != 0
            else "0.00%"
        )

        ax.text(
            0,
            0.40,
            display_value,
            fontsize=23,
            fontweight="bold",
            color=color,
            ha="center",
            va="center"
        )

        ax.text(
            0,
            0.17,
            "DAILY CHANGE",
            fontsize=8,
            color="#6b7280",
            ha="center",
            va="center"
        )

        # Gauge scale labels
        ax.text(
            -1.08,
            -0.13,
            f"-{scale_limit:g}%",
            fontsize=8,
            color="#6b7280",
            ha="center"
        )

        ax.text(
            0,
            -0.13,
            "0%",
            fontsize=8,
            color="#6b7280",
            ha="center"
        )

        ax.text(
            1.08,
            -0.13,
            f"+{scale_limit:g}%",
            fontsize=8,
            color="#6b7280",
            ha="center"
        )

        # Remove unnecessary axes
        ax.set_xlim(-1.3, 1.3)
        ax.set_ylim(-0.25, 1.25)
        ax.set_aspect("equal")
        ax.axis("off")

        fig.subplots_adjust(
            left=0.08,
            right=0.92,
            top=0.95,
            bottom=0.08
        )

        # Convert chart into Base64 PNG
        buffer = BytesIO()
        canvas.print_png(buffer)

        image = base64.b64encode(
            buffer.getvalue()
        ).decode("ascii")

        return f"data:image/png;base64,{image}"
    

class StockService:

    def __init__(self, market_data_service):
        self.market_data = market_data_service
        self.chart_service = StockChartService()

    def search_tickers(self, query):
        search_term = f"%{query}%"

        return Stock.query.filter(
            or_(
                Stock.name.ilike(search_term),
                Stock.symbol.ilike(search_term)
            )
        ).limit(10).all()

    def get_stock_data(self, stock_id):

        stock = Stock.query.filter_by(id=stock_id).first()

        if not stock:
            return {}

        result = self.market_data.get_stock_data(stock.symbol)

        result["change_chart"] = (
            self.chart_service.create_percentage_chart(
                result.get("change")
            )
        )

        return result


# --------------------------------------------------
# PORTFOLIO SERVICE
# --------------------------------------------------

class PortfolioService:

    def __init__(self, price_provider=None):
        self.price_provider = price_provider or yf

    def get_portfolio(self, user_id):

        holdings = (
            db.session.query(
                Transaction.symbol,
                func.sum(Transaction.count).label("total_count")
            )
            .filter(Transaction.user_id == user_id)
            .group_by(Transaction.symbol)
            .having(func.sum(Transaction.count) > 0)
            .all()
        )

        current_price = {}
        total_value = {}
        total_holdings = 0

        for row in holdings:
            symbol = row.symbol

            ticker = self.price_provider.Ticker(symbol)
            price = ticker.fast_info["last_price"]

            current_price[symbol] = price
            total_value[symbol] = row.total_count * float(price)

            total_holdings += total_value[symbol]

        return {
            "holdings": holdings,
            "current_price": current_price,
            "total_value": total_value,
            "total_holdings": total_holdings
        }


# --------------------------------------------------
# TRANSACTION SERVICE
# --------------------------------------------------

class TransactionService:

    def __init__(self, market_data_service, price_provider=None):
        self.market_data = market_data_service
        self.price_provider = price_provider or yf

    def buy(self, user_id, symbol, shares):

        quote = self.market_data.get_global_quote(symbol)

        price = quote.get("05. price")
        total_cost = shares * float(price)

        user = User.query.filter_by(id=user_id).first()

        if total_cost > user.credit:
            raise InsufficientFundsError

        transaction = Transaction(
            user_id=user_id,
            symbol=symbol,
            date=datetime.now(),
            transaction_type="buy",
            amount=total_cost,
            count=shares
        )

        user.credit -= Decimal(str(total_cost))

        self._save_transaction(transaction)

    def sell(self, user_id, symbol, shares):

        ticker = self.price_provider.Ticker(symbol)
        price = ticker.fast_info["last_price"]

        total_cost = shares * float(price)

        transaction = Transaction(
            user_id=user_id,
            symbol=symbol,
            date=datetime.now(),
            transaction_type="sell",
            amount=total_cost,
            count=-shares
        )

        user = User.query.filter_by(id=user_id).first()
        user.credit += Decimal(str(total_cost))

        self._save_transaction(transaction)

    @staticmethod
    def _save_transaction(transaction):

        try:
            db.session.add(transaction)
            db.session.commit()

        except Exception as e:
            print(f"Error: {e}")
            db.session.rollback()
            raise TransactionPersistenceError from e