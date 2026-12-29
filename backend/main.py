import os

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api import interventions, scores, team, webhooks
from backend.auth.auth import require_production_token, verify_token
from backend.db.database import init_db

# Initialize database tables on server startup
init_db()
require_production_token()

app = FastAPI(title="Cognitive Load Balancer API")

# CORS: explicit origins only. Wildcards are refused with credentials enabled.
default_origins = "http://localhost:3000,http://127.0.0.1:3000"
allowed_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", default_origins).split(",")
    if origin.strip() and origin.strip() != "*"
]
if not allowed_origins:
    allowed_origins = default_origins.split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

auth_dependency = [Depends(verify_token)]
app.include_router(scores.router, prefix="/scores", tags=["Scores"], dependencies=auth_dependency)
app.include_router(interventions.router, prefix="/interventions", tags=["Interventions"], dependencies=auth_dependency)
app.include_router(team.router, prefix="/team", tags=["Team"], dependencies=auth_dependency)
app.include_router(webhooks.router, prefix="/ws", tags=["WebSocket"])


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/")
def root():
    return {"message": "Cognitive Load Balancer API is running"}
