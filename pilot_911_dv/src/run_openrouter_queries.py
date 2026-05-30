#!/usr/bin/env python3
"""Run OpenRouter queries for the Beland scope mismatch audit.

Saves prompts and responses to the agent-run directory.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import requests
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
AGENT_RUN_DIR = PROJECT_ROOT / "agent_runs" / "2026-05-28_163037_antigravity_scope_mismatch_beland_threshold_audit"
ENV_PATH = PROJECT_ROOT / ".env"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

def load_env_key() -> str | None:
    if not ENV_PATH.exists():
        print(f"Error: .env file not found at {ENV_PATH}", file=sys.stderr)
        return None
    for line in ENV_PATH.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = line.strip()
        if line.startswith("sk-or-v1-"):
            return line
        if "=" in line:
            key, val = line.split("=", 1)
            if key.strip() in {"OpenrouterAPI", "OPENROUTER_API_KEY", "OPENROUTER_KEY"} and val.strip().startswith("sk-or-v1-"):
                return val.strip().strip('"').strip("'")
    return None

def get_static_context() -> str:
    # Read project guidelines and documentation to form a stable static prefix
    agents_md = (PROJECT_ROOT.parent / "AGENTS.md").read_text(encoding="utf-8")
    beland_anchor = (PROJECT_ROOT / "memory" / "anchors" / "beland_police_workload_anchor.md").read_text(encoding="utf-8")
    milestone_v3 = (PROJECT_ROOT / "memory" / "milestones" / "2026-05-28_workload_index_v3_milestone.md").read_text(encoding="utf-8")
    inspection_summary = (PROJECT_ROOT / "agent_runs" / "data_inspection_summary.txt").read_text(encoding="utf-8")
    
    context = (
        "### STATIC_CONTEXT_VERSION: v1.0.0 ###\n"
        "You are an expert quantitative researcher and research auditor assisting the `pilot_911_dv` project.\n"
        "Here are the project coordination rules, memory anchors, and schemas that are stable across this session.\n\n"
        "=== PROJECT RULES ===\n"
        f"{agents_md}\n\n"
        "=== BELAND POLICE WORKLOAD ANCHOR ===\n"
        f"{beland_anchor}\n\n"
        "=== WORKLOAD INDEX V3 MILESTONE ===\n"
        f"{milestone_v3}\n\n"
        "=== FILE SCHEMA AND METADATA INSPECTION ===\n"
        f"{inspection_summary}\n\n"
    )
    return context

def query_model(api_key: str, model_id: str, system_prompt: str, user_prompt: str, label: str) -> str:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://local/pilot_911_dv",
        "X-Title": f"pilot_911_dv_audit_{label}",
    }
    
    payload = {
        "model": model_id,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.0,
        "provider": {
            "order": ["DeepSeek" if "deepseek" in model_id else "Meta Llama" if "owl" in model_id else "*"],
            "allow_fallbacks": False
        }
    }
    
    # Save prompt to agent run folder
    prompt_file = AGENT_RUN_DIR / f"prompt_{label}.json"
    prompt_file.write_text(json.dumps({"system": system_prompt, "user": user_prompt}, indent=2, ensure_ascii=False), encoding="utf-8")
    
    print(f"Calling OpenRouter for {label} ({model_id})...")
    delay = 2.0
    for attempt in range(3):
        try:
            response = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=120)
            if response.status_code == 200:
                resp_json = response.json()
                content = resp_json["choices"][0]["message"]["content"]
                
                # Save full response json and markdown content
                response_file = AGENT_RUN_DIR / f"response_{label}.json"
                response_file.write_text(json.dumps(resp_json, indent=2, ensure_ascii=False), encoding="utf-8")
                
                content_file = AGENT_RUN_DIR / f"response_{label}.md"
                content_file.write_text(content, encoding="utf-8")
                
                usage = resp_json.get("usage", {})
                print(f"Success for {label}! Usage: {usage}")
                return content
            else:
                print(f"Attempt {attempt+1} failed: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"Attempt {attempt+1} encountered exception: {e}")
        time.sleep(delay)
        delay *= 2
    raise RuntimeError(f"Failed to query {model_id} after retries.")

def main() -> int:
    api_key = load_env_key()
    if not api_key:
        print("API Key not found", file=sys.stderr)
        return 1
        
    AGENT_RUN_DIR.mkdir(parents=True, exist_ok=True)
    static_context = get_static_context()
    
    # Prompt for deepseek/deepseek-v4-flash (file inventory, schema inspection, table summaries, code-output mapping, audit checklist drafts)
    flash_system = static_context + "\nUse model 'deepseek/deepseek-v4-flash' to inspect files, map code outputs, and draft checklists."
    flash_user = (
        "TASK: Schema Inspection, File Inventory, Code-Output Mapping, and Checklist Drafting.\n\n"
        "Based on the static context and file schemas:\n"
        "1. Identify every file in the experiments that is contaminated by the loose PM2.5 AQI > 100 event definition.\n"
        "2. Map out exactly where these loose definitions are hardcoded (e.g. in config.json, build_sf_smoke_dv_validity_v2.py, etc.).\n"
        "3. Verify if row-level NLP classifications in 'orange_sky_first_order_labels_hashed_no_text.csv' can be reused without modification. Detail why or why not, referencing columns like record_id_hash, dv_nlp_label, and first_order_class.\n"
        "4. Draft a checklist for auditing existing files and checking for raw CAD note leakage.\n"
        "5. Outline the exact CSV/file mappings that need to be updated. Provide this in a clean table format.\n\n"
        "Format your response as a detailed Markdown document. Remember to use only dollar-sign math delimiters like $...$ or $$...$$."
    )
    
    # Prompt for deepseek/deepseek-v4-pro (methodology critique, Beland-threshold design, regression/exposure-bin design, interpretation risks)
    pro_system = static_context + "\nUse model 'deepseek/deepseek-v4-pro' to perform methodology critique, Beland-threshold design, and regression/exposure-bin design."
    pro_user = (
        "TASK: Methodology Critique, Beland-Threshold Design, Regression Design, and Interpretation Risks.\n\n"
        "Analyze the scope mismatch between the current event definition (AQI > 100) and Beland's threshold (AQI >= 151 / PM2.5 >= 55.5):\n"
        "1. Provide a rigorous methodology critique on how pooling AQI 101-150 and AQI >= 151 days dilutes the safety-production workload signal, especially when estimating average effects over event windows.\n"
        "2. Formulate the Beland-aligned daily exposure-bin panel regression design. Specify the regression equation using Obsidian-compatible dollar-sign math delimiters. Define the variables, unit of observation, fixed effects, and error clustering.\n"
        "3. Detail the required outcomes to analyze: total CAD calls, first-order operational classes, high-discretion classes, documentation friction (unclassifiable rate, note length), timing/delay, and workload subindices.\n"
        "4. Propose a robustness plan, including alternative thresholds (AQI >= 100, >= 151, >= 200), matched calendar controls, leave-one-day-out, and block permutation/placebo windows.\n"
        "5. Address the risk of small sample size for severe smoke days in the Orange Sky event, and explain why cross-event pooling (recurrence panel) is necessary to test the threshold dilution hypothesis.\n\n"
        "Format your response as a detailed Markdown document. Ensure it is extremely professional and academic."
    )
    
    # Query DeepSeek V4 Flash
    flash_response = query_model(api_key, "deepseek/deepseek-v4-flash", flash_system, flash_user, "flash_inventory_checklists")
    
    # Query DeepSeek V4 Pro
    pro_response = query_model(api_key, "deepseek/deepseek-v4-pro", pro_system, pro_user, "pro_methodology_design")
    
    # Write summary metadata
    summary_meta = {
        "run_timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "flash_model": "deepseek/deepseek-v4-flash",
        "pro_model": "deepseek/deepseek-v4-pro",
        "saved_files": [
            "prompt_flash_inventory_checklists.json",
            "response_flash_inventory_checklists.json",
            "response_flash_inventory_checklists.md",
            "prompt_pro_methodology_design.json",
            "response_pro_methodology_design.json",
            "response_pro_methodology_design.md"
        ]
    }
    (AGENT_RUN_DIR / "external_model_summaries.json").write_text(json.dumps(summary_meta, indent=2), encoding="utf-8")
    
    # Optional second-opinion check with openrouter/owl-alpha
    # We will write the user check for owl-alpha to critique the redesign plan and ensure it is professor-facing
    owl_system = static_context + "\nUse model 'openrouter/owl-alpha' or equivalent (we will use meta-llama/llama-3.1-405b-instruct or similar if owl-alpha is unavailable, but target meta-llama/llama-3.1-405b-instruct as it is strong for second-opinions) to critique professor-facing coherence."
    owl_user = (
        "TASK: Second-Opinion Academic Critique on Redesign Plan Coherence.\n\n"
        "Here are the proposed redesign principles:\n"
        "- Move from event-window binary indicator to daily or district-hour exposure bins (clean/moderate: AQI <= 100, USG: 101-150, unhealthy-plus: AQI >= 151).\n"
        "- Separate public-safety production (workload, timing, friction) from consumer demand (reported CAD calls) and domestic violence (appendix outcomes only).\n"
        "- Focus on cross-event pooling to increase statistical power for the unhealthy-plus bin.\n\n"
        "Critique this redesign from the perspective of an academic reviewer (professor-facing coherence):\n"
        "1. Does this distinction between supply-side safety production and demand-side call volume make economic/empirical sense?\n"
        "2. Are the proposed controls (matched calendar/DOW) sufficient to handle seasonality confounders?\n"
        "3. Is the transition from event-window to panel-regression bins conceptually sound for this dataset?\n\n"
        "Format your critique in Markdown."
    )
    
    try:
        query_model(api_key, "meta-llama/llama-3.1-405b-instruct", owl_system, owl_user, "owl_second_opinion")
        summary_meta["saved_files"].extend(["prompt_owl_second_opinion.json", "response_owl_second_opinion.json", "response_owl_second_opinion.md"])
        (AGENT_RUN_DIR / "external_model_summaries.json").write_text(json.dumps(summary_meta, indent=2), encoding="utf-8")
    except Exception as e:
        print(f"Skipping optional Owl second-opinion query due to: {e}")
        
    return 0

if __name__ == "__main__":
    sys.exit(main())
