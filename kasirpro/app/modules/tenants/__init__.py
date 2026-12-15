
from flask import Blueprint

tenants_bp = Blueprint(
    "tenants",
    __name__,
    url_prefix="/superadmin/tenants"
)

from app.modules.tenants import routes
