from flask import Flask, redirect, url_for
from app.config import Config
from app.extensions import db, migrate, login_manager, csrf
from app.modules.tenants import tenants_bp
from app.modules.stores import stores_bp
from app.modules.users import users_bp

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)

    from app import models
    from app.modules.auth import auth_bp
    from app.modules.superadmin import superadmin_bp
    app.register_blueprint(tenants_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(superadmin_bp)
    app.register_blueprint(stores_bp)
    app.register_blueprint(users_bp)

    @app.route("/")
    def index():
        return redirect(url_for("auth.login"))

    return app