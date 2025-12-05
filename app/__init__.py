from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS

db = SQLAlchemy()
migrate = Migrate()

def create_app():
    app = Flask(__name__)

    # Config
    app.config.from_object("app.config.Config")

    # Extensions
    db.init_app(app)
    migrate.init_app(app, db)
    CORS(app)

    # Register blueprints
    from .routes.checkout import checkout_bp
    from .routes.mpesa import mpesa_bp
    from .routes.card import card_bp
    from .routes.mpesa_test import mpesa_test_bp   # <-- FIXED

    app.register_blueprint(checkout_bp, url_prefix="/checkout")
    app.register_blueprint(mpesa_bp, url_prefix="/mpesa")
    app.register_blueprint(card_bp, url_prefix="/card")
    app.register_blueprint(mpesa_test_bp, url_prefix="/mpesa")

    return app