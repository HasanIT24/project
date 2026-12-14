from flask import Blueprint

superadmin_bp = Blueprint(
    "superadmin",
    __name__,
    url_prefix="/superadmin"
)

from app.modules.superadmin import routes