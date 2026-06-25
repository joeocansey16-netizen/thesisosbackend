from fastapi import APIRouter, Query

from app.services.openalex import search_papers

router = APIRouter()


@router.get("/search")
async def search(q: str = Query(..., description="Search query, e.g. research topic"),
                  limit: int = Query(25, le=50)):
    """Step 3: search for real papers via OpenAlex. Never returns LLM-recalled results."""
    results = await search_papers(q, limit=limit)
    return {"query": q, "count": len(results), "results": results}
