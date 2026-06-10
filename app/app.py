"""Flask application entrypoint."""

from dotenv import load_dotenv
from flask import Flask, render_template

from app.api import register_blueprints
from app.config import Config


def create_app() -> Flask:
    load_dotenv()

    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(Config)

    register_blueprints(app)

    @app.get("/")
    def index():
        return render_template("index.html")

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host=Config.HOST, port=Config.PORT, debug=Config.DEBUG)
