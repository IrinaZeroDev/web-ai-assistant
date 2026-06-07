from __future__ import annotations
import json
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from app.code_review.linter import lint_code
from app.llm.provider import stream_llm
from app.llm.prompts import CODE_REVIEW_PROMPT

router = APIRouter()


class ReviewRequest(BaseModel):
    code: str
    language: str = "html"


@router.post("/review")
async def review(req: ReviewRequest) -> StreamingResponse:
    lint_output = await lint_code(req.code, req.language)
    prompt = CODE_REVIEW_PROMPT.format(
        language=req.language,
        code=req.code,
        lint_output=lint_output,
    )

    async def event_stream():
        yield f"event: lint\ndata: {json.dumps({'result': lint_output}, ensure_ascii=False)}\n\n"

        async for token in stream_llm(prompt):
            yield f"data: {json.dumps({'token': token}, ensure_ascii=False)}\n\n"

        yield "data: [DONE]\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
