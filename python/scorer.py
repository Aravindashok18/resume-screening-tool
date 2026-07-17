"""
Ranks resumes against a job description using TF-IDF vectorization and cosine
similarity. Invoked as a subprocess by the Node API layer: reads a JSON
payload from stdin and writes a JSON array of scored results to stdout.

Input:  {"jobDescription": str, "resumes": [{"id": int|str, "text": str}, ...]}
Output: [{"id": ..., "score": float, "topTerms": [str, ...]}, ...] sorted desc by score
"""
import json
import sys

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def top_shared_terms(vectorizer, job_vector, resume_vector, limit=5):
    terms = vectorizer.get_feature_names_out()
    job_weights = job_vector.toarray()[0]
    resume_weights = resume_vector.toarray()[0]
    shared_scores = job_weights * resume_weights

    top_indices = shared_scores.argsort()[::-1]
    result = []
    for idx in top_indices:
        if shared_scores[idx] <= 0:
            break
        result.append(terms[idx])
        if len(result) >= limit:
            break
    return result


def score_resumes(job_description, resumes):
    if not job_description or not resumes:
        return []

    documents = [job_description] + [r["text"] for r in resumes]

    vectorizer = TfidfVectorizer(stop_words="english", max_features=5000, ngram_range=(1, 2))
    tfidf_matrix = vectorizer.fit_transform(documents)

    job_vector = tfidf_matrix[0:1]
    resume_vectors = tfidf_matrix[1:]

    similarities = cosine_similarity(job_vector, resume_vectors)[0]

    results = []
    for resume, similarity, row_idx in zip(resumes, similarities, range(resume_vectors.shape[0])):
        results.append(
            {
                "id": resume["id"],
                "score": round(float(similarity), 4),
                "topTerms": top_shared_terms(vectorizer, job_vector, resume_vectors[row_idx]),
            }
        )

    results.sort(key=lambda r: r["score"], reverse=True)
    return results


def main():
    raw = sys.stdin.read()
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        print(json.dumps({"error": f"Invalid JSON input: {exc}"}), file=sys.stderr)
        sys.exit(1)

    job_description = payload.get("jobDescription", "")
    resumes = payload.get("resumes", [])

    results = score_resumes(job_description, resumes)
    print(json.dumps(results))


if __name__ == "__main__":
    main()
