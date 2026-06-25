"""
Paragraph composer: Claude writes, tagging every sentence to a chunk_id.
Code (not Claude) verifies every tag afterward — see verify_citations().
"""
import json

import anthropic

from app.config import get_settings

SYSTEM_PROMPT = """You are an academic writing assistant. You will be given a list of \
evidence chunks, each with a chunk_id, source_label, page, and paragraph number, plus \
the chunk's text.

Write ONE academic paragraph (5-8 sentences) that answers the user's prompt using ONLY \
the evidence provided. Every single sentence must be tagged with the chunk_id(s) it is \
based on. Never cite a chunk_id that was not given to you. Never state something the \
evidence does not support — do not strengthen claims (e.g. evidence says "may be \
associated with" must not become "causes").

Respond with ONLY valid JSON, no preamble, no markdown fences, in this exact shape:
{
  "sentences": [
    {"text": "...", "chunk_ids": ["..."]},
    {"text": "...", "chunk_ids": ["...", "..."]}
  ]
}
"""


def _build_user_message(prompt: str, chunks: list[dict]) -> str:
    evidence_block = "\n\n".join(
        f"chunk_id: {c['chunk_id']}\n"
        f"source: {c['source_label']}, page {c['page']}, paragraph {c['paragraph']}\n"
        f"text: {c['text']}"
        for c in chunks
    )
    return f"Write a paragraph about: {prompt}\n\nEvidence available:\n\n{evidence_block}"


async def generate_paragraph(prompt: str, chunks: list[dict]) -> dict:
    settings = get_settings()
    client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)

    response = await client.messages.create(
        model=settings.claude_model,
        max_tokens=1000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": _build_user_message(prompt, chunks)}],
    )

    raw_text = "".join(block.text for block in response.content if block.type == "text")
    # Defensive cleanup in case the model wraps output in markdown fences anyway
    cleaned = raw_text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()

    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError as e:
        raise ValueError(f"Claude did not return valid JSON: {e}\nRaw output: {raw_text}")

    return parsed
