#!/usr/bin/env python3
"""Extract project-memory knowledge with OpenRouter.

This script is intended for privacy-safe project memory notes, not raw CAD
notes. It sends selected Markdown files to OpenRouter using a stable,
cache-friendly prompt prefix and writes structured JSON plus a Markdown summary.

The API key is read from the environment or from `pilot_911_dv/.env`; it is
never written to outputs.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests


PROJECT_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_ROOT = Path(__file__).resolve().parents[2]
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.append(str(WORKSPACE_ROOT))
from pilot_911_dv.src.caching.normalizer import DeterministicSerializer

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "deepseek/deepseek-v4-pro"


SYSTEM_PROMPT = """You are a research-memory extraction assistant for the pilot_911_dv project.

Stable project rules:
- Treat all 911/CAD outcomes as reported calls for service, not true incidence.
- Do not make unsupported causal claims.
- Do not request or reproduce raw 911/CAD notes.
- Convert source material into concise, reusable research memory.
- Separate literature anchors, hypotheses, evidence, caveats, and next tasks.
- Use language suitable for Obsidian knowledge notes.
- Prefer "operational stress", "measurement friction", "reported-call measure",
  "event-window comparison", and "requires stronger design".
- Avoid "proof", "true behavioral effect", "caused DV", and "DV incidence".

Return strict JSON with these keys:
{
  "anchor_title": string,
  "source_type": string,
  "central_frame": string,
  "key_claims": [string],
  "project_connections": [string],
  "hypotheses": [string],
  "measurement_implications": [string],
  "caveats": [string],
  "next_experiment_suggestions": [string],
  "memory_note_markdown": string
}
"""


def now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def load_env_key() -> str | None:
    for name in ["OpenrouterAPI", "OPENROUTER_API_KEY"]:
        if os.environ.get(name):
            return os.environ[name]
    env_path = PROJECT_ROOT / ".env"
    if not env_path.exists():
        return None
    for line in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        if key.strip() in {"OpenrouterAPI", "OPENROUTER_API_KEY"}:
            return value.strip().strip('"').strip("'")
    return None


def read_inputs(paths: list[Path]) -> str:
    parts: list[str] = []
    for path in paths:
        text = path.read_text(encoding="utf-8", errors="ignore")
        clean_text = DeterministicSerializer.canonical_prompt(text)
        parts.append(f"\n\n--- SOURCE: {path.as_posix()} ---\n{clean_text}")
    return "".join(parts).strip()


def parse_json_object(text: str) -> dict[str, Any]:
    if text is None:
        raise ValueError("OpenRouter response message had no content")
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?", "", cleaned).strip()
        cleaned = re.sub(r"```$", "", cleaned).strip()
    match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
    if match:
        cleaned = match.group(0)
    return json.loads(cleaned)


def call_openrouter(api_key: str, model: str, user_text: str, max_tokens: int) -> tuple[dict[str, Any], dict[str, Any]]:
    clean_sys = DeterministicSerializer.canonical_prompt(SYSTEM_PROMPT)
    clean_user = DeterministicSerializer.canonical_prompt(
        "Extract a durable research-memory note from the following source notes. "
        "Keep it concise and project-actionable.\n\n"
        f"{user_text}"
    )
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": clean_sys},
            {"role": "user", "content": clean_user},
        ],
        "temperature": 0,
        "max_tokens": max_tokens,
        "provider": {
            "order": ["DeepSeek"],
            "allow_fallbacks": False,
        },
        "response_format": {"type": "json_object"},
    }

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://local/pilot_911_dv",
        "X-Title": "pilot_911_dv_memory_extraction",
    }
    response = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=180)
    response.raise_for_status()
    raw = response.json()
    message = raw["choices"][0].get("message", {})
    content = message.get("content")
    if content is None and isinstance(message.get("reasoning"), str):
        content = message.get("reasoning")
    if content is None:
        sanitized = {
            "id": raw.get("id"),
            "model": raw.get("model"),
            "choices_message_keys": sorted(message.keys()),
            "finish_reason": raw["choices"][0].get("finish_reason"),
            "usage": raw.get("usage", {}),
        }
        raise ValueError(f"OpenRouter response had no parseable content: {json.dumps(sanitized)}")
    return parse_json_object(content), raw.get("usage", {})


def write_outputs(result: dict[str, Any], usage: dict[str, Any], output_json: Path, output_md: Path, model: str) -> None:
    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_md.parent.mkdir(parents=True, exist_ok=True)
    wrapped = {
        "created_at_utc": now_utc(),
        "model": model,
        "provider_routing": {"sort": "price"},
        "usage": usage,
        "result": result,
    }
    output_json.write_text(json.dumps(wrapped, indent=2, ensure_ascii=False), encoding="utf-8")
    note = result.get("memory_note_markdown") or ""
    if not note.strip():
        note = "# OpenRouter Memory Extraction\n\n" + json.dumps(result, indent=2, ensure_ascii=False)
    header = (
        "<!-- Generated by extract_memory_with_openrouter.py. "
        "No raw CAD notes should be included. -->\n\n"
    )
    output_md.write_text(header + note.strip() + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", nargs="+", required=True, help="Markdown source files to extract from.")
    parser.add_argument("--output-json", required=True)
    parser.add_argument("--output-md", required=True)
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--max-tokens", type=int, default=1800)
    args = parser.parse_args()

    input_paths = [Path(p) for p in args.input]
    missing = [str(p) for p in input_paths if not p.exists()]
    if missing:
        print(f"Missing input files: {missing}", file=sys.stderr)
        return 2

    api_key = load_env_key()
    if not api_key:
        print("OpenRouter API key not found in environment or pilot_911_dv/.env", file=sys.stderr)
        return 2

    user_text = read_inputs(input_paths)
    result, usage = call_openrouter(api_key, args.model, user_text, args.max_tokens)
    write_outputs(result, usage, Path(args.output_json), Path(args.output_md), args.model)
    print(f"Wrote {args.output_json}")
    print(f"Wrote {args.output_md}")
    if usage:
        print(json.dumps({"usage": usage}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
