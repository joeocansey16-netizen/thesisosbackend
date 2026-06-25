import os
import shutil
import uuid

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.services.chunking import chunk_pdf

router = APIRouter()

UPLOAD_DIR = "/tmp/thesisos_uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# In-memory evidence store for the MVP — swap for Supabase (pgvector table)
# once embeddings/search-by-similarity are needed. For now, exact chunk_id
# lookup is all citation verification requires.
_EVIDENCE_LIBRARY: dict[str, dict] = {}  # chunk_id -> chunk


@router.post("/upload")
async def upload_pdf(
    project_id: str = Form(...),
    source_label: str = Form(..., description="e.g. 'Aker & Mbiti (2021)'"),
    file: UploadFile = File(...),
):
    """Step 4: upload a PDF. Step 5: immediately chunk it into the evidence library."""
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    temp_path = os.path.join(UPLOAD_DIR, f"{uuid.uuid4()}.pdf")
    with open(temp_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    try:
        chunks = chunk_pdf(temp_path, source_label=source_label)
    finally:
        os.remove(temp_path)

    for chunk in chunks:
        chunk["project_id"] = project_id
        _EVIDENCE_LIBRARY[chunk["chunk_id"]] = chunk

    return {
        "project_id": project_id,
        "source_label": source_label,
        "chunks_created": len(chunks),
        "chunks": chunks,
    }


@router.get("/library/{project_id}")
def get_evidence_library(project_id: str):
    """Returns every chunk for a project — what step 5 builds toward."""
    chunks = [c for c in _EVIDENCE_LIBRARY.values() if c["project_id"] == project_id]
    return {"project_id": project_id, "total_chunks": len(chunks), "chunks": chunks}


@router.get("/chunk/{chunk_id}")
def get_chunk(chunk_id: str):
    """Used by the citation verification step — confirms a chunk_id is real."""
    chunk = _EVIDENCE_LIBRARY.get(chunk_id)
    if not chunk:
        raise HTTPException(status_code=404, detail="Chunk not found — citation invalid")
    return chunk


def _get_chunks_for_project(project_id: str) -> list[dict]:
    """Internal helper, used by the paragraphs router."""
    return [c for c in _EVIDENCE_LIBRARY.values() if c["project_id"] == project_id]


def _lookup_chunk(chunk_id: str) -> dict | None:
    """Internal helper for citation verification, used by the paragraphs router."""
    return _EVIDENCE_LIBRARY.get(chunk_id)
