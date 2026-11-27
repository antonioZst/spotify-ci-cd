from pydantic import BaseModel, Field


class SongInput(BaseModel):
    """Esquema de entrada validado con las 16 características del modelo de Spotify."""

    energy: float = Field(..., ge=0.0, le=1.0, description="Energía de la canción (0.0 a 1.0)")
    tempo: float = Field(..., gt=0.0, le=300.0, description="Tempo en BPM (ej. 120.0)")
    danceability: float = Field(..., ge=0.0, le=1.0, description="Bailabilidad (0.0 a 1.0)")
    loudness: float = Field(..., ge=-60.0, le=5.0, description="Volumen promedio en dB (ej. -5.5)")
    liveness: float = Field(..., ge=0.0, le=1.0, description="Probabilidad de grabación en vivo (0.0 a 1.0)")
    valence: float = Field(..., ge=0.0, le=1.0, description="Positividad musical (0.0 a 1.0)")
    time_signature: int = Field(..., ge=1, le=7, description="Compás musical (ej. 3, 4, 5)")
    speechiness: float = Field(..., ge=0.0, le=1.0, description="Presencia de voz hablada (0.0 a 1.0)")
    instrumentalness: float = Field(..., ge=0.0, le=1.0, description="Nivel instrumental (0.0 a 1.0)")
    mode: int = Field(..., ge=0, le=1, description="Modalidad: 1 = Mayor, 0 = Menor")
    key: int = Field(..., ge=-1, le=11, description="Tonalidad musical (-1 a 11)")
    duration_ms: int = Field(..., gt=0, description="Duración en milisegundos (ej. 210000)")
    acousticness: float = Field(..., ge=0.0, le=1.0, description="Nivel acústico (0.0 a 1.0)")
    track_album_release_year: int = Field(..., ge=1900, le=2030, description="Año de lanzamiento")
    playlist_genre: str = Field(..., min_length=1, max_length=60, description="Género de la playlist")
    playlist_subgenre: str = Field(..., min_length=1, max_length=60, description="Subgénero de la playlist")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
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
                    "playlist_subgenre": "mainstream"
                }
            ]
        }
    }