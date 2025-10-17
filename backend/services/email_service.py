import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from config import GMAIL_USER, GMAIL_PASS
from backend.models.email_log_model import EmailLog
from backend.database.db import db
import traceback

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 465  # SSL

def send_email(to_email: str, subject: str, body_html: str, candidate_id=None, log_type=None, round_number=None):
    """
    Sends an HTML email via Gmail SMTP (SSL). Logs result to EmailLog table.
    """
    msg = MIMEMultipart('alternative')
    msg['From'] = GMAIL_USER
    msg['To'] = to_email
    msg['Subject'] = subject

    part = MIMEText(body_html, 'html')
    msg.attach(part)

    status = "Failure"
    try:
        with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT) as server:
            server.login(GMAIL_USER, GMAIL_PASS)
            server.sendmail(GMAIL_USER, to_email, msg.as_string())
        status = "Success"
    except Exception:
        traceback.print_exc()
        status = "Failure"

    # Save log (best-effort; don't break flow if db issue)
    try:
        log = EmailLog(
            candidate_id=candidate_id,
            email_to=to_email,
            subject=subject,
            body=body_html,
            type=log_type,
            round_number=round_number,
            status=status
        )
        db.session.add(log)
        db.session.commit()
    except Exception:
        db.session.rollback()

    return status == "Success"

# Templates
def selection_template(candidate_name, job_title, round_number, meeting_link, scheduled_time, round_type):
    return f"""
    <p>Hi {candidate_name},</p>
    <p>Congratulations — you have been selected for <b>{round_type}</b> (Round {round_number}) for the position <b>{job_title}</b>.</p>
    <p><b>Scheduled Time:</b> {scheduled_time}</p>
    <p><b>Meeting Link:</b> <a href="{meeting_link}">{meeting_link}</a></p>
    <p>Best of luck,<br/>Recruitment Team</p>
    """

def rejection_template(candidate_name, job_title):
    return f"""
    <p>Hi {candidate_name},</p>
    <p>Thank you for applying for the position <b>{job_title}</b>. Unfortunately, we will not be moving forward with your application at this time.</p>
    <p>We appreciate your time and wish you the best in your job search.</p>
    """

def hired_template(candidate_name, job_title):
    return f"""
    <p>Hi {candidate_name},</p>
    <p>Congratulations! We are pleased to offer you the position <b>{job_title}</b>. Our HR team will reach out with next steps.</p>
    <p>Welcome aboard!</p>
    """
