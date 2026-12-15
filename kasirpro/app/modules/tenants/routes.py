
import re
from uuid import uuid4

from flask import (
    render_template,
    redirect,
    url_for,
    flash,
    request,
    abort
)

from sqlalchemy import select, or_

from app.extensions import db
from app.models import Tenant
from app.modules.tenants import tenants_bp
from app.modules.tenants.forms import TenantForm
from app.utils.decorators import superadmin_required


def generate_slug(name):
    slug = re.sub(
        r"[^a-z0-9]+",
        "-",
        name.lower()
    ).strip("-")

    if not slug:
        slug = "tenant"

    original_slug = slug

    existing = db.session.execute(
        select(Tenant.id).where(Tenant.slug == slug)
    ).first()

    if existing:
        slug = f"{original_slug}-{uuid4().hex[:6]}"

    return slug


@tenants_bp.route("/")
@superadmin_required
def index():
    search = request.args.get("search", "").strip()
    status = request.args.get("status", "").strip()

    query = select(Tenant)

    if search:
        query = query.where(
            or_(
                Tenant.business_name.ilike(f"%{search}%"),
                Tenant.slug.ilike(f"%{search}%")
            )
        )

    if status in ["active", "inactive"]:
        query = query.where(Tenant.status == status)

    tenants = db.session.execute(
        query.order_by(Tenant.created_at.desc())
    ).scalars().all()

    total_tenants = db.session.scalar(
        select(db.func.count(Tenant.id))
    ) or 0

    active_tenants = db.session.scalar(
        select(db.func.count(Tenant.id)).where(
            Tenant.status == "active"
        )
    ) or 0

    return render_template(
        "tenants/index.html",
        tenants=tenants,
        total_tenants=total_tenants,
        active_tenants=active_tenants,
        search=search,
        status=status
    )


@tenants_bp.route("/create", methods=["GET", "POST"])
@superadmin_required
def create():
    form = TenantForm()

    if form.validate_on_submit():
        tenant = Tenant(
            business_name=form.business_name.data.strip(),
            slug=generate_slug(form.business_name.data),
            phone=form.phone.data,
            address=form.address.data,
            status=form.status.data
        )

        try:
            db.session.add(tenant)
            db.session.commit()

            flash("Tenant berhasil ditambahkan.", "success")
            return redirect(url_for("tenants.index"))

        except Exception:
            db.session.rollback()
            flash("Gagal menyimpan tenant.", "danger")

    return render_template(
        "tenants/create.html",
        form=form
    )


@tenants_bp.route("/<int:tenant_id>")
@superadmin_required
def detail(tenant_id):
    tenant = db.get_or_404(Tenant, tenant_id)

    return render_template(
        "tenants/detail.html",
        tenant=tenant
    )


@tenants_bp.route("/<int:tenant_id>/edit", methods=["GET", "POST"])
@superadmin_required
def edit(tenant_id):
    tenant = db.get_or_404(Tenant, tenant_id)

    form = TenantForm(obj=tenant)

    if form.validate_on_submit():
        tenant.business_name = form.business_name.data.strip()
        tenant.phone = form.phone.data
        tenant.address = form.address.data
        tenant.status = form.status.data

        try:
            db.session.commit()
            flash("Data tenant berhasil diperbarui.", "success")
            return redirect(
                url_for("tenants.detail", tenant_id=tenant.id)
            )

        except Exception:
            db.session.rollback()
            flash("Gagal memperbarui tenant.", "danger")

    return render_template(
        "tenants/edit.html",
        form=form,
        tenant=tenant
    )


@tenants_bp.route("/<int:tenant_id>/toggle-status", methods=["POST"])
@superadmin_required
def toggle_status(tenant_id):
    tenant = db.get_or_404(Tenant, tenant_id)

    tenant.status = (
        "inactive" if tenant.status == "active" else "active"
    )

    try:
        db.session.commit()
        flash("Status tenant berhasil diperbarui.", "success")

    except Exception:
        db.session.rollback()
        flash("Gagal memperbarui status tenant.", "danger")

    return redirect(url_for("tenants.detail", tenant_id=tenant.id))
