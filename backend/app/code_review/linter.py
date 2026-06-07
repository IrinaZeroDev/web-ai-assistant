from __future__ import annotations
import asyncio
import json
import tempfile
from pathlib import Path


async def _run(cmd: list[str], stdin: str | None = None) -> tuple[int, str]:
    proc = await asyncio.create_subprocess_exec(
        *cmd,
        stdin=asyncio.subprocess.PIPE if stdin else None,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT,
    )
    stdout, _ = await proc.communicate(stdin.encode() if stdin else None)
    return proc.returncode, stdout.decode(errors="replace")


async def lint_html(code: str) -> str:
    with tempfile.NamedTemporaryFile(suffix=".html", mode="w", delete=False, encoding="utf-8") as f:
        f.write(code)
        tmp = f.name
    try:
        _, output = await _run(["html-validate", "--formatter", "json", tmp])
        try:
            data = json.loads(output)
            messages = data[0].get("messages", []) if data else []
            if not messages:
                return "Ошибок не найдено."
            lines = [f"Строка {m['line']}: [{m['ruleId']}] {m['message']}" for m in messages]
            return "\n".join(lines)
        except (json.JSONDecodeError, KeyError, IndexError):
            return output.strip() or "Ошибок не найдено."
    finally:
        Path(tmp).unlink(missing_ok=True)


async def lint_css(code: str) -> str:
    with tempfile.NamedTemporaryFile(suffix=".css", mode="w", delete=False, encoding="utf-8") as f:
        f.write(code)
        tmp = f.name
    try:
        _, output = await _run([
            "stylelint", tmp,
            "--config", '{"extends":"stylelint-config-standard"}',
            "--formatter", "json",
        ])
        try:
            data = json.loads(output)
            warnings = data[0].get("warnings", []) if data else []
            if not warnings:
                return "Ошибок не найдено."
            lines = [f"Строка {w['line']}: [{w['rule']}] {w['text']}" for w in warnings]
            return "\n".join(lines)
        except (json.JSONDecodeError, KeyError, IndexError):
            return output.strip() or "Ошибок не найдено."
    finally:
        Path(tmp).unlink(missing_ok=True)


async def lint_code(code: str, language: str) -> str:
    lang = language.lower()
    if lang == "html":
        return await lint_html(code)
    if lang == "css":
        return await lint_css(code)
    return "Линтер для данного языка не подключён."
