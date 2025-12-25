from flask import Flask
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from .config import config

db = SQLAlchemy()

def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Initialize extensions
    CORS(app)
    db.init_app(app)

    # Register Blueprints
    from .api import api_bp
    app.register_blueprint(api_bp, url_prefix='/api/v1')

    # Ensure upload directory exists
    import os
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    @app.route('/health')
    def health_check():
        return {"status": "ok", "service": "Bus Parking System API"}

    return app
