from __future__ import annotations
import re
from pathlib import Path
from typing import Iterable
from app.config import settings


def _split_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    """Рекурсивное разбиение по абзацам → предложениям → символам."""
    separators = ["\n\n", "\n", ". ", " ", ""]
    for sep in separators:
        parts = text.split(sep) if sep else list(text)
        chunks: list[str] = []
        current = ""
        for part in parts:
            candidate = (current + sep + part).strip() if current else part.strip()
            if len(candidate) <= chunk_size:
                current = candidate
            else:
                if current:
                    chunks.append(current)
                current = part.strip()
        if current:
            chunks.append(current)

        # добавляем overlap
        result: list[str] = []
        for i, chunk in enumerate(chunks):
            if i > 0 and overlap > 0:
                prev_tail = chunks[i - 1][-overlap:]
                chunk = prev_tail + " " + chunk
            result.append(chunk[:chunk_size])
        return result
    return [text]


def chunk_text(text: str) -> list[str]:
    return _split_text(text, settings.chunk_size, settings.chunk_overlap)


def chunk_documents(docs: Iterable[dict]) -> list[dict]:
    """Принимает список {'text': ..., 'source': ..., 'title': ...}, возвращает чанки."""
    result = []
    for doc in docs:
        for i, chunk in enumerate(chunk_text(doc["text"])):
            result.append({
                "text": chunk,
                "source": doc.get("source", ""),
                "title": doc.get("title", ""),
                "chunk_id": i,
            })
    return result


def load_jsonl(path: str | Path) -> list[dict]:
    import json
    records = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records
