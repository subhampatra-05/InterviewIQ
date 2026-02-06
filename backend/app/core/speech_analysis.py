import re
import numpy as np

HARD_FILLERS = ["uh", "um", "er"]
SOFT_FILLERS = ["like", "basically", "actually"]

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


def analyze_speech(text: str, response_time: float) -> dict:
    words = text.split()
    word_count = len(words)
    filler_count = count_fillers(text)
    speed = word_count / max(response_time, 1)

    clarity = min(10, round(word_count / 5, 2))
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

    feedback = []
    if word_count < 5:
        feedback.append("Try elaborating more")
    if filler_count > 2:
        feedback.append("Reduce filler words")
    if speed > 3.5:
        feedback.append("Speak a bit slower")

    return {
        "words": word_count,
        "fillers": filler_count,
        "speed": round(speed, 2),
        "clarity": clarity,
        "confidence": confidence,
        "feedback": feedback
    }


def analyze_tone(audio):
    audio_np = audio.astype(np.float32).flatten()

    energy = float(np.mean(np.abs(audio_np)))
    variation = float(np.std(audio_np))

    energy_score = min(10.0, round(energy / 1000, 2))
    variation_score = min(10.0, round(variation / 1000, 2))

    if energy < 300:
        tone = "Low Energy (Unconfident)"
    elif energy > 3000:
        tone = "Over-energetic (Nervous)"
    elif variation < 500:
        tone = "Monotone"
    else:
        tone = "Well Modulated"

    feedback = []
    if tone == "Low Energy (Unconfident)":
        feedback.append("Try speaking with more energy")
    if tone == "Monotone":
        feedback.append("Vary your tone slightly")
    if tone == "Over-energetic (Nervous)":
        feedback.append("Calm down and pace yourself")

    return {
        "energy": energy,                     # python float
        "variation": variation,               # python float
        "energy_score": energy_score,          # python float
        "variation_score": variation_score,    # python float
        "tone": tone,
        "tone_feedback": feedback
    }

