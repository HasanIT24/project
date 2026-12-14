from app.extensions import db


class Store(db.Model):
    __tablename__ = "stores"

    id = db.Column(db.BigInteger, primary_key=True)

    tenant_id = db.Column(
        db.BigInteger,
        db.ForeignKey("tenants.id"),
        nullable=False
    )

    store_name = db.Column(
        db.String(150),
        nullable=False
    )

    address = db.Column(db.Text)

    phone = db.Column(db.String(30))

    status = db.Column(
        db.String(20),
        default="active",
        nullable=False
    )

    tenant = db.relationship(
        "Tenant",
        back_populates="stores"
    )

    user_access = db.relationship(
        "StoreUserAccess",
        back_populates="store",
        cascade="all, delete-orphan"
    )


class StoreUserAccess(db.Model):
    __tablename__ = "store_user_access"

    id = db.Column(db.BigInteger, primary_key=True)

    store_id = db.Column(
        db.BigInteger,
        db.ForeignKey("stores.id"),
        nullable=False
    )

    membership_id = db.Column(
        db.BigInteger,
        db.ForeignKey("tenant_memberships.id"),
        nullable=False
    )

    store = db.relationship(
        "Store",
        back_populates="user_access"
    )

    membership = db.relationship(
        "TenantMembership",
        back_populates="store_access"
    )

    __table_args__ = (
        db.UniqueConstraint(
            "store_id",
            "membership_id",
            name="uq_store_membership"
        ),
    )