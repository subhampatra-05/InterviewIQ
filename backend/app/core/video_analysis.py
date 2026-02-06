# app/core/video_analysis.py

import cv2
import numpy as np
from PIL import Image
import io
import os

# -----------------------------
# Load Haar Cascade (SAFE WAY)
# -----------------------------
BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)

CASCADE_PATH = os.path.join(
    BASE_DIR,
    "app",
    "models",
    "haarcascade_frontalface_default.xml"
)

FACE_CASCADE = cv2.CascadeClassifier(CASCADE_PATH)

if FACE_CASCADE.empty():
    raise RuntimeError("❌ Failed to load Haar Cascade XML file")

# -----------------------------
# Frame Analysis
# -----------------------------
def analyze_frame(image_bytes: bytes):
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    frame = np.array(image)
    gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)

    faces = FACE_CASCADE.detectMultiScale(
        gray,
        scaleFactor=1.3,
        minNeighbors=5
    )

    face_detected = len(faces) > 0
    feedback = []
    engagement = 0

    if face_detected:
        engagement += 5
        feedback.append("Face detected")

        x, y, w, h = faces[0]

        frame_center_x = frame.shape[1] // 2
        face_center_x = x + w // 2
        offset = abs(frame_center_x - face_center_x)

        if offset < frame.shape[1] * 0.15:
            feedback.append("Good eye contact")
            engagement += 3
            eye_contact = True
        else:
            feedback.append("Try looking at the camera")
            eye_contact = False
    else:
        feedback.append("Face not detected")
        eye_contact = False

    return {
        "face_detected": face_detected,
        "eye_contact": eye_contact,
        "engagement_score": min(10, engagement),
        "feedback": feedback
    }
