from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bootstrap import Bootstrap
from flask_migrate import Migrate
from .config import Config
from dotenv import load_dotenv


db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
login_manager.login_view = "auth.login"


def create_app():
    load_dotenv()
    app = Flask(__name__)
    app.config.from_object(Config)

    Bootstrap(app)
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    from .models import User  # noqa: F401

    from .auth.routes import auth_bp
    from .admin.routes import admin_bp
    from .admin.import_routes import import_bp
    from .main.routes import main_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(import_bp)
    app.register_blueprint(main_bp)

    return app


