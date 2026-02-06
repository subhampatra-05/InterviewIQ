from fastapi import APIRouter, UploadFile, File
from app.core.video_analysis import analyze_frame

router = APIRouter(
    prefix="/analyze/video",
    tags=["Video Analysis"]
)

@router.post("/")
async def analyze_video(file: UploadFile = File(...)):
    image_bytes = await file.read()
    result = analyze_frame(image_bytes)
    return result
