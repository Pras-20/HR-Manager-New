from backend.database.db import db
from datetime import datetime
from sqlalchemy.orm import relationship

class InterviewRound(db.Model):
    __tablename__ = "interview_rounds"
    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey("job_postings.id"), nullable=False)
    round_number = db.Column(db.Integer, nullable=False)
    round_type = db.Column(db.String(200), nullable=True)
    scheduled_time = db.Column(db.String(100), nullable=True)  # ISO string
    meeting_link = db.Column(db.String(500), nullable=True)
    questions = db.Column(db.Text, nullable=True)  # JSON string of questions
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
