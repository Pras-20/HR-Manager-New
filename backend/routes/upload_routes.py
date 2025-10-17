from flask import Blueprint, request, jsonify, current_app
import os
from werkzeug.utils import secure_filename
from config import UPLOAD_FOLDER, ALLOWED_EXTENSIONS, AUTO_SEND_ON_SHORTLIST
from automation.resume_parser import extract_text
from automation.match_scorer import compute_similarity
from automation.question_generator import generate_candidate_description
from backend.services.candidate_service import create_candidate
from backend.services.job_service import get_first_round
from backend.services.email_service import send_email, selection_template
from backend.database.db import db
from backend.models.job_model import JobPosting
from backend.models.candidate_model import Candidate
import re
import json
from flask import send_from_directory
jd_path = os.path.join(UPLOAD_FOLDER, "default_jd.txt")

upload_bp = Blueprint("upload", __name__)

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@upload_bp.route("/upload_resume", methods=["POST"])
def upload_resume():
    name = request.form.get("name")
    email = request.form.get("email")
    job_id = request.form.get("job_id")
    file = request.files.get("file")

    if not all([name, email, job_id, file]):
        return jsonify({"error": "Missing required fields"}), 400

    if file.content_type != "application/pdf":
        return jsonify({"error": "Only PDF files are allowed"}), 400

    filename = secure_filename(file.filename)
    save_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(save_path)
    job = JobPosting.query.get(job_id)
    job.jd_path = save_path
    if job: 
        db.session.commit()
        
    candidate = Candidate(
        name=name,
        email=email,
        job_id=int(job_id),
        resume_path=filename,
        status="Applied",
        match_score=0
    )

    db.session.add(candidate)
    db.session.commit()

    # return jsonify({"message": "Resume uploaded successfully", "candidate_id": candidate.id}), 200

    analysis_result = {}
    jd_path = job.jd_path  # make sure JobPosting has jd_path stored
    if jd_path and os.path.exists(jd_path):
        try:
            resume_text = extract_text(save_path)
            with open(jd_path, "r", encoding="utf-8", errors="ignore") as f:
                jd_text = f.read()

            fit, confidence = compute_similarity(resume_text, jd_text)
            candidate_description = generate_candidate_description(resume_text)

            candidate.fit = fit
            candidate.description = candidate_description
            candidate.match_score = confidence
            db.session.commit()

            analysis_result = {
                "fit": fit,
                "confidence": confidence,
                "description": candidate_description,
            }
        except Exception as e:
            print("Error during automatic analysis:", e)

    return jsonify({
        "message": "Resume uploaded and analyzed successfully",
        "candidate_id": candidate.id,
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
        },
        "analysis": analysis_result
    }), 200

@upload_bp.route('/upload_jd_file', methods=["POST"])
def upload_jd_file():
    """
    Uploads a JD file and returns path. (Optional - prefer creating job via hr routes)
    """
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    file = request.files["file"]
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        save_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(save_path)
        return jsonify({"message": "JD uploaded", "path": save_path}), 200
    return jsonify({"error": "Invalid file type"}), 400



@upload_bp.route("/download/<path:filename>", methods=["GET"])
def download_resume(filename):
    try:
        return send_from_directory(UPLOAD_FOLDER, filename, as_attachment=True)
    except Exception as e:
        return jsonify({"error": str(e)}), 404