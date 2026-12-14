
from pathlib import Path

import joblib

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

# Initialize FastAPI
app = FastAPI(
    title="AI Text Detector API",
    description="Detects patterns associated with AI-generated text.",
    version="1.0.0",
)

# Load trained ML model
BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "text_detector.joblib"

model = joblib.load(MODEL_PATH)


# Define the request format
class TextRequest(BaseModel):
    text: str = Field(min_length=1, max_length=20000)





# Prediction endpoint

@app.post("/api/predict")
@app.post("/predict")
def predict(request: TextRequest):

    text = request.text.strip()

    if len(text.split()) < 20:
        raise HTTPException(
            status_code=400,
            detail="Please provide at least 20 words.",
        )

    # Predict class and model probabilities
    prediction = int(model.predict([text])[0])
    probabilities = model.predict_proba([text])[0]

    classes = list(model.classes_)

    ai_probability = float(
        probabilities[classes.index(1)]
    )

    human_probability = float(
        probabilities[classes.index(0)]
    )

    return {
        "prediction": (
            "AI-generated" if prediction == 1
            else "Human-written"
        ),
        "ai_probability": round(ai_probability * 100, 2),
        "human_probability": round(human_probability * 100, 2),
        "word_count": len(text.split()),
        "disclaimer": (
            "Scores are model estimates, not proof of authorship."
        ),
    }

from fastapi.staticfiles import StaticFiles

FRONTEND_DIST = BASE_DIR / "frontend" / "dist"

if FRONTEND_DIST.exists():
    app.mount(
        "/",
        StaticFiles(
            directory=FRONTEND_DIST,
            html=True
        ),
        name="frontend"
    )
