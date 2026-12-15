
from flask import Blueprint

stores_bp = Blueprint(
    "stores",
    __name__,
    url_prefix="/superadmin/stores"
)

from app.modules.stores import routes
