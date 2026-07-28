def test_create_and_list_jobs(client):
    resp = client.post(
        "/api/jobs", json={"title": "Backend Engineer", "description": "Python, FastAPI, SQL"}
    )
    assert resp.status_code == 201
    job = resp.json()
    assert job["title"] == "Backend Engineer"

    resp = client.get("/api/jobs")
    assert resp.status_code == 200
    jobs = resp.json()
    assert len(jobs) == 1
    assert jobs[0]["resume_count"] == 0


def test_get_missing_job_404(client):
    resp = client.get("/api/jobs/999")
    assert resp.status_code == 404


def test_delete_job(client):
    resp = client.post("/api/jobs", json={"title": "X", "description": "Y"})
    job_id = resp.json()["id"]

    resp = client.delete(f"/api/jobs/{job_id}")
    assert resp.status_code == 200

    resp = client.get(f"/api/jobs/{job_id}")
    assert resp.status_code == 404
