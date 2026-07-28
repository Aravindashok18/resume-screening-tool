from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import jobs, resumes
from app.core.config import get_settings

settings = get_settings()

app = FastAPI(title="AI-Powered Resume Screening Platform")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(jobs.router)
app.include_router(resumes.router)


@app.get("/health")
def health():
    return {"status": "ok"}
