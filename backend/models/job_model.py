from backend.database.db import db
from datetime import datetime
from sqlalchemy.orm import relationship


class JobPosting(db.Model):
    __tablename__ = "job_postings"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(300), nullable=False)
    description = db.Column(db.Text, nullable=False)
    jd_text = db.Column(db.Text, nullable=True)  # store JD text for quick access
    skills = db.Column(db.Text, nullable=True)   # store skills as comma-separated string
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    jd_path = db.Column(db.String(500), nullable=True) 
    
    # relationships
    interview_rounds = relationship("InterviewRound", backref="job", cascade="all, delete-orphan")
    candidates = relationship("Candidate", backref="job", cascade="all, delete-orphan")
