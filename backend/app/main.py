from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import audio, video, interview, interview_report
from app.database.database import engine
from app.database.models import Base

app = FastAPI(title="AI Interview Backend")

# ✅ CORS FIX (THIS IS THE KEY)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create DB tables
Base.metadata.create_all(bind=engine)

# Routers
app.include_router(audio.router)
app.include_router(video.router)
app.include_router(interview.router)
app.include_router(interview_report.router)

@app.get("/")
def root():
    return {"status": "AI Interview Backend is running"}
