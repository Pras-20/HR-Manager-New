from backend.models.job_model import JobPosting
from backend.models.interview_model import InterviewRound
from backend.database.db import db

def create_job(hr_id, title, description, jd_text=None, skills=None):
    job = JobPosting(hr_id=hr_id, title=title, description=description, jd_text=jd_text or description, skills=",".join(skills) if skills else None)
    db.session.add(job)
    db.session.commit()
    return job

def update_or_create_job(title, description, jd_text=None, skills=None):
    # Assuming you always want to update job with ID 1
    job = JobPosting.query.get(1)

    if not job:
        job = JobPosting(
            title=title,
            description=description,
            jd_text=jd_text,
            skills=",".join(skills) if skills else None
        )
        db.session.add(job)
    else:
        job.title = title
        job.description = description
        job.jd_text = jd_text
        if skills:
            job.skills = ",".join(skills)

    db.session.commit()
    return job

def add_rounds(job_id, rounds):
    """
    rounds = list of dicts: {round_number, round_type, scheduled_time, meeting_link}
    """
    for r in rounds:
        ir = InterviewRound(
            job_id=job_id,
            round_number=r.get("round_number"),
            round_type=r.get("round_type"),
            scheduled_time=r.get("scheduled_time"),
            meeting_link=r.get("meeting_link")
        )
        db.session.add(ir)
    db.session.commit()
    return True

def get_first_round(job_id):
    return InterviewRound.query.filter_by(job_id=job_id, round_number=1).first()

def generate_meeting_link(candidate_id, round_number):
    """Generate a unique meeting link for a candidate's interview round"""
    import uuid
    unique_id = str(uuid.uuid4())[:8]
    return f"https://meet.example.com/interview/{candidate_id}/round{round_number}/{unique_id}"

def generate_scheduled_time(round_number):
    """Generate a scheduled time for the interview (24 hours from now + round offset)"""
    from datetime import datetime, timedelta
    base_time = datetime.utcnow() + timedelta(days=1)
    # Add 2 hours per round for spacing
    scheduled_time = base_time + timedelta(hours=round_number * 2)
    return scheduled_time.isoformat()

def set_candidate_rounds(candidate_id, total_rounds):
    """Set the total number of rounds for a candidate and create interview round records"""
    from backend.models.candidate_model import Candidate
    
    candidate = Candidate.query.get(candidate_id)
    if not candidate:
        return None
    
    # Update candidate with total rounds
    candidate.total_rounds = total_rounds
    candidate.current_round = 1  # Start at round 1
    candidate.status = f"Shortlisted - Round 1"
    
    # Create interview round records for this candidate
    for round_num in range(1, total_rounds + 1):
        # Check if round already exists
        existing_round = InterviewRound.query.filter_by(
            job_id=candidate.job_id,
            round_number=round_num
        ).first()
        
        if not existing_round:
            meeting_link = generate_meeting_link(candidate_id, round_num)
            scheduled_time = generate_scheduled_time(round_num)
            
            ir = InterviewRound(
                job_id=candidate.job_id,
                round_number=round_num,
                round_type=f"Interview Round {round_num}",
                scheduled_time=scheduled_time,
                meeting_link=meeting_link
            )
            db.session.add(ir)
    
    db.session.commit()
    return candidate
