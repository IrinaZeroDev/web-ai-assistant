from __future__ import annotations
import json
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from app.rag.pipeline import add_documents, collection_stats
from app.rag.chunker import load_jsonl

router = APIRouter()


class UploadResponse(BaseModel):
    chunks_added: int
    collection_size: int


@router.post("/upload", response_model=UploadResponse)
async def upload(file: UploadFile = File(...)) -> UploadResponse:
    content = await file.read()

    if file.filename.endswith(".jsonl"):
        lines = content.decode("utf-8").splitlines()
        docs = [json.loads(l) for l in lines if l.strip()]
    elif file.filename.endswith(".txt"):
        text = content.decode("utf-8")
        docs = [{"text": text, "source": file.filename, "title": file.filename}]
    else:
        raise HTTPException(status_code=400, detail="Поддерживаются только .jsonl и .txt файлы")

    added = add_documents(docs)
    stats = collection_stats()
    return UploadResponse(chunks_added=added, collection_size=stats["count"])


@router.get("/stats")
async def stats() -> dict:
    return collection_stats()
