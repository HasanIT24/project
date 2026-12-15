
from functools import wraps

from flask import session, abort
from flask_login import current_user, login_required

from app.extensions import db
from app.models import Tenant, Store, TenantMembership, StoreUserAccess


def get_current_membership():
    if not current_user.is_authenticated:
        return None

    tenant_id = session.get("tenant_id")

    if not tenant_id:
        return None

    return db.session.execute(
        db.select(TenantMembership).join(Tenant).where(
            TenantMembership.user_id == current_user.id,
            TenantMembership.tenant_id == tenant_id,
            TenantMembership.status == "active",
            Tenant.status == "active"
        )
    ).scalar_one_or_none()


def get_current_store():
    membership = get_current_membership()
    store_id = session.get("store_id")

    if not membership or not store_id:
        return None

    access = db.session.execute(
        db.select(StoreUserAccess)
        .join(Store)
        .where(
            StoreUserAccess.membership_id == membership.id,
            StoreUserAccess.store_id == store_id,
            Store.tenant_id == membership.tenant_id,
            Store.status == "active"
        )
    ).scalar_one_or_none()

    return access.store if access else None


def tenant_required(view):
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if current_user.platform_role == "superadmin":
            return view(*args, **kwargs)

        if not get_current_membership():
            session.pop("tenant_id", None)
            session.pop("store_id", None)
            abort(403)

        return view(*args, **kwargs)

    return wrapped


def store_required(view):
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if current_user.platform_role == "superadmin":
            return view(*args, **kwargs)

        if not get_current_membership() or not get_current_store():
            abort(403)

        return view(*args, **kwargs)

    return wrapped


def roles_required(*roles):
    def decorator(view):
        @wraps(view)
        @tenant_required
        def wrapped(*args, **kwargs):
            if current_user.platform_role == "superadmin":
                return view(*args, **kwargs)

            membership = get_current_membership()

            if not membership or membership.role not in roles:
                abort(403)

            return view(*args, **kwargs)

        return wrapped

    return decorator
