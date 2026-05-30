#!/usr/bin/env python3
"""Brainstorm Caching Edge Cases

This script queries a specified OpenRouter model to brainstorm edge cases and testing strategies
for DeepSeek KV caching and provider pinning.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
import requests

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_PATH = PROJECT_ROOT / "pilot_911_dv" / ".env"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


def load_env_key() -> str | None:
    if not ENV_PATH.exists():
        print(f"Error: env file not found at {ENV_PATH}", file=sys.stderr)
        return None
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line.startswith("sk-or-v1-"):
            return line
    return None


def get_prompt(prompt_type: str) -> str:
    if prompt_type == "red":
        return (
            "You are a Red Team Caching Analyst. "
            "Brainstorm realistic, critical edge cases and failure modes that would break the DeepSeek "
            "KV prompt caching and provider pinning strategies on OpenRouter. "
            "Focus on: prompt drift (subtle whitespace/newline variations), dynamic variable injection, "
            "latency-induced cache eviction, API-level provider changes, and multi-turn alignment failures. "
            "Provide concrete scenarios and explanations."
        )
    elif prompt_type == "blue":
        return (
            "You are a Blue Team Caching Analyst. "
            "Brainstorm robust mitigation strategies, defensive serialization policies, and automated testing "
            "harnesses to protect the DeepSeek prompt cache hit rate from failure modes. "
            "Focus on: deterministic serialization helpers, versioned prefix tags, cache mismatch canaries, "
            "and fail-safe fallback options when provider pinning fails."
        )
    else:
        # Synthesis prompt
        return (
            "You are a Senior Caching Architect. "
            "Synthesize the Red Team failure modes and Blue Team mitigations for DeepSeek KV caching "
            "on OpenRouter. Create a concrete testing matrix and validation guidelines for developers "
            "to ensure their subagents maintain high cache efficiency in production."
        )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True, help="OpenRouter model ID")
    parser.add_argument("--type", choices=["red", "blue", "synthesis"], required=True)
    parser.add_argument("--output", required=True, help="Path to write the response text")
    args = parser.parse_args()

    api_key = load_key_or_env = load_env_key()
    if not api_key:
        print("Error: OpenRouter API key not found.", file=sys.stderr)
        return 1

    prompt = get_prompt(args.type)
    print(f"Querying model: {args.model} for type: {args.type}...")

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://local/pilot_911_dv",
        "X-Title": "pilot_911_dv_brainstorm",
    }
    payload = {
        "model": args.model,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.2
    }

    try:
        response = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=90)
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"]
        
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(content, encoding="utf-8")
        print(f"Results written to {output_path}")
        return 0
    except Exception as e:
        print(f"Error querying model {args.model}: {e}", file=sys.stderr)
        if 'response' in locals() and response is not None:
            print(response.text, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
