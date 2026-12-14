from flask import Flask

from app.config import Config
from app.extensions import (
    db,
    migrate,
    login_manager,
    csrf
)


def create_app(config_class=Config):

    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)

    # Import models
    from app import models

    # Register blueprints
    from app.modules.auth import auth_bp
    from app.modules.superadmin import superadmin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(superadmin_bp)

    return app