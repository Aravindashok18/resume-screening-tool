from typing import List

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.db.base import get_db
from app.db.models import Job, Resume
from app.schemas.resume import ResumeDetail, ResumeSummary, UploadResumesResponse
from app.services.pdf_parser import parse_resume_file
from app.services.scoring_pipeline import score_job_resumes

router = APIRouter(prefix="/api", tags=["resumes"])


@router.post("/jobs/{job_id}/resumes", response_model=UploadResumesResponse, status_code=201)
async def upload_resumes(
    job_id: int, resumes: List[UploadFile] = File(...), db: Session = Depends(get_db)
):
    job = db.get(Job, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    if not resumes:
        raise HTTPException(status_code=400, detail="At least one resume file is required")

    created: List[Resume] = []
    for file in resumes:
        parsed = await parse_resume_file(file)
        resume = Resume(
            job_id=job_id,
            candidate_name=parsed.candidate_name,
            filename=parsed.filename,
            resume_text=parsed.text,
        )
        db.add(resume)
        created.append(resume)
    db.commit()
    for resume in created:
        db.refresh(resume)

    score_job_resumes(db, job.title, job.description, job_id, created)

    return UploadResumesResponse(uploaded=len(created), scored=created)


@router.get("/jobs/{job_id}/resumes", response_model=List[ResumeSummary])
def list_resumes_for_job(job_id: int, db: Session = Depends(get_db)):
    return (
        db.query(Resume)
        .filter(Resume.job_id == job_id)
        .order_by(Resume.match_score.desc())
        .all()
    )


@router.get("/resumes/{resume_id}", response_model=ResumeDetail)
def get_resume(resume_id: int, db: Session = Depends(get_db)):
    resume = db.get(Resume, resume_id)
    if resume is None:
        raise HTTPException(status_code=404, detail="Resume not found")
    return resume
