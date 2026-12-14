from flask import render_template

from app.extensions import db
from app.models import User, Tenant, Store
from app.modules.superadmin import superadmin_bp
from app.utils.decorators import superadmin_required


@superadmin_bp.route("/dashboard")
@superadmin_required
def dashboard():

    total_users = db.session.scalar(
        db.select(db.func.count(User.id))
    )

    total_tenants = db.session.scalar(
        db.select(db.func.count(Tenant.id))
    )

    total_stores = db.session.scalar(
        db.select(db.func.count(Store.id))
    )

    active_tenants = db.session.scalar(
        db.select(db.func.count(Tenant.id)).where(
            Tenant.status == "active"
        )
    )

    return render_template(
        "superadmin/dashboard.html",
        total_users=total_users or 0,
        total_tenants=total_tenants or 0,
        total_stores=total_stores or 0,
        active_tenants=active_tenants or 0
    )