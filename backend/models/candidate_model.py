from backend.database.db import db
from datetime import datetime
from sqlalchemy.orm import relationship

class Candidate(db.Model):
    __tablename__ = "candidates"
    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey("job_postings.id"), nullable=False)
    name = db.Column(db.String(300), nullable=True)
    email = db.Column(db.String(300), nullable=False)
    resume_path = db.Column(db.String(500), nullable=False)
    match_score = db.Column(db.Float, nullable=True)
    fit = db.Column(db.String(50), nullable=True)  # 'Yes'/'No'
    status = db.Column(db.String(100), nullable=True)  # e.g. "Shortlisted Round 1", "Rejected", "Hired"
    current_round = db.Column(db.Integer, nullable=True)
    description = db.Column(db.Text, nullable=True)  # AI-generated candidate description
    interview_questions = db.Column(db.Text, nullable=True)  # JSON string of questions per round
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    total_rounds = db.Column(db.Integer, nullable=True)  # Total number of interview rounds for this candidate
