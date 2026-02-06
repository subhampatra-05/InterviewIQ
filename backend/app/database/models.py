from sqlalchemy import (
    Column,
    Integer,
    Float,
    DateTime,
    JSON,
    String,
    ForeignKey
)
from sqlalchemy.orm import relationship
from datetime import datetime

from .database import Base


class Interview(Base):
    __tablename__ = "interviews"

    id = Column(Integer, primary_key=True, index=True)

    # Interview state
    current_question = Column(Integer, default=0)
    status = Column(String(20), default="IN_PROGRESS")

    # Final aggregated results (filled at the end)
    overall_score = Column(Float, nullable=True)
    audio_analysis = Column(JSON, nullable=True)
    video_analysis = Column(JSON, nullable=True)
    strengths = Column(JSON, nullable=True)
    improvements = Column(JSON, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship
    answers = relationship(
        "InterviewAnswer",
        back_populates="interview",
        cascade="all, delete-orphan"
    )


class InterviewAnswer(Base):
    __tablename__ = "interview_answers"

    id = Column(Integer, primary_key=True, index=True)
    interview_id = Column(Integer, ForeignKey("interviews.id"))

    question_index = Column(Integer)
    transcription = Column(String(1000))

    confidence_score = Column(Float)
    filler_count = Column(Integer)
    speed = Column(Float)

    eye_contact = Column(Integer)
    engagement_score = Column(Float)

    created_at = Column(DateTime, default=datetime.utcnow)

    interview = relationship("Interview", back_populates="answers")
