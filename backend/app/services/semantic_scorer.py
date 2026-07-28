from typing import List

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

from app.core.config import get_settings


class SemanticScoreResult(BaseModel):
    score: float = Field(ge=0, le=100, description="0-100 fit score")
    rationale: str = Field(description="One or two sentence explanation of the score")
    matched_skills: List[str] = Field(default_factory=list)
    missing_skills: List[str] = Field(default_factory=list)


_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are an expert technical recruiter. Score how well a candidate's resume "
            "matches a job description on a 0-100 scale, explain the score in one or two "
            "sentences, and list the skills from the job description that are clearly "
            "matched versus missing in the resume.",
        ),
        ("human", "Job description:\n{job_description}\n\nResume:\n{resume_text}"),
    ]
)


def score_resume_semantically(job_description: str, resume_text: str) -> SemanticScoreResult:
    settings = get_settings()
    llm = ChatOpenAI(
        model=settings.openai_chat_model, api_key=settings.openai_api_key, temperature=0
    )
    chain = _PROMPT | llm.with_structured_output(SemanticScoreResult)
    return chain.invoke({"job_description": job_description, "resume_text": resume_text})
