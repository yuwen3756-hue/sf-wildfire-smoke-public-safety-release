#!/usr/bin/env python3
"""DeepSeek-V4-Flash Caching Verification Trial

This script executes a 3-phase controlled experiment to measure prompt cache hit rates
and token/cost efficiency on OpenRouter with model 'deepseek/deepseek-v4-flash'.
It enforces deterministic prompt serialization, logs SHA-256 hashes, and uses exponential backoff.
"""

from __future__ import annotations

import os
import sys
import time
import hashlib
import json
from pathlib import Path
from typing import Any
import requests

# Resolve path: parents[2] of pilot_911_dv/src/trial_deepseek_cache.py is the workspace root
PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_PATH = PROJECT_ROOT / "pilot_911_dv" / ".env"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL_ID = "deepseek/deepseek-v4-flash"

# Target cache pricing (per 1M tokens) for DeepSeek V4 Flash on OpenRouter
PRICE_MISS_PER_M = 0.014
PRICE_HIT_PER_M = 0.0014
PRICE_COMP_PER_M = 0.28


def load_env_key() -> str | None:
    """Reads the raw OpenRouter API key from pilot_911_dv/.env."""
    if not ENV_PATH.exists():
        print(f"Error: .env file not found at {ENV_PATH}", file=sys.stderr)
        return None
    for line in ENV_PATH.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = line.strip()
        if line.startswith("sk-or-v1-"):
            return line
    print("Error: Could not find sk-or-v1- key in env file", file=sys.stderr)
    return None


def normalize_prompt(text: str) -> str:
    """Applies deterministic serialization: normalizes line endings and whitespace."""
    lines = [line.rstrip() for line in text.splitlines()]
    return "\n".join(lines).strip()


def get_sha256(text: str) -> str:
    """Generates SHA-256 hash of text."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def call_openrouter_with_retry(
    api_key: str,
    system_prompt: str,
    user_prompt: str,
    phase_name: str,
    max_retries: int = 3,
    backoff_factor: float = 2.0,
) -> tuple[dict[str, Any], float]:
    """Calls OpenRouter chat completion with exponential backoff on failure."""
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://local/pilot_911_dv",
        "X-Title": f"pilot_911_dv_cache_trial_{phase_name}",
    }
    
    payload = {
        "model": MODEL_ID,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.0,
        "max_tokens": 150,
        "provider": {
            "order": ["DeepSeek"],
            "allow_fallbacks": False
        }
    }

    
    delay = 1.0
    for attempt in range(max_retries):
        try:
            start_time = time.perf_counter()
            response = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=90)
            duration = time.perf_counter() - start_time
            
            if response.status_code == 200:
                return response.json(), duration
                
            print(
                f"[{phase_name}] Attempt {attempt + 1} failed with status {response.status_code}: {response.text}",
                file=sys.stderr,
            )
        except Exception as e:
            print(f"[{phase_name}] Attempt {attempt + 1} encountered exception: {e}", file=sys.stderr)
            
        if attempt < max_retries - 1:
            sleep_time = delay * (backoff_factor ** attempt)
            print(f"[{phase_name}] Retrying in {sleep_time:.2f} seconds...", file=sys.stderr)
            time.sleep(sleep_time)
            
    raise RuntimeError(f"[{phase_name}] All API call retries failed.")


def calculate_metrics(usage: dict[str, Any], duration: float) -> dict[str, Any]:
    """Calculates cache statistics and estimated costs from response usage block."""
    prompt_tokens = usage.get("prompt_tokens", 0)
    completion_tokens = usage.get("completion_tokens", 0)
    total_tokens = usage.get("total_tokens", 0)
    
    # OpenRouter extracts prompt cache hit tokens in specific fields depending on upstream response:
    # prompt_tokens_details: {"cached_tokens": X} or prompt_cache_hit_tokens / prompt_cache_miss_tokens
    cached_tokens = 0
    details = usage.get("prompt_tokens_details", {}) or {}
    if isinstance(details, dict):
        cached_tokens = details.get("cached_tokens", 0)
    if not cached_tokens:
        cached_tokens = usage.get("prompt_cache_hit_tokens", 0)
    if not cached_tokens:
        cached_tokens = usage.get("cached_tokens", 0)
        
    miss_tokens = prompt_tokens - cached_tokens
    
    # Cost calculations
    cost = (
        (miss_tokens * PRICE_MISS_PER_M / 1e6) +
        (cached_tokens * PRICE_HIT_PER_M / 1e6) +
        (completion_tokens * PRICE_COMP_PER_M / 1e6)
    )
    
    # Baseline cost (if zero caching occurred)
    baseline_cost = (
        (prompt_tokens * PRICE_MISS_PER_M / 1e6) +
        (completion_tokens * PRICE_COMP_PER_M / 1e6)
    )
    
    savings_pct = 0.0
    if baseline_cost > 0:
        savings_pct = ((baseline_cost - cost) / baseline_cost) * 100.0
        
    hit_rate = 0.0
    if prompt_tokens > 0:
        hit_rate = (cached_tokens / prompt_tokens) * 100.0
        
    return {
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": total_tokens,
        "cached_tokens": cached_tokens,
        "miss_tokens": miss_tokens,
        "hit_rate": hit_rate,
        "duration_sec": duration,
        "cost_usd": cost,
        "baseline_cost_usd": baseline_cost,
        "savings_pct": savings_pct,
    }


def main() -> int:
    print("=== STARTING DEEPSEEK CACHE VERIFICATION TRIAL ===")
    
    api_key = load_env_key()
    if not api_key:
        return 1
        
    # Read project rules and skills to form a large static prompt
    rules_path = PROJECT_ROOT / "pilot_911_dv" / "PROJECT_RULES.md"
    skills_path = PROJECT_ROOT / "pilot_911_dv" / "skills.md"
    
    if not rules_path.exists():
        print(f"Error: Rules not found at {rules_path}", file=sys.stderr)
        return 1
    if not skills_path.exists():
        print(f"Error: Skills not found at {skills_path}", file=sys.stderr)
        return 1
        
    rules_text = rules_path.read_text(encoding="utf-8")
    skills_text = skills_path.read_text(encoding="utf-8")
    
    static_context = (
        "### CACHE_VERSION: v1.0.0 ###\n"
        "You are a workhorse subagent executing CAD data processing under Antigravity monitoring.\n"
        "Here are the project rules you must strictly follow:\n\n"
        f"--- PROJECT RULES ---\n{rules_text}\n\n"
        f"--- AGENT SKILLS ---\n{skills_text}\n"
    )
    
    # Phase 1 & 2 System Prompt (Cleaned and normalized)
    sys_prompt_normal = normalize_prompt(static_context)
    sha_normal = get_sha256(sys_prompt_normal)
    
    print(f"Normalized System Prompt Length: {len(sys_prompt_normal)} characters (~{len(sys_prompt_normal)//4} tokens)")
    print(f"Deterministic SHA-256 Hash: {sha_normal}")
    
    results = {}
    
    # ----------------------------------------------------
    # PHASE 1: COLD START
    # ----------------------------------------------------
    print("\n--- PHASE 1: Cold Start (Initial Write to Cache) ---")
    task_a = (
        "Please extract key details from CAD Record #54321. "
        "Narrative: Caller reports domestic dispute at 123 Main St. "
        "Partner threw a glass, suspect fled on foot. No weapons seen."
    )
    
    try:
        response_1, duration_1 = call_openrouter_with_retry(api_key, sys_prompt_normal, task_a, "PHASE_1")
        usage_1 = response_1.get("usage", {})
        metrics_1 = calculate_metrics(usage_1, duration_1)
        results["Phase 1 (Cold)"] = metrics_1
        print("Response received successfully.")
        print(f"Tokens: Total={metrics_1['total_tokens']}, Prompt={metrics_1['prompt_tokens']}, Cached={metrics_1['cached_tokens']}")
        print(f"Hit Rate: {metrics_1['hit_rate']:.2f}%, Latency: {metrics_1['duration_sec']:.2f}s")
    except Exception as e:
        print(f"Phase 1 failed: {e}", file=sys.stderr)
        return 1
        
    # Wait briefly to let the disk cache persist (cache persistence is best-effort and asynchronous)
    print("Waiting 10 seconds for cache persistence...")
    time.sleep(10)
    
    # ----------------------------------------------------
    # PHASE 2: WARM START
    # ----------------------------------------------------
    print("\n--- PHASE 2: Warm Start (Expected Cache Hit) ---")
    task_b = (
        "Please extract key details from CAD Record #98765. "
        "Narrative: Call from neighbor reporting loud screaming and banging sounds from apartment 4B. "
        "Ongoing for 30 minutes."
    )
    
    try:
        response_2, duration_2 = call_openrouter_with_retry(api_key, sys_prompt_normal, task_b, "PHASE_2")
        usage_2 = response_2.get("usage", {})
        metrics_2 = calculate_metrics(usage_2, duration_2)
        results["Phase 2 (Warm)"] = metrics_2
        print("Response received successfully.")
        print(f"Tokens: Total={metrics_2['total_tokens']}, Prompt={metrics_2['prompt_tokens']}, Cached={metrics_2['cached_tokens']}")
        print(f"Hit Rate: {metrics_2['hit_rate']:.2f}%, Latency: {metrics_2['duration_sec']:.2f}s")
    except Exception as e:
        print(f"Phase 2 failed: {e}", file=sys.stderr)
        return 1
        
    # ----------------------------------------------------
    # PHASE 3: INVALIDATION TEST
    # ----------------------------------------------------
    print("\n--- PHASE 3: Invalidation Test (Expected Cache Miss due to system prompt change) ---")
    # Change version header slightly to cause mismatch
    invalidated_context = static_context.replace("CACHE_VERSION: v1.0.0", "CACHE_VERSION: v1.0.1")
    sys_prompt_invalid = normalize_prompt(invalidated_context)
    sha_invalid = get_sha256(sys_prompt_invalid)
    
    print(f"Invalidated System Prompt SHA-256 Hash: {sha_invalid} (Differs from Phase 1/2)")
    
    try:
        response_3, duration_3 = call_openrouter_with_retry(api_key, sys_prompt_invalid, task_a, "PHASE_3")
        usage_3 = response_3.get("usage", {})
        metrics_3 = calculate_metrics(usage_3, duration_3)
        results["Phase 3 (Invalidated)"] = metrics_3
        print("Response received successfully.")
        print(f"Tokens: Total={metrics_3['total_tokens']}, Prompt={metrics_3['prompt_tokens']}, Cached={metrics_3['cached_tokens']}")
        print(f"Hit Rate: {metrics_3['hit_rate']:.2f}%, Latency: {metrics_3['duration_sec']:.2f}s")
    except Exception as e:
        print(f"Phase 3 failed: {e}", file=sys.stderr)
        return 1
        
    # ----------------------------------------------------
    # SUMMARY REPORT GENERATION
    # ----------------------------------------------------
    print("\n=== TRIAL COMPARATIVE REPORT ===")
    print(f"{'Phase':<20} | {'Prompt':<6} | {'Cached':<6} | {'Hit %':<8} | {'Latency':<8} | {'Est. Cost':<10} | {'Savings':<8}")
    print("-" * 80)
    for name, m in results.items():
        print(
            f"{name:<20} | "
            f"{m['prompt_tokens']:<6} | "
            f"{m['cached_tokens']:<6} | "
            f"{m['hit_rate']:>6.1f}% | "
            f"{m['duration_sec']:>6.2f}s | "
            f"${m['cost_usd']:>8.6f} | "
            f"{m['savings_pct']:>6.1f}%"
        )
        
    # Write results summary to a JSON file
    output_path = PROJECT_ROOT / "pilot_911_dv" / "agent_runs" / "trial_results.json"
    output_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"\nDetailed metrics saved to {output_path}")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
