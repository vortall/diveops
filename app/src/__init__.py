from flask import Flask

from .models import db
from .routes import bp
from .config import load_config

def create_app():
    app = Flask(__name__)
    app.config.update(load_config())

    db.init_app(app)
    app.register_blueprint(bp)

    with app.app_context():
        db.create_all()
    
    return app