from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from .config import Config

db = SQLAlchemy()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    CORS(app)
    db.init_app(app)

    from app.api.routes import bp as api_blueprint
    app.register_blueprint(api_blueprint, url_prefix='/api')

    from app import models

    @app.route('/health')
    def health_check():
        return "OK", 200

    return app