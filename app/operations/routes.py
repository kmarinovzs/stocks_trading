from flask import render_template, request, redirect
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import current_user
from extensions import db, mail
from .forms import StockSearchForm
from sqlalchemy import func
import requests

from app.blueprint import main_bp


@main_bp.route("/", methods=["GET"])
def index():
    if request.method == "GET":
        form = StockSearchForm()
        return render_template("index.html", form=form)


@main_bp.route("/contact")
def contact():

    return render_template("contact.html")

@main_bp.route("/about")
def contact():

    return render_template("about.html")
    

