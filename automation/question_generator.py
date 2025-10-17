import re
from transformers import pipeline
import math

# Use your downloaded large model
question_generator = pipeline("text2text-generation", model="google/flan-t5-large")


def preprocess_sentences(sentences):
    """
    Clean, filter, and deduplicate sentences for better model input.
    """
    cleaned = [s.strip() for s in sentences if len(s.strip()) > 20]  # filter short sentences
    cleaned = list(dict.fromkeys(cleaned))  # remove exact duplicates
    return cleaned


def chunk_sentences(sentences, chunk_size=5):
    """
    Split sentences into chunks of size `chunk_size`.
    """
    return [sentences[i:i + chunk_size] for i in range(0, len(sentences), chunk_size)]


def generate_candidate_description(sentences):
    """
    Generate a professional candidate description using chunking for long resumes.
    Preserves original logic of chunk summaries + final merge.
    """
    cleaned_sents = preprocess_sentences(sentences)
    if not cleaned_sents:
        return "No sufficient data to generate description."

    # Split cleaned sentences into chunks
    chunks = chunk_sentences(cleaned_sents, chunk_size=5)
    chunk_summaries = []

    for chunk in chunks:
        input_text = (
            "You are an HR assistant. Read the following resume content (focus on skills, projects, experience, achievements, leadership, and tools) "
            "and generate a concise, professional candidate description in 2-3 sentences.\n\n"
            "Resume content:\n" + " ".join(chunk)
        )

        result = question_generator(
            input_text,
            max_length=150,
            num_return_sequences=1,
            temperature=0.7
        )
        summary = result[0]['generated_text'].strip()
        chunk_summaries.append(summary)

    # Combine all chunk summaries into a single description
    final_input = (
        "You are an HR assistant. Combine the following summaries into a single, concise, professional candidate description:\n"
        + " ".join(chunk_summaries)
    )

    final_result = question_generator(
        final_input,
        max_length=250,  # increased length for broader description
        num_return_sequences=1,
        temperature=0.7
    )

    return final_result[0]['generated_text'].strip()

def generate_question(resume_text, max_questions=5):
    """
    Generate highly specific, context-based interview questions from the full resume text.
    The resume is divided into N balanced chunks (based on desired number of questions)
    to preserve context while covering the entire resume.
    """

    # Light cleanup only
    resume_text = re.sub(r'\s+', ' ', resume_text).strip()
    if len(resume_text) < 80:
        return ["No questions could be generated."]

    # Split resume into N equal-length chunks (not word-limited)
    total_length = len(resume_text)
    chunk_size = math.ceil(total_length / max_questions)
    chunks = [resume_text[i:i + chunk_size] for i in range(0, total_length, chunk_size)]

    questions = []

    for idx, chunk in enumerate(chunks[:max_questions], start=1):
        input_text = f"""
        You are an experienced HR interviewer. Read the following portion of a candidate's resume
        and create one very specific interview question about the context you recieve mostly about their project.
        Avoid generic questions and mention exact skills, tools, or achievements found in the text.

        Resume segment {idx} of {max_questions}:
        {chunk}

        Question:
        """

        try:
            result = question_generator(
                input_text,
                max_length=120,
                num_return_sequences=1,
                temperature=0.3,  # low = more accurate, less random
                top_p=0.9,
            )
            question = result[0]['generated_text'].strip()

            # Basic filtering and deduplication
            if question and question not in questions and len(question.split()) > 3:
                questions.append(question)

        except Exception as e:
            print(f"Error generating question {idx}: {e}")
            continue

    return questions if questions else ["No meaningful questions generated."]
