# Subagent Routing & Cache Strategy

To optimize developer resources, execution latency, and token consumption, this subagent matrix details the mapping of models to work packages, alongside required cache hit protocols.

## Model Assignment Matrix

| Work Package ID | Task / Artifact | Assigned Model | Rationale |
| --- | --- | --- | --- |
| **WP1** | v0.3 Reallocation Crosswalk | `deepseek/deepseek-v4-flash` | Deterministic logic implementation, low-cost code execution. |
| **WP2** | Expanded Audit Hardening | `deepseek/deepseek-v4-flash` | Simple assertions, structured check logic. |
| **WP3** | HTML Dashboard Premium styling | `deepseek/deepseek-v4-flash` | Premium CSS styles and clean structure template. |
| **WP4** | Figure Captions & Narrative | `deepseek/deepseek-v4-pro` | Higher-level synthesis, professional writing. Run ONLY after outputs are verified privacy-safe. |
| **WP5** | Notebook Verification | `deepseek/deepseek-v4-flash` | Running notebook, checking numerical consistency. |
| **WP6** | Reviewer Package Manifest | `deepseek/deepseek-v4-flash` | Hashing files, JSON output formatting. |
| **WP7** | External Critique | `openrouter/owl-alpha` | Optional critique/storyboarding on final safe reports. |

---

## OpenRouter KV Cache Optimization Rules

For all cache-supported models (such as `deepseek/deepseek-v4-flash`):

1. **Deterministic Prompts**:
   - Normalize whitespace: strip trailing whitespace, normalize line endings to LF (`\n`), and remove multiple consecutive newlines.
   - Use explicit cache version headers (e.g., `### CACHE_VERSION: v1.0.0 ###`).
2. **System Prefix Placement**:
   - Place all static context (system rules, model instructions, output schemas, coding rules, and constraints) at the **very beginning** of the prompt.
3. **Variable Placement**:
   - Place all variable content (specific file paths, code diffs, logs, or values) at the **very end** of the prompt. Do not interpolate variable values in the middle of static prompts.
4. **Provider Pinning**:
   - Configure the OpenRouter API payload to pin the official provider and disable fallbacks to prevent cache fragmentation:
     ```json
     "provider": {
       "order": ["DeepSeek"],
       "allow_fallbacks": false
     }
     ```
5. **Security & Privacy**:
   - Never log API keys or raw CAD note text in prompt logs or conversation outputs.
