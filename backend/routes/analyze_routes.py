from flask import Blueprint, request, jsonify
from automation.resume_parser import extract_text, extract_key_sentences
from automation.match_scorer import compute_similarity
from automation.question_generator import generate_candidate_description_from_text, generate_questions_from_text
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
    Returns JSON with fit, confidence, candidate description, and interview questions.
    Questions are generated ONCE during initial analysis and persist throughout all rounds.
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
        candidate_description = generate_candidate_description_from_text(resume_text)
    except Exception as e:
        print("Error during description generation:", e)
        candidate_description = "No sufficient data to generate description."

    # Generate interview questions ONCE - they persist for all rounds
    try:
        interview_questions = generate_questions_from_text(resume_text, max_questions=5)
    except Exception as e:
        print("Error during question generation:", e)
        interview_questions = []

    return jsonify({
        "fit": fit,
        "confidence": confidence,
        "description": candidate_description,
        "interview_questions": interview_questions  # Generated once, stored forever
    }), 200


@analyze_bp.route("/generate_questions", methods=["POST"])
def generate_questions_for_round():
    """
    DEPRECATED: Questions are now generated once during /analyze
    This endpoint remains for backward compatibility but returns empty questions.
    
    Use the questions from initial analysis stored in candidate.interview_questions instead.
    """
    data = request.get_json()
    resume_path = data.get("resume_path")
    round_number = data.get("round_number", 1)

    if not resume_path:
        return jsonify({"error": "resume_path is required."}), 400

    if not os.path.exists(resume_path):
        return jsonify({"error": "File path does not exist."}), 400

    # Return message indicating questions should come from initial analysis
    return jsonify({
        "round_number": round_number,
        "questions": [],
        "message": "Questions are generated during initial analysis. Use candidate interview questions."
    }), 200