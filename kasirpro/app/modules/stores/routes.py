
from flask import (
    render_template,
    redirect,
    url_for,
    flash,
    request
)

from sqlalchemy import select, or_, func

from app.extensions import db
from app.models import Store, Tenant
from app.modules.stores import stores_bp
from app.modules.stores.forms import StoreForm, StoreEditForm
from app.utils.decorators import superadmin_required


@stores_bp.route("/")
@superadmin_required
def index():
    search = request.args.get("search", "").strip()
    status = request.args.get("status", "").strip()
    tenant_id = request.args.get("tenant_id", type=int)

    query = select(Store).join(
        Tenant,
        Store.tenant_id == Tenant.id
    )

    if search:
        query = query.where(
            or_(
                Store.store_name.ilike(f"%{search}%"),
                Tenant.business_name.ilike(f"%{search}%")
            )
        )

    if status in ["active", "inactive"]:
        query = query.where(Store.status == status)

    if tenant_id:
        query = query.where(Store.tenant_id == tenant_id)

    stores = db.session.execute(
        query.order_by(Store.id.desc())
    ).scalars().all()

    tenants = db.session.execute(
        select(Tenant).order_by(Tenant.business_name.asc())
    ).scalars().all()

    total_stores = db.session.scalar(
        select(func.count(Store.id))
    ) or 0

    active_stores = db.session.scalar(
        select(func.count(Store.id)).where(
            Store.status == "active"
        )
    ) or 0

    return render_template(
        "stores/index.html",
        stores=stores,
        tenants=tenants,
        total_stores=total_stores,
        active_stores=active_stores,
        search=search,
        status=status,
        selected_tenant=tenant_id
    )


@stores_bp.route("/create", methods=["GET", "POST"])
@superadmin_required
def create():
    form = StoreForm()

    active_tenants = db.session.execute(
        select(Tenant)
        .where(Tenant.status == "active")
        .order_by(Tenant.business_name.asc())
    ).scalars().all()

    form.tenant_id.choices = [
        (0, "Pilih Bisnis / Tenant")
    ] + [
        (tenant.id, tenant.business_name)
        for tenant in active_tenants
    ]

    if not active_tenants:
        flash(
            "Belum ada tenant aktif. Tambahkan tenant terlebih dahulu.",
            "warning"
        )
        return redirect(url_for("stores.index"))

    if form.validate_on_submit():
        tenant = db.session.get(Tenant, form.tenant_id.data)

        if not tenant or tenant.status != "active":
            flash("Tenant tidak valid atau sudah nonaktif.", "danger")
            return render_template(
                "stores/create.html",
                form=form
            )

        store = Store(
            tenant_id=tenant.id,
            store_name=form.store_name.data.strip(),
            phone=form.phone.data,
            address=form.address.data,
            status=form.status.data
        )

        try:
            db.session.add(store)
            db.session.commit()

            flash("Cabang berhasil ditambahkan.", "success")
            return redirect(url_for("stores.index"))

        except Exception:
            db.session.rollback()
            flash("Gagal menyimpan data cabang.", "danger")

    return render_template(
        "stores/create.html",
        form=form
    )


@stores_bp.route("/<int:store_id>")
@superadmin_required
def detail(store_id):
    store = db.get_or_404(Store, store_id)

    return render_template(
        "stores/detail.html",
        store=store
    )


@stores_bp.route("/<int:store_id>/edit", methods=["GET", "POST"])
@superadmin_required
def edit(store_id):
    store = db.get_or_404(Store, store_id)

    form = StoreEditForm(obj=store)

    if form.validate_on_submit():
        store.store_name = form.store_name.data.strip()
        store.phone = form.phone.data
        store.address = form.address.data
        store.status = form.status.data

        try:
            db.session.commit()

            flash("Data cabang berhasil diperbarui.", "success")
            return redirect(
                url_for("stores.detail", store_id=store.id)
            )

        except Exception:
            db.session.rollback()
            flash("Gagal memperbarui data cabang.", "danger")

    return render_template(
        "stores/edit.html",
        form=form,
        store=store
    )


@stores_bp.route("/<int:store_id>/toggle-status", methods=["POST"])
@superadmin_required
def toggle_status(store_id):
    store = db.get_or_404(Store, store_id)

    store.status = (
        "inactive" if store.status == "active" else "active"
    )

    try:
        db.session.commit()
        flash("Status cabang berhasil diperbarui.", "success")

    except Exception:
        db.session.rollback()
        flash("Gagal memperbarui status cabang.", "danger")

    return redirect(
        url_for("stores.detail", store_id=store.id)
    )
