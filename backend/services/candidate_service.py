from backend.models.candidate_model import Candidate
from backend.database.db import db
from flask import jsonify 

def create_candidate(job_id, name, email, resume_path, match_score=None, fit=None, 
                     status=None, current_round=None, description=None, 
                     interview_questions=None, total_rounds=None):
    """
    Create a new candidate with all fields.
    
    Args:
        description: AI-generated candidate description (persists forever)
        interview_questions: JSON string of questions (persists forever, never regenerated)
        total_rounds: Total number of interview rounds
    """
    c = Candidate(
        job_id=job_id,
        name=name,
        email=email,
        resume_path=resume_path,
        match_score=match_score,
        fit=fit,
        status=status,
        current_round=current_round,
        description=description,
        interview_questions=interview_questions,
        total_rounds=total_rounds
    )
    db.session.add(c)
    db.session.commit()
    return c

def update_candidate_status(candidate_id, status, current_round=None):
    """
    Update candidate status and optionally current round.
    Description and questions remain unchanged.
    """
    c = Candidate.query.get(candidate_id)
    if not c:
        return None
    c.status = status
    if current_round is not None:
        c.current_round = current_round
    db.session.commit()
    return c

def get_candidate_obj(candidate_id):
    return Candidate.query.get(candidate_id)

def delete_candidate(candidate_id):
    c = Candidate.query.get(candidate_id)
    if not c:
        return False
    db.session.delete(c)
    db.session.commit()
    return True