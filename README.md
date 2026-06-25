# ThesisOS backend — MVP 1.0

FastAPI backend implementing the 7-step ThesisOS MVP:

1. Create project
2. Select methodology
3. Search papers (OpenAlex — real API, never LLM-recalled)
4. Upload PDFs
5. Build evidence library (page + paragraph tagged chunks)
6. Generate paragraphs (Claude API, every sentence tagged to a chunk_id)
7. Track every sentence to its source (code verifies citations, not Claude)

## Local setup

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env   # then fill in your real keys
export $(cat .env | xargs)   # or use a tool like python-dotenv / direnv
uvicorn app.main:app --reload
```

Visit `http://localhost:8000/docs` for interactive API docs (Swagger UI).

## Endpoints

| Step | Method | Path |
|---|---|---|
| 1–2 | POST | `/projects` |
| 1–2 | GET | `/projects/{project_id}` |
| 3 | GET | `/papers/search?q=...` |
| 4–5 | POST | `/evidence/upload` (multipart: project_id, source_label, file) |
| 5 | GET | `/evidence/library/{project_id}` |
| 6–7 | POST | `/paragraphs/generate` (json: project_id, prompt) |

## Deploying to Render (free tier)

1. Push this `backend/` folder to a GitHub repo.
2. On [render.com](https://render.com), create a new **Web Service** from that repo, choose the **Free** instance type. Render will detect `render.yaml` automatically.
3. In the Render dashboard, set the environment variables: `ANTHROPIC_API_KEY`, `SUPABASE_URL`, `SUPABASE_SERVICE_KEY`, `OPENALEX_CONTACT_EMAIL`, `FRONTEND_URL`.
4. Deploy. Render gives you a live HTTPS URL — use that as your frontend's API base URL.

Note: free Render web services spin down after 15 minutes of inactivity and take 30-60 seconds to wake on the next request. Fine for solo development; only matters if you're live-demoing to someone at an odd hour.

## Known limitations (by design, for this MVP pass)

- **In-memory storage** — `_PROJECTS` and `_EVIDENCE_LIBRARY` are plain Python dicts, not yet wired to Supabase. They reset every time the server restarts. This is intentional for now: both are isolated behind small functions (`_get_chunks_for_project`, `_lookup_chunk`, etc.) specifically so swapping in real Supabase calls later is a contained change, not a rewrite.
- **No themes, conflict detection, or gap analysis yet** — deliberately out of scope for this MVP pass; they read from the same evidence library this code builds, so they're additive later.
- **No Zotero sync, no DOCX/PDF export yet** — same reasoning, staged for later.
- **Paragraph splitting heuristic** — PDF chunking uses PyMuPDF's block-level text extraction. This works well for most Word/LaTeX-exported academic PDFs, but a scanned or unusually-formatted PDF may chunk imperfectly. Worth spot-checking the evidence library after uploading a new source.

## Cost

- Hosting (Render + Vercel + Supabase): $0
- Claude API: usage-based. Roughly $0.03 per generated paragraph, ~$1 per chapter, $3–7 for a full thesis draft on Claude Sonnet.
