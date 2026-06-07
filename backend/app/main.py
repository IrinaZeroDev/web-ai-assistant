from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api.routes import ask, review, upload

app = FastAPI(
    title="Web AI Assistant API",
    description="ИИ-ассистент для дисциплин web-разработки — кафедра ИСТ ДГТУ",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ask.router)
app.include_router(review.router)
app.include_router(upload.router)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok", "provider": settings.llm_provider}
