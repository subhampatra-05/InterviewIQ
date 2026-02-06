from fastapi import APIRouter, UploadFile, File, Depends, Form, HTTPException
from sqlalchemy.orm import Session

from app.core.audio_analysis import analyze_audio_file
from app.core.video_analysis import analyze_frame
from app.core.questions import QUESTIONS
from app.database.database import get_db
from app.database.models import Interview, InterviewAnswer
from app.services.interview_finalize import finalize_interview

router = APIRouter(
    prefix="/interview",
    tags=["Interview"]
)

# -------------------------------
# Start Interview
# -------------------------------
@router.post("/start")
def start_interview(db: Session = Depends(get_db)):
    interview = Interview(
        current_question=0,
        status="IN_PROGRESS"
    )

    db.add(interview)
    db.commit()
    db.refresh(interview)

    return {
        "interview_id": interview.id,
        "status": interview.status,
        "question_number": 1,
        "question": QUESTIONS[0]
    }


# -------------------------------
# Submit Answer + Fetch Next
# -------------------------------
@router.post("/{interview_id}/answer")
async def submit_answer(
    interview_id: int,
    audio: UploadFile = File(...),
    image: UploadFile = File(...),
    response_time: float = Form(...),
    db: Session = Depends(get_db)
):
    interview = db.query(Interview).filter(Interview.id == interview_id).first()

    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")

    if interview.status == "COMPLETED":
        raise HTTPException(status_code=400, detail="Interview already completed")

    # -------------------------------
    # Read uploaded files
    # -------------------------------
    audio_bytes = await audio.read()
    image_bytes = await image.read()

    # -------------------------------
    # Analyze audio FIRST (guarded)
    # -------------------------------
    audio_result = analyze_audio_file(audio_bytes, response_time)

    # 🔁 Retry case (silent / no speech)
    if audio_result.get("retry"):
        return {
            "retry": True,
            "message": audio_result.get(
                "message",
                "No speech detected. Please record again."
            )
        }

    # ❌ Hard failure case
    if audio_result.get("error"):
        return {
            "retry": True,
            "message": "Audio analysis failed. Please record again."
        }

    # -------------------------------
    # Analyze video (safe fallback)
    # -------------------------------
    try:
        video_result = analyze_frame(image_bytes)
    except Exception:
        video_result = {
            "eye_contact": 0.0,
            "engagement_score": 0.0
        }

    # -------------------------------
    # Save answer
    # -------------------------------
    answer = InterviewAnswer(
        interview_id=interview.id,
        question_index=interview.current_question,
        transcription=audio_result.get("transcription", ""),
        confidence_score=audio_result.get("confidence_score", 0),
        filler_count=audio_result.get("filler_count", 0),
        speed=audio_result.get("speed", 0.0),
        eye_contact=video_result.get("eye_contact", 0.0),
        engagement_score=video_result.get("engagement_score", 0.0)
    )

    db.add(answer)

    # -------------------------------
    # Move to next question
    # -------------------------------
    interview.current_question += 1

    if interview.current_question >= len(QUESTIONS):
        interview.status = "COMPLETED"
        finalize_interview(interview.id, db)
        next_question = None
    else:
        next_question = QUESTIONS[interview.current_question]

    db.commit()

    return {
        "analysis": {
            "audio": audio_result,
            "video": video_result
        },
        "interview": {
            "status": interview.status,
            "current_question_index": interview.current_question
        },
        "next": {
            "has_next": next_question is not None,
            "question": next_question
        }
    }
