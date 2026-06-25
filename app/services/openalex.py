"""
Paper discovery via OpenAlex.

Deliberately NOT a Claude call. Paper titles, authors, and DOIs must come
from a real bibliographic API — never from an LLM's memory, which can
fabricate plausible-looking but nonexistent papers.
"""
import httpx

from app.config import get_settings

OPENALEX_BASE_URL = "https://api.openalex.org/works"


class PaperResult(dict):
    """Lightweight typed dict for a search result, kept simple for the MVP."""


async def search_papers(query: str, limit: int = 25) -> list[dict]:
    settings = get_settings()
    params = {
        "search": query,
        "per_page": min(limit, 50),
        "sort": "cited_by_count:desc",
    }
    # OpenAlex's "polite pool" gives faster, more reliable responses if you
    # identify yourself via a mailto param — optional but recommended.
    if settings.openalex_contact_email:
        params["mailto"] = settings.openalex_contact_email

    async with httpx.AsyncClient(timeout=20.0) as client:
        response = await client.get(OPENALEX_BASE_URL, params=params)
        response.raise_for_status()
        data = response.json()

    results = []
    for work in data.get("results", []):
        results.append({
            "openalex_id": work.get("id"),
            "title": work.get("title"),
            "doi": work.get("doi"),
            "publication_year": work.get("publication_year"),
            "cited_by_count": work.get("cited_by_count"),
            "authors": [
                a["author"]["display_name"]
                for a in work.get("authorships", [])
                if a.get("author")
            ],
            "open_access_pdf_url": (work.get("open_access") or {}).get("oa_url"),
            "host_venue": (work.get("primary_location") or {}).get("source", {}).get("display_name")
                if work.get("primary_location") else None,
        })
    return results
