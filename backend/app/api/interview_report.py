from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.database.models import Interview, InterviewAnswer

router = APIRouter(prefix="/interview", tags=["Interview Report"])


@router.get("/{interview_id}/report")
def get_report(interview_id: int, db: Session = Depends(get_db)):
    interview = db.query(Interview).filter(Interview.id == interview_id).first()

    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")

    answers = (
        db.query(InterviewAnswer)
        .filter(InterviewAnswer.interview_id == interview_id)
        .order_by(InterviewAnswer.question_index)
        .all()
    )

    return {
        "overall_score": interview.overall_score,
        "strengths": interview.strengths,
        "improvements": interview.improvements,
        "answers": [
            {
                "question_index": a.question_index + 1,
                "confidence": a.confidence_score,
                "speed": a.speed,
                "fillers": a.filler_count,
                "eye_contact": a.eye_contact,
                "engagement": a.engagement_score,
            }
            for a in answers
        ]
    }
