from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.routers.evidence import _get_chunks_for_project, _lookup_chunk
from app.services.composer import generate_paragraph
from app.services.verification import coverage_summary, verify_citations

router = APIRouter()


class ParagraphRequest(BaseModel):
    project_id: str
    prompt: str  # e.g. "the effect of telemedicine on rural healthcare access"


@router.post("/generate")
async def generate(payload: ParagraphRequest):
    """
    Step 6: generate a paragraph from real evidence.
    Step 7: verify every sentence's citation in code before returning it.
    """
    chunks = _get_chunks_for_project(payload.project_id)
    if not chunks:
        raise HTTPException(
            status_code=400,
            detail="No evidence chunks found for this project. Upload PDFs first (step 4/5).",
        )

    raw = await generate_paragraph(payload.prompt, chunks)
    verified_sentences = verify_citations(raw["sentences"], chunk_lookup=_lookup_chunk)
    summary = coverage_summary(verified_sentences)

    return {
        "project_id": payload.project_id,
        "prompt": payload.prompt,
        "sentences": verified_sentences,
        "coverage": summary,
    }
