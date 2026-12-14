from datetime import datetime, timezone

from app.extensions import db


class Tenant(db.Model):
    __tablename__ = "tenants"

    id = db.Column(db.BigInteger, primary_key=True)

    business_name = db.Column(
        db.String(150),
        nullable=False
    )

    slug = db.Column(
        db.String(180),
        unique=True,
        nullable=False
    )

    phone = db.Column(db.String(30))

    address = db.Column(db.Text)

    status = db.Column(
        db.String(20),
        default="active",
        nullable=False
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    memberships = db.relationship(
        "TenantMembership",
        back_populates="tenant",
        cascade="all, delete-orphan"
    )

    stores = db.relationship(
        "Store",
        back_populates="tenant"
    )