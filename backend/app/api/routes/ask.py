from __future__ import annotations
import json
import asyncio
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from app.rag.pipeline import retrieve, build_prompt
from app.llm.provider import stream_llm

router = APIRouter()


class AskRequest(BaseModel):
    question: str
    history: list[dict] = []


@router.post("/ask")
async def ask(req: AskRequest) -> StreamingResponse:
    chunks = retrieve(req.question)
    prompt = build_prompt(req.question, chunks)

    sources = [
        {"title": c["title"] or c["source"], "source": c["source"], "score": round(c["score"], 3)}
        for c in chunks
    ]

    async def event_stream():
        # отправляем источники первым событием
        yield f"event: sources\ndata: {json.dumps(sources, ensure_ascii=False)}\n\n"

        # стримим токены
        async for token in stream_llm(prompt):
            payload = json.dumps({"token": token}, ensure_ascii=False)
            yield f"data: {payload}\n\n"

        yield "data: [DONE]\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
