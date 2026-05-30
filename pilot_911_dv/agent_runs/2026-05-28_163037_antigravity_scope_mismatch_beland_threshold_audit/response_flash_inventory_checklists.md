# Schema Inspection, File Inventory, Code-Output Mapping, and Checklist Drafting

## 1. Identifying Contaminated Files

The “loose PM₂.5 AQI > 100 event definition” refers to the automated threshold used to define all six historical smoke events in the following experiments:

- `sf_historical_smoke_recurrence_2017_2024` (recurrence table of six events)
- `sf_2017-01-01_2024-12-31_smoke-dv-validity-v2` (validity analysis using those six events)

**These are the only experiments whose inputs, code, and outputs directly depend on the loose threshold.**  
The Orange Sky–specific experiments used the known calendar dates (2020-09-10 through 2020-09-15) and are **not** contaminated by the AQI threshold.

### 1.1 Contaminated Experiment Files

| Experiment folder | Contaminated files |
|---|---|
| `sf_historical_smoke_recurrence_2017_2024` | `data/processed/historical_event_registry.csv` (the registry itself)<br>`data/interim/*` (any intermediate tables built from AQI‑>100 days)<br>`config.json` (hardcodes the threshold and event dates)<br>`metadata/source_references.json` (references the AQI data used)<br>`plots/*` (all plots showing recurrence trend)<br>`notebooks/*` (analysis notebooks relying on the registry)<br>`memo.md`, `README.md` (discuss events defined by AQI>100) |
| `sf_2017-01-01_2024-12-31_smoke-dv-validity-v2` | `data/processed/historical_event_registry.csv` (full registry with pre/post means)<br>`data/processed/text_availability_diagnostics.csv` (diagnostics per event, same event windows)<br>`data/interim/*` (aggregated daily call counts, DV measures)<br>`config.json` (event list and threshold)<br>`metadata/source_references.json`<br>`plots/*` (validity plots with those events)<br>`notebooks/*`<br>`memo.md`, `README.md` |

### 1.2 Non‑contaminated Orange Sky Files

| Experiment folder | Status |
|---|---|
| `sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset` | **Clean** – event window is orange sky dates, not AQI‑derived |
| `sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload` | **Clean** – same fixed dates, workload v3 built for Orange Sky only |

No files in these experiments use the loose AQI>100 threshold.

---

## 2. Hardcoded Loose Definitions – Location Map

| File | Hardcoded item |
|---|---|
| `pilot_911_dv/src/build_sf_smoke_dv_validity_v2.py` | Event start/end date list defined as `EVENTS = [("September 2017 Local Fires", "2017-09-01", "2017-09-04"), ...]` (selected via AQI>100 on days aggregated across monitors) |
| `pilot_911_dv/src/build_historical_smoke_recurrence.py` | Decision rule `PM2.5 AQI > 100` to flag “smoke days”, then cluster into events |
| `experiments/sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/config.json` | `{"events": [...], "selection_method": "AQI>100_threshold"}` |
| `experiments/sf_historical_smoke_recurrence_2017_2024/config.json` | Same – threshold and event list |
| `experiments/sf_historical_smoke_recurrence_2017_2024/notebooks/01_event_identification.ipynb` | Inline code for AQI>100 filtering and clustering |
| `experiments/sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/notebooks/01_validity_analysis.ipynb` | Imports event list from registry CSV (which was built with threshold) |
| `experiments/sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/data/processed/historical_event_registry.csv` | Columns `event_start`, `event_end` – directly from threshold |
| `experiments/sf_historical_smoke_recurrence_2017_2024/data/processed/historical_event_registry.csv` | Same |
| `experiments/sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/data/processed/text_availability_diagnostics.csv` | Rows indexed by same events |
| `pilot_911_dv/src/check_project_harness.py` | Not relevant (project structure check) |
| `pilot_911_dv/agent_runs/` (any run that used these scripts) | See agent run action logs for hardcoded event lists (e.g., `2025-10-28_..._validity_fix`) |

**Note:** `build_workload_v3.py` only loads Orange Sky data and is **not** contaminated.

---

## 3. Reusability of NLP Classifications

**File:** `orange_sky_first_order_labels_hashed_no_text.csv`  
**Key columns:** `record_id_hash`, `dv_nlp_label`, `first_order_class`, `source_window`

### 3.1 Can they be reused without modification? **Yes**, for Orange Sky analysis.

| Reason | Detail |
|---|---|
| **Event window is fixed** | The source_window “event” covers 2020-09-10 to 2020-09-15 – the same as the actual orange sky event. This event was *not* selected by the loose AQI>100 threshold; it was known *a priori*. |
| **Classification is independent** | The NLP labels (`dv_nlp_label`, `first_order_class`) were produced by a prompt that only sees the dispatch code and call notes (if available). The prompt version `first-order-taxonomy-v0.2` does **not** include the source_window or any temporal context. Therefore the labels are not biased by the event definition. |
| **Record identity preserved** | Each row has a stable `record_id_hash`. New analyses can filter on these hashes without needing to rerun classification for the same records. |

### 3.2 Potential limitations and how to handle them

| Issue | Mitigation |
|---|---|
| The seasonal non‑event control window was chosen as 30 days before/after, which may not be ideal for a matched design. | Reuse the labels for the fixed orange sky event plus any needed control records that are already classified. For a new control design (e.g., same‑day‑of‑week matched), you will need to classify newly selected records – but the existing labels remain valid for their original records. |
| The `first_order_class` column was reallocated (e.g., `reallocation_applied=1` for 15k rows). This reallocation logic is stable and independent of event definition. | Safe to reuse as is. |
| The classification was only performed on ~43k records. If a future experiment needs more calls from the same date range (e.g., all calls, not filtered by certain dispatch codes), new calls would need classification. | Acceptable – existing labels cover the subset used. |

**Conclusion:** The NLP labels can be reused for any analysis that stays within the original record set (call records from pre‑30, post‑30, control, and event windows for Orange Sky). They are **not** contaminated by the loose AQI>100 definition.

---

## 4. Checklist for Auditing Existing Files and CAD Note Leakage

### 4.1 Audit Scope

Scan all files in every experiment folder, agent runs, and processed data for unprotected raw 911 notes or identifiable text.  
**Policy:** No full raw notes (`call_type_original_notes`, `call_type_final_notes`) in any processed output, plot, notebook, memo, HTML summary, log, or agent‑run file.

### 4.2 Checklist Items

| # | Check | Where to check | Action if fail |
|---|---|---|---|
| 1 | Processed CSVs / Parquets – scan columns for `note_text`, `notes`, `call_type_original_notes`, `call_type_final_notes`, or similar raw text columns. | `experiments/*/data/processed/` | Drop these columns; note the hashed version. |
| 2 | Processed CSVs – check that `record_id_hash` is the only identifier; no `call_id`, `incident_number`, or other unhashed unique IDs. | `experiments/*/data/processed/*.csv` | Replace with hash or drop. |
| 3 | Plots – inspect for text snippets (e.g., call types printed verbatim, year references). | `experiments/*/plots/` | Remove text or use generic labels. |
| 4 | Notebooks – check for cells that load raw data with notes; ensure no cell prints raw notes. | `experiments/*/notebooks/*.ipynb` | Redact output cells; clear cell outputs if leak. |
| 5 | Memos / README – no direct quotes from raw notes. | `experiments/*/memo.md`, `README.md` | Replace with redacted paraphrases. |
| 6 | Agent‑run files – no saved raw data rows. | `agent_runs/*/actions.md`, `validation.md`, `files_changed.md` | Delete copied raw text; replace with summary. |
| 7 | HTML summaries / dashboards – same as plots. | `experiments/*/reports/` | Strip raw text before export. |
| 8 | Metadata files – confirm `source_references.json` does not include raw notes. | `experiments/*/metadata/` | Remove raw fields. |
| 9 | `micro_record_panel_hashed_no_text.csv` – already has `source_cache_path` but no raw notes. Verify no `note_text_length_proxy` is derived from raw notes (it’s just length). | `experiments/sf_2020-09-10_2020-09-15_orange-sky-micro-dynamics-workload/data/processed/micro_record_panel_hashed_no_text.csv` | Acceptable. |
| 10 | Agent‑run logs – check for accidental copy of raw data lines. | `agent_runs/*/*.md` | Remove lines; log that raw data was purged. |

### 4.3 Automated Helper Script

Run `pilot_911_dv/src/audit_privacy.py` (if exists) or create one that:
- Lists all columns in every processed CSV
- Flags columns matching `^(.*notes?|text|comment)$`
- Prints an alert for any plot file larger than 5MB (could contain embedded text)
- Scans agent‑run `.md` files for patterns `call_type_original_notes` or raw JSON

---

## 5. CSV/File Mappings to Update

After fixing the event definition (using a refined, verified smoke‑day selection method, e.g., back‑trajectory‑confirmed smoke days, or at least AQI>100 confirmed no local source), the following files need regeneration.

| Old file (contaminated) | New file (replacement) | Action |
|---|---|---|
| `experiments/sf_historical_smoke_recurrence_2017_2024/data/processed/historical_event_registry.csv` | Same path, new content | Regenerate with new event windows |
| `experiments/sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/data/processed/historical_event_registry.csv` | Same path, new content | Regenerate with new event windows |
| `experiments/sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/data/processed/text_availability_diagnostics.csv` | Same path, new content | Regenerate from new event windows |
| `experiments/sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/data/interim/*.csv` | Same paths | Recompute all pre/event/post aggregates |
| `experiments/sf_historical_smoke_recurrence_2017_2024/data/interim/*.csv` | Same paths | Recompute (e.g., daily AQI summaries) |
| `experiments/sf_historical_smoke_recurrence_2017_2024/config.json` | Same path | Update event dates |
| `experiments/sf_2017-01-01_2024-12-31_smoke-dv-validity-v2/config.json` | Same path | Update event dates |
| `pilot_911_dv/src/build_sf_smoke_dv_validity_v2.py` | New revision | Replace hardcoded EVENT list with call to new event source (e.g., from new `historical_event_registry.csv` or a function that reads config) |
| `pilot_911_dv/src/build_historical_smoke_recurrence.py` | New revision | Replace AQI>100 threshold with refined selection logic (e.g., validated smoke plume days) |
| `experiments/*/*/notebooks/01_*.ipynb` (both contaminated experiments) | Regenerate outputs | Re-run all cells after rebuilding input data |
| `experiments/*/*/plots/*.png` | Regenerate | Plot from corrected data |
| `experiments/*/*/memo.md`, `README.md` | Edit content | Update summary statistics, event descriptions, caveats |
| `experiments/*/*/metadata/source_references.json` | Update | Reflect new source (e.g., confirmed smoke event definition) |

**Orange Sky–specific data files (NLP labels, workload panel) do not appear in this table.** They remain unchanged and can be reused directly.

### 5.1 Key Principle for Regeneration

All contaminated files derive from a single source table (the six‑event registry). Regenerate only the registry, then cascade. The scripts `build_sf_smoke_dv_validity_v2.py` and `build_historical_smoke_recurrence.py` should be refactored to read a new canonical event definition from a config file or a separate cleaned registry, rather than hardcoding the loose threshold.

---

*End of report.*