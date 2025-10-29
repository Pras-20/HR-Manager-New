# backend/routes/candidate_routes.py
from flask import Blueprint, request, jsonify, current_app
from backend.database.db import db
from backend.models.candidate_model import Candidate
from backend.models.job_model import JobPosting
from backend.models.interview_model import InterviewRound
import os, json

candidate_bp = Blueprint("candidates", __name__)

@candidate_bp.route("/candidates", methods=["GET"])
def get_all_candidates():
    candidates = Candidate.query.all()
    result = []
    for c in candidates:
        # Parse interview_questions from JSON string to array
        interview_questions = []
        try:
            if c.interview_questions:
                parsed = json.loads(c.interview_questions)
                if isinstance(parsed, list):
                    interview_questions = parsed
        except Exception as e:
            current_app.logger.error(f"Error parsing interview_questions: {e}")
            interview_questions = []
        
        print(interview_questions)
        
        result.append({
            "id": c.id,
            "name": c.name,
            "email": c.email,
            "job_id": c.job_id,
            "status": c.status,
            "current_round": c.current_round,
            "match_score": c.match_score,
            "resume_path": c.resume_path,
            "description": c.description,
            "interview_questions": interview_questions,  # ← Now it's an array!
            "fit": c.fit,
            "total_rounds": c.total_rounds,
        })
    return jsonify({"candidates": result}), 200


@candidate_bp.route("/candidates/<int:candidate_id>", methods=["GET"])
def get_candidate_details(candidate_id):
    """Get detailed information about a specific candidate"""
    candidate = Candidate.query.get(candidate_id)
    if not candidate:
        return jsonify({"error": "Candidate not found"}), 404
    
    # ADD DEBUG LOGGING
    print(f"\n{'='*60}")
    print(f"🔍 Fetching candidate ID: {candidate_id}")
    print(f"📝 Raw interview_questions from DB: {repr(candidate.interview_questions)}")
    print(f"📝 Type: {type(candidate.interview_questions)}")
    print(f"📝 Is None: {candidate.interview_questions is None}")
    print(f"📝 Is empty string: {candidate.interview_questions == ''}")
    if candidate.interview_questions:
        print(f"📝 Length: {len(candidate.interview_questions)}")
        print(f"📝 First 200 chars: {candidate.interview_questions[:200]}")
    print(f"{'='*60}\n")
    
    # Parse interview_questions - always stored as array, never changes
    interview_questions = []
    try:
        if candidate.interview_questions:
            print(f"🔄 Attempting to parse JSON...")
            parsed = json.loads(candidate.interview_questions)
            print(f"✅ Parsed result: {parsed}")
            print(f"✅ Parsed type: {type(parsed)}")
            if isinstance(parsed, list):
                interview_questions = parsed
                print(f"✅ Set interview_questions to: {interview_questions}")
            else:
                print(f"⚠️ Unexpected format: {type(parsed)}")
                current_app.logger.warning(f"Unexpected interview_questions format for candidate {candidate_id}: {type(parsed)}")
    except Exception as e:
        print(f"❌ Parsing error: {e}")
        import traceback
        traceback.print_exc()
        current_app.logger.error(f"Error parsing interview_questions for candidate {candidate_id}: {e}")
        interview_questions = []
    
    print(f"🎯 Final interview_questions being returned: {interview_questions}")
    print(f"{'='*60}\n")
    
    return jsonify({
        "candidate": {
            "id": candidate.id,
            "name": candidate.name,
            "email": candidate.email,
            "job_id": candidate.job_id,
            "status": candidate.status,
            "current_round": candidate.current_round,
            "match_score": candidate.match_score,
            "resume_path": candidate.resume_path,
            "description": candidate.description,
            "fit": candidate.fit,
            "total_rounds": candidate.total_rounds,
            "interview_questions": interview_questions  # Same questions for all rounds
        }
    }), 200


@candidate_bp.route("/rounds/<int:job_id>", methods=["GET"])
def get_rounds_for_job(job_id):
    rounds = InterviewRound.query.filter_by(job_id=job_id).order_by(InterviewRound.round_number).all()
    resp = []
    for r in rounds:
        try:
            q = json.loads(r.questions) if r.questions else []
        except Exception:
            q = []
        resp.append({
            "id": r.id,
            "job_id": r.job_id,
            "round_number": r.round_number,
            "round_type": r.round_type,
            "scheduled_time": r.scheduled_time,
            "meeting_link": r.meeting_link,
            "questions": q
        })
    return jsonify({"rounds": resp}), 200


@candidate_bp.route("/update_candidate/<int:candidate_id>", methods=["POST"])
def update_candidate(candidate_id):
    """
    Update candidate status when advancing rounds, rejecting, or hiring.
    Questions and description remain unchanged - they were generated once during upload.
    """
    data = request.get_json() or {}
    action = data.get("action")
    next_round = data.get("next_round")

    candidate = Candidate.query.get(candidate_id)
    if not candidate:
        return jsonify({"error": "Candidate not found"}), 404

    job = JobPosting.query.get(candidate.job_id)

    if action == "select":
        # Advance to next round - questions and description stay the same
        new_round = next_round if next_round is not None else (candidate.current_round or 0) + 1
        candidate.current_round = new_round

        # Update candidate status - NO question generation
        if candidate.total_rounds and candidate.current_round > candidate.total_rounds:
            candidate.status = "Hired"
        else:
            candidate.status = f"In Round {candidate.current_round}"

    elif action == "reject":
        candidate.status = "Rejected"

    elif action == "hire":
        candidate.status = "Hired"

    else:
        return jsonify({"error": "Invalid action"}), 400

    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        current_app.logger.error("DB commit failed: %s", e)
        return jsonify({"error": "Failed to update candidate"}), 500

    # Return existing questions (unchanged)
    response_questions = []
    try:
        if candidate.interview_questions:
            parsed = json.loads(candidate.interview_questions)
            if isinstance(parsed, list):
                response_questions = parsed
    except:
        response_questions = []

    return jsonify({
        "message": f"Candidate {action} processed",
        "candidate": {
            "id": candidate.id,
            "status": candidate.status,
            "current_round": candidate.current_round,
            "interview_questions": response_questions  # Same questions always
        }
    }), 200


@candidate_bp.route("/candidates/<int:candidate_id>/set_rounds", methods=["POST"])
def set_rounds_for_candidate(candidate_id):
    data = request.get_json() or {}
    total_rounds = data.get("total_rounds")
    if total_rounds is None:
        return jsonify({"error": "total_rounds required"}), 400
    candidate = Candidate.query.get(candidate_id)
    if not candidate:
        return jsonify({"error": "Candidate not found"}), 404
    try:
        candidate.total_rounds = int(total_rounds)
        db.session.commit()
        return jsonify({
            "message": "Total rounds set",
            "candidate_id": candidate.id,
            "total_rounds": candidate.total_rounds
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Failed to set rounds", "details": str(e)}), 500