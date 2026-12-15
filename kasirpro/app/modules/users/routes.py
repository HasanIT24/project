from flask import request, render_template, redirect, url_for, flash
from sqlalchemy import select, or_, func

from app.extensions import db
from app.models import (
    User,
    Tenant,
    Store,
    TenantMembership,
    StoreUserAccess
)

from app.modules.users import users_bp
from app.modules.users.forms import UserForm, UserEditForm
from app.utils.decorators import superadmin_required


def load_tenants():
    return db.session.execute(
        select(Tenant)
        .where(Tenant.status == "active")
        .order_by(Tenant.business_name.asc())
    ).scalars().all()


def load_stores(tenant_id, active_only=True):
    if not tenant_id:
        return []

    query = select(Store).where(
        Store.tenant_id == tenant_id
    )

    if active_only:
        query = query.where(Store.status == "active")

    return db.session.execute(
        query.order_by(Store.store_name.asc())
    ).scalars().all()

@users_bp.route("/")
@superadmin_required
def index():
    search = request.args.get("search", "").strip()
    tenant_id = request.args.get("tenant_id", type=int)
    role = request.args.get("role", "").strip()
    status = request.args.get("status", "").strip()

    query = (
        select(TenantMembership)
        .join(User, TenantMembership.user_id == User.id)
        .join(Tenant, TenantMembership.tenant_id == Tenant.id)
    )

    if search:
        query = query.where(
            or_(
                User.name.ilike(f"%{search}%"),
                User.email.ilike(f"%{search}%")
            )
        )

    if tenant_id:
        query = query.where(
            TenantMembership.tenant_id == tenant_id
        )

    if role in ["store_admin", "cashier"]:
        query = query.where(TenantMembership.role == role)

    if status in ["active", "inactive"]:
        query = query.where(TenantMembership.status == status)

    memberships = db.session.execute(
        query.order_by(TenantMembership.id.desc())
    ).scalars().all()

    tenants = db.session.execute(
        select(Tenant).order_by(Tenant.business_name.asc())
    ).scalars().all()

    total_users = db.session.scalar(
        select(func.count(TenantMembership.id))
    ) or 0

    active_users = db.session.scalar(
        select(func.count(TenantMembership.id)).where(
            TenantMembership.status == "active"
        )
    ) or 0

    return render_template(
        "users/index.html",
        memberships=memberships,
        tenants=tenants,
        total_users=total_users,
        active_users=active_users,
        search=search,
        tenant_id=tenant_id,
        role=role,
        status=status
    )



@users_bp.route("/create", methods=["GET", "POST"])
@superadmin_required
def create():
    form = UserForm()

    tenants = load_tenants()
    form.tenant_id.choices = [
        (tenant.id, tenant.business_name)
        for tenant in tenants
    ]

    # Ambil tenant dari URL ketika halaman dimuat ulang
    selected_tenant_id = request.args.get("tenant_id", type=int)

    if request.method == "POST":
        selected_tenant_id = form.tenant_id.data

    # Isi pilihan cabang berdasarkan tenant
    stores = load_stores(selected_tenant_id)

    form.store_ids.choices = [
        (store.id, store.store_name)
        for store in stores
    ]

    if request.method == "GET" and selected_tenant_id:
        form.tenant_id.data = selected_tenant_id

    if form.validate_on_submit():
        tenant = db.session.get(Tenant, form.tenant_id.data)

        if not tenant or tenant.status != "active":
            flash("Tenant tidak ditemukan atau tidak aktif.", "danger")
            return redirect(url_for("users.create"))

        email = form.email.data.strip().lower()

        user = db.session.execute(
            select(User).where(User.email == email)
        ).scalar_one_or_none()

        if user and user.platform_role == "superadmin":
            flash("Email tersebut digunakan oleh Superadmin.", "danger")
            return redirect(url_for("users.create"))

        if user:
            existing_membership = db.session.execute(
                select(TenantMembership).where(
                    TenantMembership.user_id == user.id,
                    TenantMembership.tenant_id == tenant.id
                )
            ).scalar_one_or_none()

            if existing_membership:
                flash("Pengguna sudah terdaftar pada tenant ini.", "danger")
                return redirect(url_for("users.create"))

        else:
            if not form.password.data:
                flash("Password wajib diisi untuk pengguna baru.", "danger")
                return redirect(url_for(
                    "users.create",
                    tenant_id=tenant.id
                ))

            user = User(
                name=form.name.data.strip(),
                email=email,
                platform_role="user",
                status="active"
            )
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.flush()

        membership = TenantMembership(
            user_id=user.id,
            tenant_id=tenant.id,
            role=form.role.data,
            status="active"
        )

        db.session.add(membership)
        db.session.flush()

        selected_store_ids = set(form.store_ids.data or [])
        available_store_ids = {store.id for store in stores}

        if not selected_store_ids or not selected_store_ids.issubset(available_store_ids):
            db.session.rollback()
            flash("Pilihan cabang tidak valid.", "danger")
            return redirect(url_for(
                "users.create",
                tenant_id=tenant.id
            ))

        for store_id in selected_store_ids:
            db.session.add(
                StoreUserAccess(
                    membership_id=membership.id,
                    store_id=store_id
                )
            )

        db.session.commit()

        flash("Pengguna berhasil ditambahkan.", "success")
        return redirect(url_for("users.index"))

    return render_template(
        "users/create.html",
        form=form,
        tenants=tenants,
        stores=stores
    )


@users_bp.route("/<int:membership_id>")
@superadmin_required
def detail(membership_id):
    membership = db.get_or_404(
        TenantMembership,
        membership_id
    )

    return render_template(
        "users/detail.html",
        membership=membership
    )


@users_bp.route("/<int:membership_id>/edit", methods=["GET", "POST"])
@superadmin_required
def edit(membership_id):
    membership = db.get_or_404(
        TenantMembership,
        membership_id
    )

    form = UserEditForm(obj=membership)
    form.name.data = membership.user.name
    form.email.data = membership.user.email

    stores = load_stores(
        membership.tenant_id,
        active_only=False
    )
    form.store_ids.choices = [
        (store.id, store.store_name)
        for store in stores
    ]

    if request.method == "GET":
        form.store_ids.data = [
            access.store_id
            for access in membership.store_access
            if access.store.status == "active"
        ]

    if form.validate_on_submit():
        email = form.email.data.strip().lower()

        existing_user = db.session.execute(
            select(User).where(
                User.email == email,
                User.id != membership.user_id
            )
        ).scalar_one_or_none()

        if existing_user:
            flash("Email sudah digunakan akun lain.", "danger")
            return render_template(
                "users/edit.html",
                form=form,
                membership=membership
            )

        membership.user.name = form.name.data.strip()
        membership.user.email = email
        membership.role = form.role.data
        membership.status = form.status.data

        selected_store_ids = set(form.store_ids.data)

        valid_store_ids = {
            store.id for store in stores
        }

        if not selected_store_ids.issubset(valid_store_ids):
            flash("Pilihan cabang tidak valid.", "danger")
            return render_template(
                "users/edit.html",
                form=form,
                membership=membership
            )

        for access in list(membership.store_access):
            db.session.delete(access)

        for store_id in selected_store_ids:
            db.session.add(
                StoreUserAccess(
                    store_id=store_id,
                    membership_id=membership.id
                )
            )

        try:
            db.session.commit()
            flash("Data pengguna berhasil diperbarui.", "success")
            return redirect(
                url_for("users.detail", membership_id=membership.id)
            )

        except Exception:
            db.session.rollback()
            flash("Gagal memperbarui data pengguna.", "danger")

    return render_template(
        "users/edit.html",
        form=form,
        membership=membership
    )


@users_bp.route("/<int:membership_id>/toggle-status", methods=["POST"])
@superadmin_required
def toggle_status(membership_id):
    membership = db.get_or_404(
        TenantMembership,
        membership_id
    )

    membership.status = (
        "inactive"
        if membership.status == "active"
        else "active"
    )

    try:
        db.session.commit()
        flash("Status keanggotaan berhasil diperbarui.", "success")

    except Exception:
        db.session.rollback()
        flash("Gagal memperbarui status pengguna.", "danger")

    return redirect(
        url_for("users.detail", membership_id=membership.id)
    )
