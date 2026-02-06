import whisper
import tempfile
import os
import re

# ----------------------------------
# Load Whisper model ONCE
# ----------------------------------
model = whisper.load_model("base")

HARD_FILLERS = ["uh", "um", "er"]
SOFT_FILLERS = ["like", "basically", "actually"]


# ----------------------------------
# Filler counting logic
# ----------------------------------
def count_fillers(text: str) -> int:
    text = text.lower()
    count = 0

    for f in HARD_FILLERS:
        count += text.count(f)

    sentences = re.split(r"[.!?]", text)
    for s in sentences:
        s = s.strip()
        for f in SOFT_FILLERS:
            if s.startswith(f):
                count += 1
            if s.count(f) >= 2:
                count += s.count(f) - 1

    return count


# ----------------------------------
# Main audio analysis
# ----------------------------------
def analyze_audio_file(audio_bytes: bytes, response_time: float):
    # -------------------------------
    # Guard 1: Empty or tiny audio
    # -------------------------------
    if not audio_bytes or len(audio_bytes) < 1000:
        return {
            "retry": True,
            "error": "NO_AUDIO",
            "message": "Audio too short or empty. Please record again."
        }

    temp_path = None

    try:
        # -------------------------------
        # Save temp WAV file
        # -------------------------------
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as f:
            f.write(audio_bytes)
            temp_path = f.name

        # -------------------------------
        # Whisper transcription
        # -------------------------------
        result = model.transcribe(
            temp_path,
            fp16=False,
            language="en",
            temperature=0.0,
            no_speech_threshold=0.6
        )

        text = result.get("text", "").strip()

        # -------------------------------
        # Guard 2: No speech detected
        # -------------------------------
        if not text:
            return {
                "retry": True,
                "error": "NO_SPEECH",
                "message": "No speech detected. Please speak clearly and try again."
            }

        # -------------------------------
        # Metrics
        # -------------------------------
        words = text.split()
        word_count = len(words)

        filler_count = count_fillers(text)
        speed = word_count / max(response_time, 1)

        # -------------------------------
        # Confidence heuristic (1–10)
        # -------------------------------
        confidence = 10

        if word_count < 5:
            confidence -= 3
        if filler_count > 2:
            confidence -= 2
        if speed > 3.5:
            confidence -= 2
        if response_time > 5:
            confidence -= 1

        confidence = max(1, confidence)

        # -------------------------------
        # Success response
        # -------------------------------
        return {
            "retry": False,
            "transcription": text,
            "word_count": word_count,
            "filler_count": filler_count,
            "speed": round(speed, 2),
            "confidence_score": confidence
        }

    except Exception as e:
        # -------------------------------
        # Hard fail protection
        # -------------------------------
        return {
            "retry": True,
            "error": "AUDIO_ANALYSIS_FAILED",
            "message": "Audio processing failed. Please try again.",
            "details": str(e)
        }

    finally:
        # -------------------------------
        # Cleanup temp file
        # -------------------------------
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
