from flask import Flask, redirect, url_for
from dotenv import load_dotenv
from .config import Config
from .extensions import csrf, db, login_manager


def create_app(config_object=Config):
    load_dotenv()
    app = Flask(__name__)
    app.config.from_object(config_object)

    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"

    from .auth import auth_bp
    from .playlists import playlists_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(playlists_bp)

    @app.route("/")
    def home():
        return redirect(url_for("playlists.index"))

    @app.cli.command("init-db")
    def init_db():
        db.create_all()
        print("Initialized database.")

    return app
