from fastapi import APIRouter, UploadFile, File
import whisper
import numpy as np
import tempfile
import time
import os
import soundfile as sf

from app.core.speech_analysis import analyze_speech, analyze_tone

router = APIRouter()

print("Loading Whisper model...")
model = whisper.load_model("small")
print("Whisper loaded.")


@router.post("/analyze/audio")
async def analyze_audio(file: UploadFile = File(...)):
    start = time.time()

    # Save uploaded file temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp:
        temp.write(await file.read())
        temp_path = temp.name

    print("Received file:", file.filename)

    # Transcribe with Whisper
    result = model.transcribe(temp_path, fp16=False)
    text = result["text"].strip()
    print("Transcription:", text)

    # Read audio safely
    audio, sample_rate = sf.read(temp_path)

    # Convert to mono if stereo
    if len(audio.shape) > 1:
        audio = audio[:, 0]

    response_time = round(time.time() - start, 2)

    speech = analyze_speech(text, response_time)
    tone = analyze_tone(audio)

    os.remove(temp_path)

    return {
        "transcript": text,
        "speech_analysis": speech,
        "tone_analysis": tone
    }
