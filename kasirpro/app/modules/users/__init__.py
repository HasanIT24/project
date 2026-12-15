
from flask import Blueprint

users_bp = Blueprint(
    "users",
    __name__,
    url_prefix="/superadmin/users"
)

from app.modules.users import routes
