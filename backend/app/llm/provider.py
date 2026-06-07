from __future__ import annotations
import httpx
from typing import AsyncIterator
from app.config import settings


async def stream_llm(prompt: str) -> AsyncIterator[str]:
    """Выбирает провайдера и стримит ответ по токенам."""
    provider = settings.llm_provider
    if provider == "gigachat":
        async for chunk in _stream_gigachat(prompt):
            yield chunk
    elif provider == "yandexgpt":
        async for chunk in _stream_yandexgpt(prompt):
            yield chunk
    else:
        async for chunk in _stream_ollama(prompt):
            yield chunk


# ── GigaChat ────────────────────────────────────────────────────────────────

_gigachat_token: str | None = None


async def _get_gigachat_token() -> str:
    global _gigachat_token
    if _gigachat_token:
        return _gigachat_token
    async with httpx.AsyncClient(verify=False) as client:
        resp = await client.post(
            "https://ngw.devices.sberbank.ru:9443/api/v2/oauth",
            headers={
                "Authorization": f"Basic {settings.gigachat_credentials}",
                "RqUID": "web-ai-assistant",
                "Content-Type": "application/x-www-form-urlencoded",
            },
            data={"scope": settings.gigachat_scope},
            timeout=15,
        )
        resp.raise_for_status()
        _gigachat_token = resp.json()["access_token"]
    return _gigachat_token


async def _stream_gigachat(prompt: str) -> AsyncIterator[str]:
    token = await _get_gigachat_token()
    payload = {
        "model": settings.gigachat_model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": True,
        "max_tokens": 2048,
    }
    async with httpx.AsyncClient(verify=False, timeout=120) as client:
        async with client.stream(
            "POST",
            "https://gigachat.devices.sberbank.ru/api/v1/chat/completions",
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
            json=payload,
        ) as resp:
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if line.startswith("data: ") and line != "data: [DONE]":
                    import json
                    data = json.loads(line[6:])
                    delta = data["choices"][0]["delta"].get("content", "")
                    if delta:
                        yield delta


# ── YandexGPT ───────────────────────────────────────────────────────────────

async def _stream_yandexgpt(prompt: str) -> AsyncIterator[str]:
    import json
    model_uri = f"gpt://{settings.yandex_folder_id}/{settings.yandex_model}"
    payload = {
        "modelUri": model_uri,
        "completionOptions": {"stream": True, "maxTokens": 2000, "temperature": 0.3},
        "messages": [{"role": "user", "text": prompt}],
    }
    headers = {
        "Authorization": f"Api-Key {settings.yandex_api_key}",
        "Content-Type": "application/json",
    }
    async with httpx.AsyncClient(timeout=120) as client:
        async with client.stream(
            "POST",
            "https://llm.api.cloud.yandex.net/foundationModels/v1/completionStream",
            headers=headers,
            json=payload,
        ) as resp:
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if line.strip():
                    data = json.loads(line)
                    text = (
                        data.get("result", {})
                        .get("alternatives", [{}])[0]
                        .get("message", {})
                        .get("text", "")
                    )
                    if text:
                        yield text


# ── Ollama (local fallback) ──────────────────────────────────────────────────

async def _stream_ollama(prompt: str) -> AsyncIterator[str]:
    import json
    payload = {"model": settings.ollama_model, "prompt": prompt, "stream": True}
    async with httpx.AsyncClient(timeout=120) as client:
        async with client.stream(
            "POST",
            f"{settings.ollama_base_url}/api/generate",
            json=payload,
        ) as resp:
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if line.strip():
                    data = json.loads(line)
                    if data.get("response"):
                        yield data["response"]
