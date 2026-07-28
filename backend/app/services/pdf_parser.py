import io
from typing import NamedTuple

from fastapi import UploadFile
from pypdf import PdfReader


class ParsedResume(NamedTuple):
    candidate_name: str
    filename: str
    text: str


def _strip_extension(filename: str) -> str:
    return filename.rsplit(".", 1)[0] if "." in filename else filename


async def parse_resume_file(file: UploadFile) -> ParsedResume:
    raw = await file.read()
    filename = file.filename or "resume.txt"

    if filename.lower().endswith(".pdf"):
        reader = PdfReader(io.BytesIO(raw))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    else:
        text = raw.decode("utf-8", errors="ignore")

    return ParsedResume(
        candidate_name=_strip_extension(filename),
        filename=filename,
        text=text,
    )
