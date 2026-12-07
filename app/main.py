from pathlib import Path
import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from evidently import Report
from evidently.presets import DataDriftPreset

from app.schemas import SongInput

app = FastAPI(title="Spotify Popularity MLOps API")
templates = Jinja2Templates(directory="templates")

MODEL_PATH = Path("models/champion.joblib")
REFERENCE_PATH = Path("data/reference.csv")
CURRENT_DEFAULT_PATH = Path("data/current.csv")
LIVE_LOGS_PATH = Path("data/current_logs.csv")
REPORT_PATH = Path("reports/data_drift.html")

model = joblib.load(MODEL_PATH)
FEATURE_COLS = list(model.feature_names_in_)


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": MODEL_PATH.exists()}


@app.post("/predict")
def predict(song: SongInput):
    row_dict = song.model_dump()
    data = pd.DataFrame([row_dict])

    prediction = int(model.predict(data)[0])
    probability = float(model.predict_proba(data)[0, 1])

    if probability < 0.30:
        risk_level = "Bajo"
    elif probability < 0.70:
        risk_level = "Medio"
    else:
        risk_level = "Alto"

    # Registrar petición en vivo para monitoreo continuo de drift
    LIVE_LOGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    log_row = pd.DataFrame([{**row_dict, "predicted_class": prediction, "predicted_proba": probability}])
    log_row.to_csv(
        LIVE_LOGS_PATH,
        mode="a",
        header=not LIVE_LOGS_PATH.exists(),
        index=False,
    )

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


@app.get("/monitor", response_class=HTMLResponse)
def generate_and_view_drift_report():
    """Compara data/reference.csv contra los datos actuales y devuelve el reporte HTML de Evidently AI."""
    if not REFERENCE_PATH.exists():
        raise HTTPException(status_code=404, detail="No se encontró data/reference.csv")

    # Usa logs en vivo si hay al menos 20 registros; de lo contrario usa data/current.csv
    if LIVE_LOGS_PATH.exists():
        live_df = pd.read_csv(LIVE_LOGS_PATH)
        current_df = live_df[FEATURE_COLS] if len(live_df) >= 20 else pd.read_csv(CURRENT_DEFAULT_PATH)[FEATURE_COLS]
    elif CURRENT_DEFAULT_PATH.exists():
        current_df = pd.read_csv(CURRENT_DEFAULT_PATH)[FEATURE_COLS]
    else:
        raise HTTPException(status_code=404, detail="No hay datos actuales suficientes para evaluar drift")

    reference_df = pd.read_csv(REFERENCE_PATH)[FEATURE_COLS]

    report = Report([DataDriftPreset()])
    result = report.run(reference_data=reference_df, current_data=current_df)

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    result.save_html(str(REPORT_PATH))

    return FileResponse(REPORT_PATH, media_type="text/html")
