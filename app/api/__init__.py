from flask import Flask

from .converter_routes import converter_bp
from .zotero_routes import zotero_bp


def register_blueprints(app: Flask) -> None:
    app.register_blueprint(zotero_bp)
    app.register_blueprint(converter_bp)

