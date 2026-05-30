# Prompt

The task specification was to execute the Stage 3 full remaining eligible records scale-up (43,222 records) for the September 2020 San Francisco Orange Sky first-order classification dataset.

## Key Requirements

1. **Model**: Use DeepSeek-v4-flash (v0.2 prompt version, first-order taxonomy v0.2).
2. **Safety & Fallbacks**: Run checkpoints and monitor fallback error rate; fail-safe if error rate exceeds 2% or if empty model content errors appear repeatedly.
3. **No Contaminated Cache**: Use only `orange_sky_first_order_classification_cache_no_text_v0_2.jsonl`, never reuse `v0.1` cache.
4. **No Privacy Leak**: Drop sensitive columns; zero raw text or note columns allowed in processed outputs.
5. **Obsidian Delimiters**: Math delimiters in Markdown notes must be strictly `$...$` for inline and `$$...$$` for display.
6. **Audits**: Run both authenticity and NLP audits.
