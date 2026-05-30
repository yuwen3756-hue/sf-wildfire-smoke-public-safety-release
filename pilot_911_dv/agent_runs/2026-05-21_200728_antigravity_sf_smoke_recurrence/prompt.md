Please implement the plan in:

pilot_911_dv/ANTIGRAVITY_SF_SMOKE_RECURRENCE_PROMPT.md

Start by reading AGENTS.md, pilot_911_dv/PROJECT_RULES.md, pilot_911_dv/SOURCE_DATA.md, and pilot_911_dv/DATA_INTEGRITY_GATE.md.

Before coding, create a timestamped agent-run folder and a written plan under pilot_911_dv/plans/. Then implement the SF historical smoke recurrence and rarity experiment exactly as specified.

Do not overwrite the existing 2020 smoke data-integrity gate. Do not duplicate raw archives into experiment folders if source_data cache files exist. Do not expose raw 911/CAD notes anywhere.

At the end, run:

C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/audit_sf_smoke_recurrence.py
C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/

Return the audit result, pytest result, files changed, and any unresolved limitations. Use descriptive measurement language only; do not make causal claims about true DV incidence.
