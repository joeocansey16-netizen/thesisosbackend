"""
Citation verification: step 7, "track every sentence to its source".

This is deliberately plain code with zero LLM calls. Claude can mis-cite;
this function is the safety net that catches it before the user ever
trusts a sentence.
"""


def verify_citations(sentences: list[dict], chunk_lookup) -> list[dict]:
    """
    For each generated sentence, check every cited chunk_id actually exists.

    `chunk_lookup` is a callable: chunk_id -> chunk dict | None
    (wired to the real evidence library in the router).

    Returns the same sentences, each annotated with:
    - verified: bool — True only if ALL cited chunk_ids resolve to real chunks
    - sources: the real chunk metadata for citations that did resolve
    - invalid_chunk_ids: any cited ids that did NOT resolve (red flag if non-empty)
    """
    verified_sentences = []

    for sentence in sentences:
        chunk_ids = sentence.get("chunk_ids", [])
        sources = []
        invalid_ids = []

        for chunk_id in chunk_ids:
            chunk = chunk_lookup(chunk_id)
            if chunk is None:
                invalid_ids.append(chunk_id)
            else:
                sources.append({
                    "chunk_id": chunk_id,
                    "source_label": chunk["source_label"],
                    "page": chunk["page"],
                    "paragraph": chunk["paragraph"],
                    "text": chunk["text"],
                })

        verified_sentences.append({
            "text": sentence["text"],
            "verified": len(invalid_ids) == 0 and len(chunk_ids) > 0,
            "sources": sources,
            "invalid_chunk_ids": invalid_ids,
        })

    return verified_sentences


def coverage_summary(verified_sentences: list[dict]) -> dict:
    """Simple, honest stats — no inflated 'hallucination risk' framing."""
    total = len(verified_sentences)
    verified = sum(1 for s in verified_sentences if s["verified"])
    return {
        "total_sentences": total,
        "verified_sentences": verified,
        "citation_verification_rate": round(verified / total, 2) if total else 0.0,
    }
