from functools import lru_cache
from typing import Dict

from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_pinecone import PineconeVectorStore
from pinecone import Pinecone, ServerlessSpec

from app.core.config import get_settings

# Matches OpenAI's text-embedding-3-small output size.
EMBEDDING_DIMENSION = 1536


def _ensure_index(pc: Pinecone, index_name: str) -> None:
    settings = get_settings()
    existing = {idx["name"] for idx in pc.list_indexes()}
    if index_name not in existing:
        pc.create_index(
            name=index_name,
            dimension=EMBEDDING_DIMENSION,
            metric="cosine",
            spec=ServerlessSpec(cloud=settings.pinecone_cloud, region=settings.pinecone_region),
        )


@lru_cache
def get_vector_store() -> PineconeVectorStore:
    settings = get_settings()
    pc = Pinecone(api_key=settings.pinecone_api_key)
    _ensure_index(pc, settings.pinecone_index_name)
    index = pc.Index(settings.pinecone_index_name)
    embeddings = OpenAIEmbeddings(
        model=settings.openai_embedding_model, api_key=settings.openai_api_key
    )
    return PineconeVectorStore(index=index, embedding=embeddings, text_key="text")


def upsert_resume(
    store: PineconeVectorStore, resume_id: int, job_id: int, candidate_name: str, text: str
) -> None:
    doc = Document(
        page_content=text,
        metadata={"job_id": job_id, "resume_id": resume_id, "candidate_name": candidate_name},
    )
    store.add_documents([doc], ids=[f"resume-{resume_id}"])


def get_similarities(
    store: PineconeVectorStore, job_description: str, job_id: int, top_k: int
) -> Dict[int, float]:
    """Cosine similarity between the job description and each resume already
    upserted for this job, keyed by resume id."""
    results = store.similarity_search_with_score(
        query=job_description, k=top_k, filter={"job_id": job_id}
    )
    similarities: Dict[int, float] = {}
    for doc, score in results:
        resume_id = doc.metadata.get("resume_id")
        if resume_id is not None:
            similarities[int(resume_id)] = float(score)
    return similarities
