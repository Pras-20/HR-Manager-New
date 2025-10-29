# config.py - template without SMTP (email disabled)
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Uploads
UPLOAD_FOLDER = os.environ.get("UPLOAD_FOLDER", os.path.join(BASE_DIR, "uploads"))
ALLOWED_EXTENSIONS = set(["pdf", "docx"])
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB upload cap

# Models (paths or HF ids)
DESCRIPTION_MODEL_PATH = os.environ.get("DESCRIPTION_MODEL_PATH", "./flan_t5_desc_finetuned")
QUESTION_MODEL_PATH = os.environ.get("QUESTION_MODEL_PATH", "./flan_t5_ques_finetuned_final")

# Match threshold
MATCH_THRESHOLD = float(os.environ.get("MATCH_THRESHOLD", 0.60))

# Auto email on shortlist - no longer used; keep False by default
AUTO_SEND_ON_SHORTLIST = False

# Database URL (example)
SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///app.db")
SQLALCHEMY_TRACK_MODIFICATIONS = False
