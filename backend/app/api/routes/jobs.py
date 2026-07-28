from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db.base import get_db
from app.db.models import Job, Resume
from app.schemas.job import JobCreate, JobDetail, JobSummary

router = APIRouter(prefix="/api/jobs", tags=["jobs"])


@router.post("", response_model=JobDetail, status_code=201)
def create_job(payload: JobCreate, db: Session = Depends(get_db)):
    job = Job(title=payload.title, description=payload.description)
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


@router.get("", response_model=List[JobSummary])
def list_jobs(db: Session = Depends(get_db)):
    rows = (
        db.query(Job.id, Job.title, Job.created_at, func.count(Resume.id).label("resume_count"))
        .outerjoin(Resume, Resume.job_id == Job.id)
        .group_by(Job.id)
        .order_by(Job.created_at.desc())
        .all()
    )
    return [
        JobSummary(id=r.id, title=r.title, created_at=r.created_at, resume_count=r.resume_count)
        for r in rows
    ]


@router.get("/{job_id}", response_model=JobDetail)
def get_job(job_id: int, db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.delete("/{job_id}")
def delete_job(job_id: int, db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    db.delete(job)
    db.commit()
    return {"message": "Job deleted"}
