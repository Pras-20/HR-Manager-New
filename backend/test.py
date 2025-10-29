from backend.models.candidate_model import Candidate
import json

# Get the candidate (replace with your candidate's ID)
c = Candidate.query.first()  # or Candidate.query.get(1)

print(f"ID: {c.id}")
print(f"Name: {c.name}")
print(f"Description exists: {bool(c.description)}")
print(f"Description length: {len(c.description) if c.description else 0}")
print(f"\nInterview questions raw:")
print(c.interview_questions)
print(f"\nType: {type(c.interview_questions)}")

# Try to parse it
if c.interview_questions:
    try:
        parsed = json.loads(c.interview_questions)
        print(f"Parsed successfully: {parsed}")
        print(f"Parsed type: {type(parsed)}")
        print(f"Is array: {isinstance(parsed, list)}")
        if isinstance(parsed, list):
            print(f"Length: {len(parsed)}")
    except Exception as e:
        print(f"Parse error: {e}")
else:
    print("interview_questions is NULL/empty")

