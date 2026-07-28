from datetime import datetime
from typing import List, Optional

from sqlalchemy import JSON, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.db.base import Base


class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(150))
    description: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

    resumes: Mapped[List["Resume"]] = relationship(
        back_populates="job", cascade="all, delete-orphan"
    )


class Resume(Base):
    __tablename__ = "resumes"

    id: Mapped[int] = mapped_column(primary_key=True)
    job_id: Mapped[int] = mapped_column(ForeignKey("jobs.id", ondelete="CASCADE"))
    candidate_name: Mapped[str] = mapped_column(String(150))
    filename: Mapped[str] = mapped_column(String(255))
    resume_text: Mapped[str] = mapped_column(Text)

    vector_similarity: Mapped[Optional[float]] = mapped_column(default=None)
    semantic_score: Mapped[Optional[float]] = mapped_column(default=None)
    match_score: Mapped[Optional[float]] = mapped_column(default=None)
    rationale: Mapped[Optional[str]] = mapped_column(Text, default=None)
    matched_skills: Mapped[Optional[list]] = mapped_column(JSON, default=None)
    missing_skills: Mapped[Optional[list]] = mapped_column(JSON, default=None)

    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

    job: Mapped["Job"] = relationship(back_populates="resumes")
