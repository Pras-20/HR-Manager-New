from flask import Blueprint, request, jsonify
from automation.resume_parser import extract_text, extract_key_sentences
from automation.match_scorer import compute_similarity
from automation.question_generator import generate_question, generate_candidate_description
import os
import re
import json

analyze_bp = Blueprint("analyzer", __name__)


@analyze_bp.route("/analyze", methods=["POST"])
def analyze_resume():
    """
    Expects JSON:
    {
        "resume_path": "path/to/resume.pdf",
        "jd_path": "path/to/jd.txt"
    }
    Returns JSON with fit, confidence, and candidate description.
    Questions are generated per-round via separate endpoint.
    """
    data = request.get_json()
    resume_path = data.get("resume_path")
    jd_path = data.get("jd_path")

    if not resume_path or not jd_path:
        return jsonify({"error": "Both resume_path and jd_path are required."}), 400

    if not os.path.exists(resume_path) or not os.path.exists(jd_path):
        return jsonify({"error": "File path does not exist."}), 400

    # Parse resume & JD text
    resume_text = extract_text(resume_path)
    with open(jd_path, "r", encoding="utf-8", errors="ignore") as f:
        jd_text = f.read()

    # Compute similarity
    fit, confidence = compute_similarity(resume_text, jd_text)

    # Generate description (Flan-T5)
    try:
        candidate_description = generate_candidate_description(resume_text)
    except Exception as e:
        print("Error during description generation:", e)
        candidate_description = "No sufficient data to generate description."

    return jsonify({
        "fit": fit,
        "confidence": confidence,
        "description": candidate_description
    }), 200


@analyze_bp.route("/generate_questions", methods=["POST"])
def generate_questions_for_round():
    """
    Expects JSON:
    {
        "resume_path": "path/to/resume.pdf",
        "round_number": 1
    }
    Returns JSON with questions for that specific round.
    This is called once per round, not all at once.
    """
    data = request.get_json()
    resume_path = data.get("resume_path")
    round_number = data.get("round_number", 1)

    if not resume_path:
        return jsonify({"error": "resume_path is required."}), 400

    if not os.path.exists(resume_path):
        return jsonify({"error": "File path does not exist."}), 400

    try:
        resume_text = extract_text(resume_path)
        questions = generate_question(resume_text, max_questions=5)
        
        return jsonify({
            "round_number": round_number,
            "questions": questions
        }), 200
    except Exception as e:
        print("Error generating questions:", e)
        return jsonify({"error": str(e)}), 500
