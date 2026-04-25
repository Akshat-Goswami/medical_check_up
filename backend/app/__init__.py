from flask import Flask, render_template
from .extensions import db, bcrypt, jwt

def create_app():
    app = Flask(__name__)

    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
    app.config["JWT_SECRET_KEY"] = "supersecret"

    db.init_app(app)
    bcrypt.init_app(app)
    jwt.init_app(app)

    # ROUTE
    @app.route("/")
    def home():
        return render_template("medisense_ai_app.html")

    return app  