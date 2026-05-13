# Legal AI System — Pearson Specter Litt

An internal pipeline that ingests messy legal documents, extracts usable content, generates grounded case fact summaries, and improves over time from operator edits.

---

## Setup

**Prerequisites:** Python 3.10+, `tesseract-ocr` installed on your system.

```bash
# install tesseract (Ubuntu/Debian)
sudo apt install tesseract-ocr

# install python dependencies
pip install -r requirements.txt
```

Add your Anthropic API key to `.env`:
```
ANTHROPIC_API_KEY=your_key_here
```

---

## Generate Sample Documents

```bash
python data/generate_samples.py
```

This creates three test documents under `data/samples/`:
- `case_hartwell_v_donovan.pdf` — clean typed PDF
- `notice_marchetti_estate.pdf` — noisy scan-style PDF
- `handwritten_note_rhodes.png` — low-quality image simulating a handwritten memo

---

## Run the API

```bash
uvicorn api.main:app --reload
```

Open `http://localhost:8000/docs` for the interactive Swagger UI.

---

## API Endpoints

| Method | Endpoint | What it does |
|--------|----------|--------------|
| POST | `/ingest` | Upload a PDF or image — extracts, structures, and indexes it |
| POST | `/retrieve` | Query the vector store for relevant passages |
| POST | `/draft` | Generate a grounded Case Fact Summary |
| POST | `/feedback` | Submit an operator edit — system learns from it |

---

## Example Workflow

**1. Ingest a document**
```bash
curl -X POST http://localhost:8000/ingest \
  -F "file=@data/samples/case_hartwell_v_donovan.pdf"
```

**2. Generate a draft**
```bash
curl -X POST http://localhost:8000/draft \
  -H "Content-Type: application/json" \
  -d '{"query": "Summarize the Hartwell case facts"}'
```

**3. Submit operator feedback (simulated edit)**
```bash
curl -X POST http://localhost:8000/feedback \
  -H "Content-Type: application/json" \
  -d '{
    "original_draft": "The plaintiff filed a claim...",
    "edited_draft": "- Plaintiff filed a claim...\n- Defendant withdrew..."
  }'
```

**4. Re-run `/draft` — the next output will reflect the learned preference.**

---

## Project Structure

```
legal-ai-system/
├── ingestion/          # PDF/image extraction + field structuring
├── retrieval/          # Chunking + ChromaDB vector store
├── generation/         # Claude-powered grounded draft generation
├── feedback/           # Edit diff capture + preference learning
├── api/                # FastAPI endpoints
├── data/
│   ├── samples/        # Synthetic test documents
│   ├── preferences/    # Learned operator patterns (JSON)
│   └── chroma_store/   # Persisted vector index (auto-created)
```

See `ARCHITECTURE.md` for a full design walkthrough.
