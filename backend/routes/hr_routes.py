from flask import Blueprint, request, jsonify
from backend.services.job_service import create_job, add_rounds, get_first_round, update_or_create_job, set_candidate_rounds as set_rounds_service
from backend.services.candidate_service import update_candidate_status, get_candidate_obj, delete_candidate
# from backend.services.email_service import send_email, selection_template, rejection_template, hired_template
from backend.models.job_model import JobPosting
from backend.models.candidate_model import Candidate
from backend.models.interview_model import InterviewRound
from backend.database.db import db
import json

hr_bp = Blueprint("hr", __name__)

@hr_bp.route("/jobs", methods=["GET"])
def get_jobs():
    """
    Returns all job postings with their details
    """
    jobs = JobPosting.query.all()
    jobs_data = []
    for job in jobs:
        jobs_data.append({
            "id": job.id,
            "title": job.title,
            "description": job.description,
            "jd_text": job.jd_text,
            "skills": job.skills,
            "created_at": job.created_at.isoformat() if job.created_at else None
        })
    return jsonify({"jobs": jobs_data}), 200

@hr_bp.route("/jobs/<int:job_id>", methods=["GET"])
def get_job(job_id):
    """
    Returns a specific job posting by ID
    """
    job = JobPosting.query.get(job_id)
    if not job:
        return jsonify({"error": "job not found"}), 404
    
    return jsonify({
        "id": job.id,
        "title": job.title,
        "description": job.description,
        "jd_text": job.jd_text,
        "skills": job.skills,
        "created_at": job.created_at.isoformat() if job.created_at else None
    }), 200

@hr_bp.route("/post_job", methods=["POST"])
def post_job():
    data = request.get_json() or {}
    title = data.get("title", "Job Position")
    description = data.get("description")
    jd_text = data.get("jd_text")
    skills = data.get("skills")

    if not description:
        return jsonify({"error": "description is required"}), 400

    try:
        job = update_or_create_job(title, description, jd_text=jd_text, skills=skills)
        return jsonify({"message": "job updated", "job_id": job.id}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@hr_bp.route("/set_rounds/<int:job_id>", methods=["POST"])
def set_rounds(job_id):
    """
    Body: { "rounds": [ {round_number, round_type, scheduled_time, meeting_link}, ... ] }
    """
    data = request.get_json() or {}
    rounds = data.get("rounds", [])
    if not rounds:
        return jsonify({"error": "rounds field required"}), 400
    add_rounds(job_id, rounds)
    return jsonify({"message": "rounds added"}), 200

@hr_bp.route("/rounds/<int:job_id>", methods=["GET"])
def get_rounds(job_id):
    """
    Returns all interview rounds for a specific job
    """
    rounds = InterviewRound.query.filter_by(job_id=job_id).all()
    rounds_data = []
    for r in rounds:
        round_data = {
            "id": r.id,
            "round_number": r.round_number,
            "round_type": r.round_type,
            "scheduled_time": r.scheduled_time,
            "meeting_link": r.meeting_link,
        }
        # Parse questions if stored as JSON
        if r.questions:
            try:
                round_data["questions"] = json.loads(r.questions)
            except:
                round_data["questions"] = []
        else:
            round_data["questions"] = []
        rounds_data.append(round_data)
    return jsonify({"rounds": rounds_data}), 200

@hr_bp.route("/rounds/<int:job_id>/<int:round_number>/questions", methods=["POST"])
def store_round_questions(job_id, round_number):
    """
    Body: { "questions": ["q1", "q2", ...] }
    Stores questions for a specific round
    """
    data = request.get_json() or {}
    questions = data.get("questions", [])
    
    round_obj = InterviewRound.query.filter_by(job_id=job_id, round_number=round_number).first()
    if not round_obj:
        return jsonify({"error": "Round not found"}), 404
    
    round_obj.questions = json.dumps(questions)
    db.session.commit()
    
    return jsonify({"message": "Questions stored for round"}), 200

@hr_bp.route("/candidates/<int:candidate_id>", methods=["GET"])
def get_candidate_route(candidate_id):
    candidate = get_candidate_obj(candidate_id)
    if not candidate:
        return jsonify({"error": "Candidate not found"}), 404
    print("something")
    # Parse interview_questions from JSON string to array
    interview_questions = []
    try:
        if candidate.interview_questions:
            parsed = json.loads(candidate.interview_questions)
            if isinstance(parsed, list):
                interview_questions = parsed
    except Exception as e:
        print(f"Error parsing interview_questions: {e}")
        interview_questions = []

    return jsonify({"candidate": {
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
        "interview_questions": interview_questions  # ← ADD THIS!
    }}), 200

@hr_bp.route("/candidates/<int:candidate_id>/set_rounds", methods=["POST"])
def set_candidate_rounds(candidate_id):
    """
    Body: { "total_rounds": <int 1-5> }
    Sets the total number of interview rounds for a candidate and auto-generates meeting times/links
    """
    
    data = request.get_json() or {}
    total_rounds = data.get("total_rounds")
    
    if not total_rounds or total_rounds < 1 or total_rounds > 5:
        return jsonify({"error": "total_rounds must be between 1 and 5"}), 400
    
    try:
        candidate = set_rounds_service(candidate_id, total_rounds)
        if not candidate:
            return jsonify({"error": "candidate not found"}), 404
        
        return jsonify({
            "message": f"Set {total_rounds} rounds for candidate",
            "candidate_id": candidate.id,
            "total_rounds": candidate.total_rounds,
            "current_round": candidate.current_round
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@hr_bp.route("/update_candidate/<int:candidate_id>", methods=["POST"])
def update_candidate(candidate_id):
    """
    Body: { "action": "select"|"reject"|"hire", "next_round": <int - optional> }
    """
    data = request.get_json() or {}
    action = data.get("action")
    next_round = data.get("next_round")

    candidate = get_candidate_obj(candidate_id)
    if not candidate:
        return jsonify({"error": "candidate not found"}), 404

    # get job and first round info
    job = JobPosting.query.get(candidate.job_id)

    if action == "select":
        # move to next_round and send email with meeting link if exists
        if not next_round:
            return jsonify({"error": "next_round required for select action"}), 400
        
        is_last_round = candidate.total_rounds and next_round >= candidate.total_rounds
        
        # update status
        if is_last_round:
            candidate = update_candidate_status(candidate_id, "Final Round", current_round=next_round)
        else:
            candidate = update_candidate_status(candidate_id, f"Shortlisted - Round {next_round}", current_round=next_round)
        
        # find that interview round
        ir = None
        for r in job.interview_rounds:
            if r.round_number == next_round:
                ir = r
                break
        if ir and ir.meeting_link:
            # body = selection_template(candidate.name or "Candidate", job.title, ir.round_number, ir.meeting_link, ir.scheduled_time, ir.round_type)
            # send_email(candidate.email, f"Selected for Round {ir.round_number} - {job.title}", body, candidate_id=candidate.id, log_type="Selection", round_number=ir.round_number)
            return jsonify({"message": "candidate selected for next round"}), 200

    elif action == "reject":
        delete_candidate(candidate_id)
        # send rejection email
        # body = rejection_template(candidate.name or "Candidate", job.title)
        # send_email(candidate.email, f"Application Status - {job.title}", body, candidate_id=candidate_id, log_type="Rejection")
        return jsonify({"message": "candidate rejected and emailed"}), 200

    elif action == "hire":
        candidate = update_candidate_status(candidate_id, "Hired", current_round=None)
        # body = hired_template(candidate.name or "Candidate", job.title)
        # send_email(candidate.email, f"Offer - {job.title}", body, candidate_id=candidate.id, log_type="Hire")
        return jsonify({"message": "candidate marked as hired and emailed"}), 200

    return jsonify({"error": "invalid action"}), 400
