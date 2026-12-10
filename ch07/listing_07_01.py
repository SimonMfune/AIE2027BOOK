# Listing 7.1  A prediction service for the Lab 3 pipeline  (ch07/listing_07_01.py)
import os
from contextlib import asynccontextmanager
from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = Path(os.getenv("MODEL_PATH", ROOT / "models" / "lab03_pipeline.joblib"))


class Country(BaseModel):  # what a caller must send; FastAPI rejects anything else
    population: float = Field(gt=0)
    life_expectancy: float = Field(ge=20, le=100)
    electricity_access_pct: float = Field(ge=0, le=100)
    internet_users_pct: float = Field(ge=0, le=100)


class Prediction(BaseModel):
    income_group: str
    probabilities: dict[str, float]
    model_version: str


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.model = joblib.load(MODEL_PATH)  # once, at start-up
    app.state.version = MODEL_PATH.stem
    yield


app = FastAPI(title="Income-group service", lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "ok", "model_version": app.state.version}


@app.post("/predict", response_model=Prediction)
def predict(country: Country):
    model = app.state.model
    row = pd.DataFrame([country.model_dump()])[list(model.feature_names_in_)]
    try:
        probs = model.predict_proba(row)[0]
    except ValueError as error:  # e.g. a feature the pipeline cannot handle
        raise HTTPException(status_code=422, detail=str(error))
    best = int(probs.argmax())
    return Prediction(income_group=model.classes_[best],
                      probabilities={c: round(float(p), 3)
                                     for c, p in zip(model.classes_, probs)},
                      model_version=app.state.version)
