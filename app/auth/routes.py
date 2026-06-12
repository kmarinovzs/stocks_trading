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
        user = User.query.filter_by(username=form.username.data).first()
        if user is None:
            flash("Invalid username or password")
            return redirect(url_for("main.login"))
        login_user(user, remember=form.remember_me.data)
        return redirect(url_for("main.index"))
        
    return render_template("login.html", form=form)

@main_bp.route("/register", methods=["GET", "POST"])
def register():
    form = RegisterForm()
    if not form.validate_on_submit():
        print(form.errors)
    else:
        user = User(username=form.username.data, email=form.email.data, hash=generate_password_hash(form.password.data))
        dict_values = {}
        for level in form.level.choices:
            if level == "beginner":
                dict_values[level] = 10000
            elif level == "intermediate":
                dict_values[level] = 50000
            else:
                dict_values[level] = 100000
        user.credit = dict_values[form.level.data]
        
        try:
            db.session.add(user)
            db.session.commit()
            print(user.email)
        except Exception as e:
            db.session.rollback()
            print(e)
            flash("Registration was not possible")
            return redirect(url_for("main.index"))
    return render_template("register.html", form=form)

@main_bp.route("/logout")
@login_required
def logout():
    logout_user()

    return redirect(url_for("main.index"))
