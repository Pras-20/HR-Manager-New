import re
import docx2txt
import fitz
import os 

from backend.utils.preprocessor import preprocess_resume
from flask import Blueprint, request,jsonify
import fitz 
from sentence_transformers import SentenceTransformer ,util
import re 
import pytesseract
from pdf2image import convert_from_path
from PIL import Image
import io
import requests


import os 
from dotenv import load_dotenv


def extract_text(file_path):
    """
    Extract text from resume (PDF or DOCX) and return cleaned plain text.
    Handles normal PDF text extraction and OCR fallback for scanned PDFs.
    """
    text = ""

    # PDF handling
    if file_path.lower().endswith(".pdf"):
        try:
            # Try regular text extraction with PyMuPDF
            doc = fitz.open(file_path)
            for page in doc:
                text += page.get_text()
            doc.close()

            if text.strip():
                preprocess_text, emails = preprocess_resume(text)
                return preprocess_text

            print("No text found with PyMuPDF. Falling back to OCR...")
        except Exception as e:
            print("Error reading PDF with fitz:", e)

        # OCR fallback using pdf2image + pytesseract
        try:
            images = convert_from_path(file_path)
            for img in images:
                text += pytesseract.image_to_string(img)
        except Exception as e:
            print("OCR failed:", e)

    # DOCX handling
    elif file_path.lower().endswith(".docx"):
        try:
            text = docx2txt.process(file_path)
        except Exception as e:
            print("Error reading DOCX:", e)

    else:
        raise ValueError("Unsupported file format. Only PDFs and DOCX allowed.")

    preprocess_text, emails = preprocess_resume(text)
    return preprocess_text


def extract_key_sentences(text, n_sentences=10):
    """
    Extract important sentences from the resume text.
    Falls back to longest sentences if keywords are missing.
    Always returns at least n_sentences (or as many as possible).
    """
    if not text or not text.strip():
        return [], []

    # Split into sentences
    sentences = re.split(r'(?<=[.!?]) +', text)
    sentences = [s.strip() for s in sentences if s.strip()]  # remove empty

    keywords = [
        "projects", "skills", "experience", "achievement", "responsibility",
        "internship", "education", "certification", "contribution",
        "technologies", "tools", "leadership", "award", "profile", "summary"
    ]

    # Pick sentences containing keywords
    key_sents = [s for s in sentences if any(k.lower() in s.lower() for k in keywords)]

    # Fallback: add longest sentences if not enough
    if len(key_sents) < n_sentences:
        sorted_sentences = sorted(sentences, key=lambda s: len(s), reverse=True)
        for s in sorted_sentences:
            if s not in key_sents:
                key_sents.append(s)
            if len(key_sents) >= n_sentences:
                break

    # Final cleanup: ensure no empty strings
    key_sents = [s for s in key_sents if s.strip()]

    # Return two versions: first n_sentences, and all extracted key sentences
    return key_sents[:n_sentences], key_sents
