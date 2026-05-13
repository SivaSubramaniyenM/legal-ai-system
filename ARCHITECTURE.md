# Architecture Overview

## Pipeline

```
Input Document (PDF / Image)
        │
        ▼
┌──────────────────┐
│  Stage 1: Ingest │  pdfplumber → pytesseract fallback
│  + Structure     │  regex field extraction → structured JSON
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Stage 2: Index  │  sentence-transformers (all-MiniLM-L6-v2)
│  + Retrieve      │  ChromaDB persistent store, top-K retrieval
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Stage 3: Draft  │  Claude Sonnet via Anthropic API
│  Generation      │  system prompt + evidence passages → grounded summary
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Stage 4: Edit   │  unified diff capture → Claude extracts pattern
│  Feedback Loop   │  pattern stored in preferences.json
│                  │  injected into system prompt on next run
└──────────────────┘
```

---

## Stage 1 — Document Processing

Two-path extraction:
- **pdfplumber** handles clean, text-layer PDFs. Fast and accurate.
- **pytesseract** (via pdf2image) is the fallback for scanned or image-based PDFs. DPI is set to 300 and a sharpen filter is applied before OCR to improve accuracy on noisy inputs.
- For standalone image files (PNG, JPEG, TIFF), OCR runs directly.

After extraction, a lightweight regex structurer pulls out known fields (case number, date, parties, court, judge). Fields that can't be found are explicitly set to `null` rather than guessed.

---

## Stage 2 — Retrieval

Documents are split into 500-word chunks with 100-word overlap to preserve context across chunk boundaries. Each chunk is embedded using `all-MiniLM-L6-v2` (a lightweight, fast sentence transformer). Embeddings and metadata are stored in a local persistent ChromaDB collection.

At query time, the top-K most semantically relevant chunks are returned. These become the evidence passed to the generation step — the LLM never sees the full document, only what retrieval surfaces.

---

## Stage 3 — Draft Generation

The system prompt explicitly restricts Claude to only use what's in the evidence passages. It instructs the model to flag gaps rather than fill them. Operator-learned preferences are appended to the base system prompt dynamically so they accumulate over time without hardcoding.

The draft output always ends with a `SOURCES USED` section listing which documents were drawn from — this makes grounding inspectable.

---

## Stage 4 — Improvement from Edits

When an operator submits an edited draft:
1. A unified diff is computed between original and edited versions.
2. The diff is sent to Claude with a prompt asking for a one-sentence reusable writing instruction.
3. That instruction is saved to `preferences.json`.
4. On the next `/draft` call, all saved preferences are injected into the system prompt.

This creates a real learning loop — the system's default behavior shifts based on actual operator feedback, not just a side-by-side comparison.

---

## Tradeoffs and Assumptions

- **Local embeddings over OpenAI embeddings** — keeps costs zero and doesn't require an extra API key. Trade-off is slightly lower retrieval quality on highly specialized legal terminology.
- **Simulated operator edits** — the `/feedback` endpoint works with real edits too, but for demo purposes edits can be manually crafted to show the learning loop clearly.
- **No database** — preferences are stored as flat JSON, which is fine at this scale. A production version would use Postgres or similar.
- **ChromaDB local persistence** — zero infrastructure overhead. Would swap for a hosted vector DB in production.
- **Draft type: Case Fact Summary** — chosen because it's clearly grounded (facts either exist in documents or they don't), easy to verify, and straightforward to show improvement from edits.
