"""
PDF chunking into evidence chunks tagged with page + paragraph number.

Pure code, no LLM. This is the data every downstream Claude call and every
citation-verification check is grounded against, so it has to be exact.
"""
import uuid

import pymupdf  # PyMuPDF, imported as `pymupdf`


def chunk_pdf(file_path: str, source_label: str) -> list[dict]:
    """
    Returns a list of evidence chunks, each tagged with:
    - chunk_id: unique id used by Claude to cite this exact passage
    - source_label: human-readable reference (e.g. author/year you supply)
    - page: 1-indexed page number
    - paragraph: 1-indexed paragraph number within that page
    - text: the actual paragraph text
    """
    doc = pymupdf.open(file_path)
    chunks: list[dict] = []

    for page_index, page in enumerate(doc, start=1):
        # Use PyMuPDF's block-level extraction rather than raw text + blank-line
        # splitting. Blocks are PDF-layout-aware (grouped by the actual visual
        # gaps in the document), so they hold up across PDFs from Word, LaTeX,
        # and most publisher export pipelines — blank-line splitting on raw
        # text does not, since whether a blank line survives extraction varies
        # by how the source PDF was generated.
        blocks = page.get_text("blocks")
        # Each block: (x0, y0, x1, y1, text, block_no, block_type)
        paragraph_index = 0
        for block in blocks:
            block_text = block[4]
            cleaned = " ".join(block_text.split())
            if len(cleaned) < 40:
                # Skip near-empty fragments (headers, page numbers, stray lines)
                continue
            paragraph_index += 1
            chunks.append({
                "chunk_id": str(uuid.uuid4()),
                "source_label": source_label,
                "page": page_index,
                "paragraph": paragraph_index,
                "text": cleaned,
            })

    doc.close()
    return chunks
