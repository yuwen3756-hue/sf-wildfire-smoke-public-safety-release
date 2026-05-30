# Subagent Routing & Cache Strategy

This matrix details model assignments to work packages for the workload index reorientation, with correct subagent terminology.

## OpenRouter-Powered Helper Subagents

| Subagent Name | Assigned Model | Responsibility |
| --- | --- | --- |
| **DeepSeek V4 Flash Implementation Subagent** | `deepseek/deepseek-v4-flash` | Standardized math calculations, CSV generation, plotting scripts, and audit validation logic. |
| **DeepSeek V4 Pro Synthesis Subagent** | `deepseek/deepseek-v4-pro` | Pivot report and dashboard text to focus on operational workload and measurement-friction. |
| **Owl Alpha Critique Subagent** | `openrouter/owl-alpha` | Optional storyboard or external critique checks once output tables are privacy-safe. |

---

## OpenRouter Caching Protocols

1. **Deterministic Prompts**:
   - Normalize whitespace: strip trailing whitespace, normalize line endings to LF (`\n`), and remove multiple consecutive newlines.
   - Use explicit cache version headers (e.g., `### CACHE_VERSION: v1.1.0 ###`).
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
