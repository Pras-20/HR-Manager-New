from flask import Blueprint, request, jsonify, current_app, send_from_directory
import os, time, uuid, json, traceback
from werkzeug.utils import secure_filename

from backend.database.db import db
from backend.models.job_model import JobPosting
from backend.models.candidate_model import Candidate

# --- AUTOMATION IMPORTS ---
from automation.resume_parser import extract_text
from automation.question_generator import (
    generate_candidate_description_from_text,
    generate_questions_from_text,
)
from automation.match_scorer import compute_similarity

upload_bp = Blueprint("upload", __name__)

# ======================================================
# -------------------- HELPERS -------------------------
# ======================================================
def allowed_file(filename):
    ALLOWED_EXTENSIONS = current_app.config.get("ALLOWED_EXTENSIONS", {"pdf", "docx"})
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def unique_filename(original_filename):
    filename = secure_filename(original_filename)
    name, ext = os.path.splitext(filename)
    unique = f"{int(time.time())}_{uuid.uuid4().hex[:8]}{ext}"
    return unique


# ======================================================
# -------------------- MAIN ROUTE ----------------------
# ======================================================
@upload_bp.route("/upload_resume", methods=["POST"])
def upload_resume():
    try:
        name = request.form.get("name")
        email = request.form.get("email")
        job_id = request.form.get("job_id")
        file = request.files.get("file")

        if not all([name, email, job_id, file]):
            return jsonify({"error": "Missing required fields"}), 400
        if not allowed_file(file.filename):
            return jsonify({"error": "Invalid file type. Only PDF/DOCX allowed"}), 400

        # Save file
        filename = unique_filename(file.filename)
        upload_folder = current_app.config.get("UPLOAD_FOLDER", "uploads")
        os.makedirs(upload_folder, exist_ok=True)
        save_path = os.path.join(upload_folder, filename)
        file.save(save_path)

        # =============================
        # 1️⃣ Extract resume text
        # =============================
        try:
            resume_text = extract_text(save_path)
        except Exception as e:
            current_app.logger.error("Resume extraction error: %s", e)
            resume_text = ""

        # =============================
        # 2️⃣ Get Job JD Text
        # =============================
        job = JobPosting.query.get(job_id)
        jd_text = None
        if job:
            if job.jd_text:
                jd_text = job.jd_text
            elif job.jd_path and os.path.exists(job.jd_path):
                try:
                    with open(job.jd_path, "r", encoding="utf-8", errors="ignore") as f:
                        jd_text = f.read()
                except Exception:
                    jd_text = None

        # =============================
        # 3️⃣ Compute Match Score
        # =============================
        fit, confidence = ("error", 0.0)
        try:
            if jd_text:
                fit, confidence = compute_similarity(resume_text, jd_text)
            else:
                fit, confidence = ("No-JD", 0.0)
        except Exception as e:
            current_app.logger.error("Match score failed: %s", e)

        # =============================
        # 4️⃣ Generate Description + Questions (ONCE, PERSISTS FOREVER)
        # =============================
        try:
            candidate_description = generate_candidate_description_from_text(resume_text)
            print(f"✅ Generated description: {candidate_description[:100]}...")
        except Exception as e:
            current_app.logger.error("Description generation failed: %s", e)
            candidate_description = ""

        try:
            interview_questions = generate_questions_from_text(resume_text, max_questions=5)
            print(f"✅ Generated {len(interview_questions)} interview questions")
        except Exception as e:
            current_app.logger.error("Question generation failed: %s", e)
            interview_questions = []

        # =============================
        # 5️⃣ Apply Threshold Filter
        # =============================
        threshold = current_app.config.get("MATCH_THRESHOLD", 0.60)
        if confidence < threshold:
            return jsonify({
                "message": "Resume received but match score below threshold",
                "accepted": False,
                "confidence": confidence,
                "fit": fit
            }), 200

        # =============================
        # 6️⃣ Save Candidate to DB
        # =============================
        # Store questions as JSON array - they persist for all rounds (never regenerated)
        questions_json = json.dumps(interview_questions, ensure_ascii=False)
        
        candidate = Candidate(
            name=name,
            email=email,
            job_id=int(job_id),
            resume_path=filename,
            match_score=confidence,
            fit=(fit if isinstance(fit, str) else ("Yes" if fit else "No")),
            status="Shortlisted",
            current_round=None,
            description=candidate_description,
            interview_questions=questions_json,  # Stored once, never regenerated
            total_rounds=None
        )
        db.session.add(candidate)
        db.session.commit()

        # Debug logging to verify storage
        print(f"\n{'='*60}")
        print(f"✅ Candidate created successfully!")
        print(f"{'='*60}")
        print(f"📌 ID: {candidate.id}")
        print(f"👤 Name: {candidate.name}")
        print(f"📧 Email: {candidate.email}")
        print(f"📝 Description: {candidate_description[:100]}...")
        print(f"❓ Questions: {len(interview_questions)} questions")
        print(f"💾 Stored in DB: {questions_json[:200]}...")
        print(f"{'='*60}\n")

        return jsonify({
            "message": "Resume uploaded successfully and candidate shortlisted.",
            "accepted": True,
            "confidence": confidence,
            "candidate_id": candidate.id,
            "candidate": {
                "id": candidate.id,
                "name": candidate.name,
                "email": candidate.email,
                "job_id": candidate.job_id,
                "status": candidate.status,
                "match_score": candidate.match_score,
                "fit": candidate.fit,
                "description": candidate.description,
                "resume_path": candidate.resume_path,
                "interview_questions": interview_questions,  # Return as array for frontend
            }
        }), 200

    except Exception as e:
        traceback.print_exc()
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


# ======================================================
# -------------------- DOWNLOAD ------------------------
# ======================================================
@upload_bp.route("/download/<path:filename>", methods=["GET"])
def download_resume(filename):
    try:
        return send_from_directory(
            current_app.config.get("UPLOAD_FOLDER", "uploads"),
            filename,
            as_attachment=True
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 404