# AI-Powered Resume Screening Tool

A screening tool that ranks resumes against a job description using TF-IDF vectorization and cosine similarity, so recruiters can shortlist candidates from a large pool of applications instead of reading each one by hand.

## Stack

- **Scoring engine:** Python, scikit-learn (`TfidfVectorizer`, cosine similarity)
- **API layer:** Node.js, Express, MySQL (mysql2), Multer, pdf-parse
- **Frontend:** React, React Router

## Architecture

```
frontend/   React UI — create a job posting, upload resumes, view ranked results
backend/    Express API — persists jobs/resumes in MySQL, extracts resume text,
            spawns the Python scorer as a subprocess for each batch of uploads
python/     Standalone TF-IDF + cosine similarity scorer, callable as a CLI
            (reads a JSON job/resume payload on stdin, writes ranked JSON to stdout)
```

The Node service layer stays framework-agnostic about the ML step: it hands the job description and extracted resume text to `python/scorer.py` over stdin/stdout and persists the returned score and top matching terms per resume.

## Features

- TF-IDF + cosine similarity ranking of resumes against a job description, with the top shared terms surfaced per candidate for explainability
- Upload multiple `.txt` or `.pdf` resumes at once; text is extracted server-side and persisted alongside the computed match score
- MySQL-backed job postings and resumes, with results sorted by match score
- React UI for creating job postings, uploading resumes, and reviewing ranked candidates

## Getting started

### 1. Python scorer

```bash
cd python
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

### 2. Database + backend

```bash
cd backend
cp .env.example .env    # fill in DB credentials and PYTHON_BIN (path to the venv's python3)
npm install
npm run migrate          # creates the database and applies db/schema.sql
npm run dev
```

### 3. Frontend

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

## API overview

| Area    | Endpoints |
|---------|-----------|
| Jobs    | `POST /api/jobs`, `GET /api/jobs`, `GET /api/jobs/:id`, `DELETE /api/jobs/:id` |
| Resumes | `POST /api/jobs/:jobId/resumes` (multipart upload, triggers scoring), `GET /api/jobs/:jobId/resumes` (ranked results), `GET /api/resumes/:id` |
