from sqlalchemy.orm import Session
from app.database.models import Interview, InterviewAnswer


def finalize_interview(interview_id: int, db: Session):
    interview = db.query(Interview).filter(Interview.id == interview_id).first()

    if not interview:
        return

    answers = (
        db.query(InterviewAnswer)
        .filter(InterviewAnswer.interview_id == interview_id)
        .all()
    )

    if not answers:
        interview.overall_score = 0
        interview.strengths = "No answers recorded"
        interview.improvements = "No answers recorded"
        db.commit()
        return

    # -------------------------------
    # AUDIO SCORE (use confidence)
    # -------------------------------
    avg_confidence = sum(a.confidence_score for a in answers) / len(answers)

    # -------------------------------
    # VIDEO SCORE
    # -------------------------------
    avg_engagement = sum(a.engagement_score for a in answers) / len(answers)
    avg_eye_contact = sum(1 if a.eye_contact else 0 for a in answers) / len(answers)

    # -------------------------------
    # OVERALL SCORE (weighted)
    # -------------------------------
    overall_score = round(
        (avg_confidence * 0.6) +
        (avg_engagement * 0.3) +
        (avg_eye_contact * 10 * 0.1),
        2
    )

    # -------------------------------
    # SIMPLE INSIGHTS
    # -------------------------------
    strengths = []
    improvements = []

    if avg_confidence >= 7:
        strengths.append("Good communication confidence")
    else:
        improvements.append("Improve clarity and confidence")

    if avg_engagement >= 6:
        strengths.append("Engaging responses")
    else:
        improvements.append("Work on engagement and energy")

    if avg_eye_contact >= 0.6:
        strengths.append("Maintained eye contact")
    else:
        improvements.append("Maintain better eye contact")

    # -------------------------------
    # SAVE RESULTS
    # -------------------------------
    interview.overall_score = overall_score
    interview.strengths = ", ".join(strengths)
    interview.improvements = ", ".join(improvements)
    interview.status = "COMPLETED"

    db.commit()
