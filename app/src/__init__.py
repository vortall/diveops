import logging
import sys

from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException

from .config import load_config
from .models import db
from .routes import bp


def create_app(config: dict | None = None) -> Flask:
    """Application factory. Tests pass their own config, e.g. with SQLite."""
    logging.basicConfig(
        stream=sys.stdout,
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    app = Flask(__name__)
    app.config.update(load_config() if config is None else config)
    app.json.ensure_ascii = False

    db.init_app(app)
    app.register_blueprint(bp)

    @app.errorhandler(HTTPException)
    def handle_http_error(error: HTTPException):
        return jsonify(error=error.name), error.code

    return app
