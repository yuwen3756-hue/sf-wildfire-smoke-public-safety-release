# Subagent Routing & Cache Strategy

This matrix details model assignments to work packages for the workload methodology repair.

## OpenRouter-Powered Helper Subagents

| Subagent Name | Assigned Model | Responsibility |
| --- | --- | --- |
| **DeepSeek V4 Flash Implementation Subagent** | `deepseek/deepseek-v4-flash` | Daily/hourly z-scoring index calculations, CSV outputs generation, plotting, dashboard CLI adaptation, and audit hardening. |
| **DeepSeek V4 Pro Synthesis Subagent** | `deepseek/deepseek-v4-pro` | Narrative refactoring in report markdown and HTML (appendix relocation, Beland mechanism assessment, derivation formatting). |
| **Owl Alpha Critique Subagent** | `openrouter/owl-alpha` | Optional critique/storyboarding on final safe reports. |

---

## OpenRouter Caching Protocols

1. **Deterministic Prompts**:
   - Normalize whitespace: strip trailing whitespace, normalize line endings to LF (`\n`), and remove multiple consecutive newlines.
   - Use explicit cache version headers (e.g., `### CACHE_VERSION: v1.2.0 ###`).
2. **Static Prefix First**:
   - Place all static context (system prompts, instructions, guidelines, constraints) at the **very beginning** of the prompt.
3. **Variable Inputs Last**:
   - Place all changing inputs (code blocks, data CSV paths, or run variables) at the **very end** of the prompt.
4. **Official Provider Pinning**:
   - Configure the OpenRouter payload to pin the official provider and disable fallbacks to prevent cache fragmentation:
     ```json
     "provider": {
       "order": ["DeepSeek"],
       "allow_fallbacks": false
     }
     ```
5. **Security & Privacy**:
   - Never log API keys or raw CAD note text in prompt logs or conversation outputs.
