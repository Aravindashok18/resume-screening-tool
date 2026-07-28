from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict


class ResumeSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    candidate_name: str
    filename: str
    vector_similarity: Optional[float] = None
    semantic_score: Optional[float] = None
    match_score: Optional[float] = None
    rationale: Optional[str] = None
    matched_skills: Optional[List[str]] = None
    missing_skills: Optional[List[str]] = None
    created_at: datetime


class ResumeDetail(ResumeSummary):
    job_id: int
    resume_text: str


class UploadResumesResponse(BaseModel):
    uploaded: int
    scored: List[ResumeSummary]
