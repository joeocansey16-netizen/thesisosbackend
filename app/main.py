import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import projects, papers, evidence, paragraphs

app = FastAPI(title="ThesisOS API", version="0.1.0")

# Comma-separated list of allowed origins. Set FRONTEND_URL on Render once
# your Vercel deployment has a URL, e.g. "https://thesisos.vercel.app".
allowed_origins = ["http://localhost:3000"]
if frontend_url := os.environ.get("FRONTEND_URL"):
    allowed_origins.append(frontend_url)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(projects.router, prefix="/projects", tags=["projects"])
app.include_router(papers.router, prefix="/papers", tags=["papers"])
app.include_router(evidence.router, prefix="/evidence", tags=["evidence"])
app.include_router(paragraphs.router, prefix="/paragraphs", tags=["paragraphs"])


@app.get("/health")
def health_check():
    return {"status": "ok"}
