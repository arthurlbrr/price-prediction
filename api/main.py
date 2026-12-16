"""Mission 8 : API d'estimation. Lancement : uv run uvicorn api.main:app --reload"""

from contextlib import asynccontextmanager
from datetime import date
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field

MODELE = "modeles/meilleur.joblib"
etat = {}


@asynccontextmanager
async def demarrage(app: FastAPI):
    etat["modele"] = joblib.load(MODELE)  # chargé une seule fois, au démarrage
    yield
    etat.clear()


app = FastAPI(title="Estimation immobilière Val-d'Oise", lifespan=demarrage)


class Bien(BaseModel):
    type_local: Literal["Appartement", "Maison"]
    surface_reelle_bati: float = Field(gt=0, le=1000, description="Surface habitable en m²")
    nombre_pieces_principales: int = Field(ge=1, le=30)
    surface_terrain: float = Field(0, ge=0, description="Surface de la parcelle en m²")
    code_commune: str = Field(pattern=r"^95\d{3}$", description="Code INSEE, ex. 95018")
    # rectangle englobant le Val-d'Oise, avec une petite marge
    latitude: float = Field(ge=48.90, le=49.25)
    longitude: float = Field(ge=1.60, le=2.60)


class Estimation(BaseModel):
    prix_estime: float


@app.get("/health")
def health():
    return {"status": "ok", "modele_charge": "modele" in etat}


@app.post("/estimer", response_model=Estimation)
def estimer(bien: Bien):
    X = pd.DataFrame([bien.model_dump() | {"date_mutation": date.today().isoformat()}])
    return {"prix_estime": round(float(etat["modele"].predict(X)[0]), -2)}
