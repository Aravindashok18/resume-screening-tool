from typing import Callable, List, Optional

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.models import Resume
from app.services.semantic_scorer import SemanticScoreResult, score_resume_semantically
from app.services.vector_store import get_similarities, get_vector_store, upsert_resume


def score_job_resumes(
    db: Session,
    job_title: str,
    job_description: str,
    job_id: int,
    resumes: List[Resume],
    vector_store=None,
    semantic_scorer: Optional[Callable[[str, str], SemanticScoreResult]] = None,
) -> None:
    """RAG scoring pipeline: embeds + upserts each resume into Pinecone, pulls
    cosine similarity against the job description, runs a GPT semantic scoring
    pass for explainability/skill-gap analysis, and combines both into a single
    weighted match score."""
    settings = get_settings()
    store = vector_store if vector_store is not None else get_vector_store()
    scorer = semantic_scorer if semantic_scorer is not None else score_resume_semantically

    for resume in resumes:
        upsert_resume(store, resume.id, job_id, resume.candidate_name, resume.resume_text)

    similarities = get_similarities(
        store, job_description, job_id, top_k=max(len(resumes) * 4, 20)
    )

    for resume in resumes:
        vector_similarity = similarities.get(resume.id, 0.0)
        semantic = scorer(job_description, resume.resume_text)
        match_score = round(
            settings.vector_score_weight * vector_similarity
            + settings.semantic_score_weight * (semantic.score / 100),
            4,
        )

        resume.vector_similarity = round(vector_similarity, 4)
        resume.semantic_score = semantic.score
        resume.match_score = match_score
        resume.rationale = semantic.rationale
        resume.matched_skills = semantic.matched_skills
        resume.missing_skills = semantic.missing_skills

    db.commit()
