from flask import Blueprint, render_template, redirect, url_for, flash, request
from werkzeug.security import generate_password_hash, check_password_hash
from app.auth.models import User
from flask_login import login_user, logout_user, login_required, current_user
from app.auth.forms import LoginForm, RegisterForm
from extensions import db, mail, login_manager

from app.blueprint import main_bp

@main_bp.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username).first()
        login_user(user, remember_me=form.remember_me.data)
        
    return render_template("login.html", form=form)

@main_bp.route("/register", methods=["GET", "POST"])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        user = User()
        form.populate_obj(user)
        user.hash = generate_password_hash(form.password.data)

        try:
            db.session.add(user)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            print(e)
            flash("Registration was not possible")
            return redirect(url_for("main.index"))
    return render_template("register.html", form=form)

@main_bp.route("/logout")
@login_required
def logout():
    logout_user(current_user)

    return redirect(url_for("main.index"))
