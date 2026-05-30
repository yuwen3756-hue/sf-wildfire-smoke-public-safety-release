# External Model Summaries

This document logs the metadata, token usage, costs, and research takeaways from the external OpenRouter queries run for the Beland scope mismatch audit.

---

## 1. Run Metadata & Costs

* **Date**: 2026-05-28
* **API Host**: OpenRouter completions endpoint (`https://openrouter.ai/api/v1/chat/completions`)
* **Total Session Cost**: \$0.01270

| Model Label | Target Model ID | Prompt Tokens | Completion Tokens | Total Tokens | Query Cost | Status |
|---|---|---|---|---|---|---|
| `flash_inventory_checklists` | `deepseek/deepseek-v4-flash` | 11,010 | 5,538 | 16,548 | \$0.00309 | Success |
| `pro_methodology_design` | `deepseek/deepseek-v4-pro` | 11,092 | 5,499 | 16,591 | \$0.00961 | Success |
| `owl_second_opinion` | `meta-llama/llama-3.1-405b-instruct` | — | — | — | — | Skipped (404 Error) |

*Note: The third query was skipped gracefully after receiving a 404 endpoint error from OpenRouter.*

---

## 2. Key Takeaways by Model

### 2.1 DeepSeek V4 Flash (`response_flash_inventory_checklists.md`)
- **Contaminated Experiments**: Identified `sf_historical_smoke_recurrence_2017_2024` and `sf_2017-01-01_2024-12-31_smoke-dv-validity-v2` as the only experiments containing contaminated outputs due to the loose `AQI > 100` event definitions.
- **Uncontaminated Experiments**: Confirmed that the Orange Sky experiments (`orange-sky-first-order-nlp-dataset` and `orange-sky-micro-dynamics-workload`) are clean because their event windows were defined by fixed historical calendar dates, not an automated AQI filter.
- **NLP Reusability**: Confirmed that row-level classifications in `orange_sky_first_order_labels_hashed_no_text.csv` are fully reusable. The prompt taxonomy is context-free, meaning classifications are unbiased by temporal event windows.
- **Audit Checklist**: Drafted a privacy audit checklist scanning for columns like `call_type_original_notes` and checking that row IDs are hashed.

### 2.2 DeepSeek V4 Pro (`response_pro_methodology_design.md`)
- **Dilution Critique**: Pooling moderate smoke days ($100 < \text{AQI} \le 150$) with severe smoke days ($\text{AQI} \ge 151$) dilutes safety-production signal estimates. The relationship is likely non-linear, with operational friction and officer withdrawal switching on only under severe conditions.
- **Regression Specifications**: Formulated the panel regression model for both district-day panels and pooled events, using district fixed effects, month-by-year fixed effects, weather controls, and standard errors clustered at the `date` level.
- **Safety-Production Outcomes**: Categorized outcomes into citizen demand (total CAD calls), supply/discretion (first-order classes, on-view flag rate), friction (unclassifiable rate, average note-length proxy), and delays (median travel/dispatch delay, extreme delay rates).
- **Power Constraints**: Noted that Orange Sky in isolation has only 2–3 severe smoke days (20–30 district-day observations), which is insufficient for precise estimation. Pooling across the full recurrence panel (2017–2024) is necessary.
