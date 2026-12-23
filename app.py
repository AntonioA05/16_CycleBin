import os
from flask import Flask
from estensioni import db, login_manager


def create_app(config_test=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "solo-sviluppo")
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///cyclebin.db"
    app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # foto max 10 MB
    app.config["CARTELLA_FOTO"] = os.path.join(app.static_folder, "uploads")
    app.config["USA_IA_FINTA"] = os.environ.get("USA_IA_FINTA") == "1"
    app.config["GEMINI_API_KEY"] = os.environ.get("GEMINI_API_KEY")
    app.config["GEMINI_MODELLO"] = os.environ.get("GEMINI_MODELLO")

    if config_test:
        app.config.update(config_test)  # sempre prima di init_app

    db.init_app(app)
    login_manager.init_app(app)

    # Registra i modelli in SQLAlchemy
    import models  # noqa: F401

    # Registra le parti (Blueprint)
    from parti.principale import principale
    from parti.account import account
    from parti.gioco import gioco

    app.register_blueprint(principale)
    app.register_blueprint(account)
    app.register_blueprint(gioco)
    
    # Registra i comandi da terminale
    from comandi import crea_db
    app.cli.add_command(crea_db)

    return app