from flask_login import login_user, logout_user, login_required, current_user
from flask import render_template, request, redirect, url_for, flash, session

from app.extensions import db
from app.models import Tenant, Store, TenantMembership, StoreUserAccess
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
        return redirect(url_for("superadmin.dashboard"))

    return redirect(url_for("auth.select-tenant"))



@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():

    logout_user()

    flash(
        "Anda berhasil logout.",
        "success"
    )

    return redirect(url_for("auth.login"))

@auth_bp.route("/select-tenant", methods=["GET", "POST"])
@login_required
def select_tenant():
    if current_user.platform_role == "superadmin":
        return redirect(url_for("superadmin.dashboard"))

    memberships = db.session.execute(
        db.select(TenantMembership)
        .join(Tenant)
        .where(
            TenantMembership.user_id == current_user.id,
            TenantMembership.status == "active",
            Tenant.status == "active"
        )
        .order_by(Tenant.business_name.asc())
    ).scalars().all()

    if not memberships:
        session.pop("tenant_id", None)
        session.pop("store_id", None)
        flash("Akun Anda belum memiliki akses ke tenant aktif.", "warning")
        return render_template("auth/no_access.html")

    if request.method == "POST":
        tenant_id = request.form.get("tenant_id", type=int)

        membership = next(
            (m for m in memberships if m.tenant_id == tenant_id),
            None
        )

        if not membership:
            flash("Tenant tidak valid atau tidak memiliki akses.", "danger")
            return redirect(url_for("auth.select_tenant"))

        session["tenant_id"] = membership.tenant_id
        session.pop("store_id", None)

        return redirect(url_for("auth.select_store"))

    return render_template(
        "auth/select_tenant.html",
        memberships=memberships
    )


@auth_bp.route("/select-store", methods=["GET", "POST"])
@login_required
def select_store():
    if current_user.platform_role == "superadmin":
        return redirect(url_for("superadmin.dashboard"))

    tenant_id = session.get("tenant_id")

    membership = db.session.execute(
        db.select(TenantMembership)
        .join(Tenant)
        .where(
            TenantMembership.user_id == current_user.id,
            TenantMembership.tenant_id == tenant_id,
            TenantMembership.status == "active",
            Tenant.status == "active"
        )
    ).scalar_one_or_none()

    if not membership:
        session.pop("tenant_id", None)
        session.pop("store_id", None)
        return redirect(url_for("auth.select_tenant"))

    accesses = db.session.execute(
        db.select(StoreUserAccess)
        .join(Store)
        .where(
            StoreUserAccess.membership_id == membership.id,
            Store.tenant_id == membership.tenant_id,
            Store.status == "active"
        )
        .order_by(Store.store_name.asc())
    ).scalars().all()

    if not accesses:
        session.pop("store_id", None)
        flash("Belum ada cabang aktif yang diberikan kepada akun Anda.", "warning")
        return render_template("auth/no_access.html")

    if request.method == "POST":
        store_id = request.form.get("store_id", type=int)

        access = next(
            (a for a in accesses if a.store_id == store_id),
            None
        )

        if not access:
            flash("Cabang tidak valid atau Anda tidak memiliki akses.", "danger")
            return redirect(url_for("auth.select_store"))

        session["store_id"] = access.store_id

        return redirect(url_for("auth.home"))

    return render_template(
        "auth/select_store.html",
        accesses=accesses,
        membership=membership
    )