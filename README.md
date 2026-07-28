# AI-Powered Resume Screening Platform

A RAG-based screening tool that ranks resumes against a job description using vector
similarity search plus GPT semantic scoring, with skill-gap analysis and explainable
match scores, so recruiters can shortlist candidates from a large pool of applications
instead of reading each one by hand.

## Stack

- **Backend:** Python, FastAPI, SQLAlchemy, PostgreSQL
- **RAG pipeline:** LangChain, OpenAI API (embeddings + GPT structured scoring), Pinecone
- **Frontend:** React, TypeScript, Vite

## Architecture

```
backend/    FastAPI app. Parses uploaded resumes, embeds them with OpenAI embeddings,
            upserts into Pinecone (via LangChain), retrieves cosine similarity against
            the job description, then runs a GPT structured-output call for semantic
            scoring, rationale, and skill-gap analysis. Job/resume records and computed
            scores are persisted in PostgreSQL.
frontend/   React + TypeScript UI — create a job posting, bulk-upload resumes, and
            review ranked candidates with an explainability breakdown per match.
```

### Scoring pipeline

For each uploaded resume:

1. Parse text from the uploaded `.pdf` (via `pypdf`) or `.txt` file.
2. Embed the resume with `OpenAIEmbeddings` and upsert it into Pinecone through
   `langchain_pinecone.PineconeVectorStore`, tagged with the job id.
3. Query Pinecone for cosine similarity between the job description and every
   resume upserted for that job.
4. Call `ChatOpenAI` (via LangChain, structured output) once per resume to get a
   0-100 semantic fit score, a one-to-two sentence rationale, and lists of
   matched vs. missing skills relative to the job description.
5. Combine both signals into a final weighted match score
   (`VECTOR_SCORE_WEIGHT * vector_similarity + SEMANTIC_SCORE_WEIGHT * (semantic_score / 100)`,
   configurable via env vars).

## Features

- Bulk resume upload (`.pdf` / `.txt`), ranked by weighted match score
- Vector similarity search over a Pinecone index, namespaced per job
- GPT-based semantic scoring with an explainable rationale per candidate
- Skill-gap analysis: matched vs. missing skills relative to the job description

## Getting started

### 1. Backend (FastAPI)

```bash
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env    # fill in DATABASE_URL, OPENAI_API_KEY, PINECONE_API_KEY
python -m app.db.init_db   # creates tables in Postgres
uvicorn app.main:app --reload
```

Requires a running PostgreSQL instance (`DATABASE_URL` in `.env`) and a Pinecone
account (the serverless index is created automatically on first run if it doesn't
already exist).

### 2. Frontend

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

### Running the tests

```bash
cd backend
source venv/bin/activate
pip install -r requirements-dev.txt
pytest
```

Tests run against SQLite with the OpenAI/Pinecone calls mocked, so they don't require
real API keys or a running Postgres/Pinecone instance.

## API overview

| Area    | Endpoints |
|---------|-----------|
| Jobs    | `POST /api/jobs`, `GET /api/jobs`, `GET /api/jobs/:id`, `DELETE /api/jobs/:id` |
| Resumes | `POST /api/jobs/:jobId/resumes` (multipart upload, triggers RAG scoring), `GET /api/jobs/:jobId/resumes` (ranked results), `GET /api/resumes/:id` |
