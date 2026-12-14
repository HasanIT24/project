from flask import render_template, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user

from app.extensions import db
from app.models import User
from app.modules.auth import auth_bp
from app.modules.auth.forms import LoginForm


@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect(url_for("auth.home"))

    form = LoginForm()

    if form.validate_on_submit():

        email = form.email.data.strip().lower()

        user = db.session.execute(
            db.select(User).where(User.email == email)
        ).scalar_one_or_none()

        if user and user.status == "active" and user.check_password(form.password.data):

            login_user(
                user,
                remember=form.remember.data
            )

            flash("Login berhasil.", "success")

            return redirect(url_for("auth.home"))

        flash(
            "Email atau password salah.",
            "danger"
        )

    return render_template(
        "auth/login.html",
        form=form
    )


@auth_bp.route("/home")
@login_required
def home():

    if current_user.platform_role == "superadmin":
        return redirect(
            url_for("superadmin.dashboard")
        )

    return render_template(
        "auth/home.html"
    )


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():

    logout_user()

    flash(
        "Anda berhasil logout.",
        "success"
    )

    return redirect(url_for("auth.login"))