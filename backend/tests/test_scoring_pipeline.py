import app.services.scoring_pipeline as pipeline_module
from app.db.models import Job, Resume
from app.services.scoring_pipeline import score_job_resumes
from app.services.semantic_scorer import SemanticScoreResult


class FakeVectorStore:
    def add_documents(self, docs, ids):
        pass


def fake_get_similarities(store, job_description, job_id, top_k):
    return {1: 0.9, 2: 0.4}


def fake_semantic_scorer(job_description, resume_text):
    return SemanticScoreResult(
        score=80.0, rationale="Good match.", matched_skills=["python"], missing_skills=["aws"]
    )


def test_score_job_resumes_combines_vector_and_semantic(db_session, monkeypatch):
    job = Job(title="Engineer", description="Python role")
    db_session.add(job)
    db_session.commit()
    db_session.refresh(job)

    r1 = Resume(job_id=job.id, candidate_name="Alice", filename="a.txt", resume_text="Python dev")
    r2 = Resume(job_id=job.id, candidate_name="Bob", filename="b.txt", resume_text="Java dev")
    db_session.add_all([r1, r2])
    db_session.commit()
    db_session.refresh(r1)
    db_session.refresh(r2)

    # Force resume ids to match the fake similarity map regardless of DB autoincrement state.
    monkeypatch.setattr(
        pipeline_module,
        "get_similarities",
        lambda store, job_description, job_id, top_k: {r1.id: 0.9, r2.id: 0.4},
    )
    monkeypatch.setattr(pipeline_module, "upsert_resume", lambda *a, **k: None)

    score_job_resumes(
        db_session,
        job.title,
        job.description,
        job.id,
        [r1, r2],
        vector_store=FakeVectorStore(),
        semantic_scorer=fake_semantic_scorer,
    )

    assert r1.vector_similarity == 0.9
    assert r1.semantic_score == 80.0
    assert r1.match_score == round(0.6 * 0.9 + 0.4 * 0.8, 4)
    assert r1.matched_skills == ["python"]
    assert r1.missing_skills == ["aws"]

    assert r2.vector_similarity == 0.4
    assert r2.match_score == round(0.6 * 0.4 + 0.4 * 0.8, 4)
