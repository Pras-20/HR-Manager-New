from backend.models.candidate_model import Candidate
from backend.database.db import db
from flask import jsonify 

def create_candidate(job_id, name, email, resume_path, match_score=None, fit=None, status=None, current_round=None, description=None):
    c = Candidate(
        job_id=job_id,
        name=name,
        email=email,
        resume_path=resume_path,
        match_score=match_score,
        fit=fit,
        status=status,
        current_round=current_round,
        description=description  # Store AI-generated description
    )
    db.session.add(c)
    db.session.commit()
    return c

def update_candidate_status(candidate_id, status, current_round=None):
    c = Candidate.query.get(candidate_id)
    if not c:
        return None
    c.status = status
    if current_round is not None:
        c.current_round = current_round
    db.session.commit()
    return c

# def get_candidate(candidate_id):
#     candidate = Candidate.query.get(candidate_id)
#     if not candidate:
#         return jsonify({"error": "Candidate not found"}), 404

#     return jsonify({"candidate": {
#         "id": candidate.id,
#         "name": candidate.name,
#         "email": candidate.email,
#         "job_id": candidate.job_id,
#         "status": candidate.status,
#         "current_round": candidate.current_round,
#         "match_score": candidate.match_score,
#         "resume_path": candidate.resume_path,
#         "description": candidate.description,
#         "fit": candidate.fit,
#         "total_rounds": candidate.total_rounds
#     }}), 200

def get_candidate_obj(candidate_id):
    return Candidate.query.get(candidate_id)

def delete_candidate(candidate_id):
    c = Candidate.query.get(candidate_id)
    if not c:
        return False
    db.session.delete(c)
    db.session.commit()
    return True
