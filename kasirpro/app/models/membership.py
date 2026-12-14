from app.extensions import db


class TenantMembership(db.Model):
    __tablename__ = "tenant_memberships"

    id = db.Column(db.BigInteger, primary_key=True)

    tenant_id = db.Column(
        db.BigInteger,
        db.ForeignKey("tenants.id"),
        nullable=False
    )

    user_id = db.Column(
        db.BigInteger,
        db.ForeignKey("users.id"),
        nullable=False
    )

    role = db.Column(
        db.String(30),
        nullable=False
    )

    status = db.Column(
        db.String(20),
        default="active",
        nullable=False
    )

    tenant = db.relationship(
        "Tenant",
        back_populates="memberships"
    )

    user = db.relationship(
        "User",
        back_populates="memberships"
    )

    store_access = db.relationship(
        "StoreUserAccess",
        back_populates="membership",
        cascade="all, delete-orphan"
    )

    __table_args__ = (
        db.UniqueConstraint(
            "tenant_id",
            "user_id",
            name="uq_tenant_user"
        ),
    )