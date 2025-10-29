# main.py
from flask import Flask
from flask_cors import CORS
from pathlib import Path
import os, sys

# Fix import paths (if your project structure requires this)
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# import config module (should be at project root)
import config

from backend.database.db import db

def create_app():
    app = Flask(__name__, static_folder=None)
    # Load config from config.py (and allow env overrides)
    app.config.from_object("config")

    # CORS - allow your frontend origin(s)
    CORS(app, origins=["http://localhost:3000"])

    # Ensure DB config is present
    # If older code used DB_PATH, allow backward compatibility
    if "DB_PATH" in dir(config) and not app.config.get("SQLALCHEMY_DATABASE_URI"):
        app.config["SQLALCHEMY_DATABASE_URI"] = config.DB_PATH

    app.config.setdefault('SQLALCHEMY_TRACK_MODIFICATIONS', False)

    # Make sure folders exist
    upload_folder = app.config.get("UPLOAD_FOLDER", os.path.join(os.getcwd(), "uploads"))
    Path(upload_folder).mkdir(parents=True, exist_ok=True)
    Path("backend/data").mkdir(parents=True, exist_ok=True)

    # Initialize database with app
    db.init_app(app)

    # Register routes (import inside function to ensure app config exists)
    try:
        from backend.routes.upload_routes import upload_bp
        from backend.routes.analyze_routes import analyze_bp
        from backend.routes.hr_routes import hr_bp
        from backend.routes.candidate_routes import candidate_bp
    except Exception as e:
        # If imports fail, log and re-raise for visibility
        print("Failed to import one or more blueprints:", e)
        raise

    # Register blueprints (single registration per blueprint)
    app.register_blueprint(upload_bp, url_prefix='/api')
    app.register_blueprint(analyze_bp, url_prefix='/api')
    app.register_blueprint(hr_bp, url_prefix='/api')
    app.register_blueprint(candidate_bp, url_prefix='/api')

    @app.route('/')
    def home():
        return {"message": "Flask backend running successfully"}

    return app


if __name__ == "__main__":
    app = create_app()

    # Create DB tables once (dev-only; use migrations in production)
    with app.app_context():
        db.create_all()
        print("✅ Database tables created successfully.")

    app.run(debug=True, port=5000)
