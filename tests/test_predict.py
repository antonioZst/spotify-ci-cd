from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

VALID_SONG_PAYLOAD = {
    "energy": 0.72,
    "tempo": 120.0,
    "danceability": 0.75,
    "loudness": -5.5,
    "liveness": 0.12,
    "valence": 0.68,
    "time_signature": 4,
    "speechiness": 0.05,
    "instrumentalness": 0.0,
    "mode": 1,
    "key": 7,
    "duration_ms": 210000,
    "acousticness": 0.15,
    "track_album_release_year": 2024,
    "playlist_genre": "pop",
    "playlist_subgenre": "mainstream",
}


def test_predict_valid_song():
    """Verifica que /predict devuelva 200 y la estructura completa de respuesta."""
    response = client.post("/predict", json=VALID_SONG_PAYLOAD)
    assert response.status_code == 200

    data = response.json()
    assert "prediction" in data
    assert "popularity_probability" in data
    assert "risk_level" in data
    assert "message" in data

    assert data["prediction"] in (0, 1)
    assert 0.0 <= data["popularity_probability"] <= 1.0
    assert data["risk_level"] in ("Bajo", "Medio", "Alto")


def test_predict_invalid_input_returns_422():
    """Verifica que Pydantic rechace valores fuera de rango con HTTP 422."""
    invalid_payload = VALID_SONG_PAYLOAD.copy()
    invalid_payload["energy"] = -5.0  # Rango permitido: 0.0 a 1.0

    response = client.post("/predict", json=invalid_payload)
    assert response.status_code == 422