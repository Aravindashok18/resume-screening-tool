from unittest.mock import patch


def _fake_score_job_resumes(db, job_title, job_description, job_id, resumes, **kwargs):
    for resume in resumes:
        resume.vector_similarity = 0.82
        resume.semantic_score = 75.0
        resume.match_score = 0.79
        resume.rationale = "Strong overlap in required skills."
        resume.matched_skills = ["python", "fastapi"]
        resume.missing_skills = ["kubernetes"]
    db.commit()


def test_upload_requires_existing_job(client):
    resp = client.post(
        "/api/jobs/9999/resumes",
        files=[("resumes", ("a.txt", b"some text", "text/plain"))],
    )
    assert resp.status_code == 404


def test_upload_and_rank_resumes(client):
    job_resp = client.post(
        "/api/jobs", json={"title": "Backend Engineer", "description": "Python, FastAPI"}
    )
    job_id = job_resp.json()["id"]

    with patch("app.api.routes.resumes.score_job_resumes", side_effect=_fake_score_job_resumes):
        resp = client.post(
            f"/api/jobs/{job_id}/resumes",
            files=[("resumes", ("alice.txt", b"Python FastAPI SQL", "text/plain"))],
        )
    assert resp.status_code == 201
    body = resp.json()
    assert body["uploaded"] == 1
    assert body["scored"][0]["match_score"] == 0.79
    assert body["scored"][0]["candidate_name"] == "alice"

    resp = client.get(f"/api/jobs/{job_id}/resumes")
    assert resp.status_code == 200
    ranked = resp.json()
    assert ranked[0]["missing_skills"] == ["kubernetes"]

    resume_id = ranked[0]["id"]
    resp = client.get(f"/api/resumes/{resume_id}")
    assert resp.status_code == 200
    assert resp.json()["resume_text"] == "Python FastAPI SQL"
