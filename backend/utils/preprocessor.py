import os
import re
import fitz  # PyMuPDF
from pdf2image import convert_from_path
import pytesseract
import json
from nltk.tokenize import sent_tokenize
import nltk

nltk.download('punkt', quiet=True)




def clean_text(text):
    """Clean extracted resume text."""
    text = re.sub(r'\n+', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    text = re.sub(r'[•\-\*]+', '.', text)
    text = re.sub(r'Resume|Curriculum Vitae', '', text, flags=re.I)
    return text


def chunk_text(text, chunk_size=500):
    """Chunk text into word groups."""
    words = text.split()
    return [" ".join(words[i:i + chunk_size]) for i in range(0, len(words), chunk_size)]


def preprocess_resume(text):
    """
    Clean and tokenize resume text.
    Returns cleaned text and extracted email list.
    """
    cleaned = clean_text(text)
    emails = re.findall(r'[\w\.-]+@[\w\.-]+', cleaned)
    return cleaned, list(set(emails))
