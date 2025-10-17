import os

# ---------------------------------------------------
# Base Directories
# ---------------------------------------------------
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATA_DIR = os.path.join(BASE_DIR, "backend", "data")
UPLOAD_DIR = os.path.join(BASE_DIR, "backend", "uploads")

# Ensure folders exist
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ---------------------------------------------------
# Database Configuration
# ---------------------------------------------------
# SQLite database file inside backend/data/
DB_FILE = "hr_manager.db"
DB_PATH = os.getenv("DB_PATH", f"sqlite:///{os.path.join(DATA_DIR, DB_FILE)}")

# ---------------------------------------------------
# Upload Configuration
# ---------------------------------------------------
UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", UPLOAD_DIR)
ALLOWED_EXTENSIONS = {"pdf"}

# ---------------------------------------------------
# Gmail SMTP Configuration
# (Prefer setting these as environment variables)
# ---------------------------------------------------
GMAIL_USER = os.getenv("GMAIL_USER", "your_email@gmail.com")
GMAIL_PASS = os.getenv("GMAIL_PASS", "your_app_password")

# ---------------------------------------------------
# Application Behavior
# ---------------------------------------------------
AUTO_SEND_ON_SHORTLIST = True  # Send email immediately when auto-shortlisted
