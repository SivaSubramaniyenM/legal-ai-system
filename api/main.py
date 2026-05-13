from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
import shutil
import os

from ingestion.extractor import extract_text_from_pdf, extract_from_image
from ingestion.structurer import structure_document
from retrieval.vector_store import index_document, query as vector_query
from generation.drafter import generate_draft
from feedback.edit_loop import process_operator_edit

app = FastAPI(title="Pearson Specter Litt — Legal AI System")

UPLOAD_DIR = "./data/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


class QueryRequest(BaseModel):
    query: str
    n_results: int = 5


class DraftRequest(BaseModel):
    query: str
    n_results: int = 5


class EditFeedback(BaseModel):
    original_draft: str
    edited_draft: str


# ── Stage 1: ingest a document ──────────────────────────────────────────────

@app.post("/ingest")
async def ingest_document(file: UploadFile = File(...)):
    ext = os.path.splitext(file.filename)[-1].lower()
    if ext not in [".pdf", ".png", ".jpg", ".jpeg", ".tiff"]:
        raise HTTPException(status_code=400, detail="Unsupported file type")

    save_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(save_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    if ext == ".pdf":
        extracted = extract_text_from_pdf(save_path)
    else:
        extracted = extract_from_image(save_path)

    structured = structure_document(extracted)
    index_document(structured)

    return {
        "message": "Document ingested and indexed.",
        "source": structured["source"],
        "extraction_method": structured["extraction_method"],
        "structured_fields": structured["structured_fields"],
        "preview": structured["raw_text"][:500]
    }


# ── Stage 2: retrieve relevant passages ─────────────────────────────────────

@app.post("/retrieve")
def retrieve(req: QueryRequest):
    passages = vector_query(req.query, n_results=req.n_results)
    return {"query": req.query, "passages": passages}


# ── Stage 3: generate grounded draft ────────────────────────────────────────

@app.post("/draft")
def draft(req: DraftRequest):
    passages = vector_query(req.query, n_results=req.n_results)
    if not passages:
        raise HTTPException(status_code=404, detail="No relevant passages found. Ingest documents first.")
    result = generate_draft(req.query, passages)
    return result


# ── Stage 4: submit operator edit → improve future drafts ───────────────────

@app.post("/feedback")
def feedback(edit: EditFeedback):
    result = process_operator_edit(edit.original_draft, edit.edited_draft)
    return result


@app.get("/")
def root():
    return {"status": "running", "service": "Pearson Specter Litt Legal AI"}
