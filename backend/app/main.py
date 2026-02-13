from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .data_loader import load_catalog
from .models import RecommendationRequest
from .recommender import build_path

app = FastAPI(title="Learning Path Recommender")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

CATALOG = load_catalog()


@app.get("/api/health")
def health_check() -> dict:
    return {"status": "ok"}


@app.get("/api/catalog")
def get_catalog() -> dict:
    return {"courses": [course.dict() for course in CATALOG]}


@app.post("/api/recommendations")
def recommend_path(payload: RecommendationRequest) -> dict:
    response = build_path(CATALOG, payload.profile, payload.days)
    return {"recommendation": response.dict()}
