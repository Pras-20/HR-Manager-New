from flask import Flask
from flask_cors import CORS
from pathlib import Path
import os, sys


# Fix import paths
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from config import DB_PATH, UPLOAD_FOLDER
from backend.database.db import db


def create_app():
    app = Flask(__name__)
    CORS(app, origins=["http://localhost:3000"])
    app.config['SQLALCHEMY_DATABASE_URI'] = DB_PATH
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

    # Make sure folders exist
    Path(UPLOAD_FOLDER).mkdir(parents=True, exist_ok=True)
    Path("backend/data").mkdir(parents=True, exist_ok=True)

    # Initialize database with app
    db.init_app(app)

    # Register routes
    from backend.routes.upload_routes import upload_bp
    from backend.routes.analyze_routes import analyze_bp
    from backend.routes.hr_routes import hr_bp

    app.register_blueprint(upload_bp, url_prefix='/api')
    app.register_blueprint(analyze_bp, url_prefix='/api')
    app.register_blueprint(hr_bp, url_prefix='/api')

    @app.route('/')
    def home():
        return {"message": "Flask backend running successfully"}

    return app


if __name__ == "__main__":
    app = create_app()

    # ✅ Push the app context manually before db.create_all()
    ctx = app.app_context()
    ctx.push()
    db.create_all()

    print("✅ Database tables created successfully.")
    app.run(debug=True, port=5000)
