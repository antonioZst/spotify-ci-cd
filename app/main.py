from pathlib import Path
import joblib
import pandas as pd
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.schemas import SongInput

app = FastAPI(title="Spotify Popularity API - Version 2")
templates = Jinja2Templates(directory="templates")

MODEL_PATH = Path("models/champion.joblib")
model = joblib.load(MODEL_PATH)


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    """Renderiza el formulario web principal."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/health")
def health():
    """Endpoint de estado para verificar que la API responde."""
    return {"status": "ok"}


@app.post("/predict")
def predict(song: SongInput):
    """Recibe características de una canción, predice popularidad y clasifica el nivel de probabilidad."""
    data = pd.DataFrame([song.model_dump()])
    prediction = int(model.predict(data)[0])
    probability = float(model.predict_proba(data)[0, 1])

    # Clasificación por umbrales didácticos (Actividad 5)
    if probability < 0.30:
        risk_level = "Bajo"
    elif probability < 0.70:
        risk_level = "Medio"
    else:
        risk_level = "Alto"

    message = (
        "Canción con alta probabilidad de popularidad"
        if prediction == 1
        else "Canción con baja probabilidad de popularidad"
    )

    return {
        "prediction": prediction,
        "popularity_probability": round(probability, 4),
        "risk_level": risk_level,
        "message": message,
    }