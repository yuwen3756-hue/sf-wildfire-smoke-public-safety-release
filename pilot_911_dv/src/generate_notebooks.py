from __future__ import annotations

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"

def make_notebook(cells: list) -> dict:
    return {
        "cells": cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3 (ipykernel)",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "name": "python"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 2
    }

def make_markdown_cell(source: list[str]) -> dict:
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": [line + "\n" for line in source]
    }

def make_code_cell(source: list[str]) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + "\n" for line in source]
    }

def generate_notebook_1():
    cells = [
        make_markdown_cell([
            "# 01: Socrata Downloads & Schema Checks",
            "",
            "This notebook inspects the downloaded raw datasets for San Francisco, Dallas, and Austin, and evaluates the presence of unstructured text note fields in Computer-Aided Dispatch (CAD) systems."
        ]),
        make_markdown_cell([
            "## 1. Environment Setup & Data Loading",
            "We import the necessary packages and verify that raw data files exist."
        ]),
        make_code_cell([
            "import os",
            "import json",
            "import pandas as pd",
            "from pathlib import Path",
            "",
            "PROJECT_ROOT = Path(os.getcwd()).resolve().parent",
            "RAW_DIR = PROJECT_ROOT / 'data' / 'raw'",
            "METADATA_DIR = PROJECT_ROOT / 'data' / 'metadata'",
            "",
            "print('Raw files in directory:', os.listdir(RAW_DIR))"
        ]),
        make_markdown_cell([
            "## 2. Inspect Download Logs",
            "Let's review the metadata logged during the download phase, including Socrata parameters and timestamps."
        ]),
        make_code_cell([
            "with open(METADATA_DIR / 'download_log.json', 'r') as f:",
            "    download_log = json.load(f)",
            "print(json.dumps(download_log, indent=2))"
        ]),
        make_markdown_cell([
            "## 3. Inspect Live Schema Report",
            "We generated `schema_report.json` to verify column names and identify the existence of unstructured narrative/note fields."
        ]),
        make_code_cell([
            "with open(METADATA_DIR / 'schema_report.json', 'r') as f:",
            "    schema_report = json.load(f)",
            "print(json.dumps(schema_report, indent=2))"
        ]),
        make_markdown_cell([
            "## 4. Compare Datasets and Text Field Usability",
            "",
            "### San Francisco closed calls (`2zdj-bwza`):",
            "- Contains unstructured note field: `call_type_original_notes`.",
            "- Also contains structured call codes and `sensitive_call` flags.",
            "",
            "### Dallas narratives (`inke-qqax`):",
            "- Contains an `offensenarrative` field.",
            "- It is an archived police offense report text, rather than a raw, high-frequency dispatch CAD panel.",
            "",
            "### Austin CAD incidents (`22de-7rzg`):",
            "- It does **not** contain any unstructured narrative notes field.",
            "- Features categorical CAD problem descriptions like `initial_problem_description` and `final_problem_description` (e.g. 'DOMESTIC DISTURBANCE').",
            "",
            "Let's print a sample from each to verify."
        ]),
        make_code_cell([
            "# Load clean SF data sample (first 5 rows)",
            "sf_df = pd.read_csv(PROJECT_ROOT / 'data' / 'interim' / 'sf_calls_clean.csv', nrows=5)",
            "print('SF Columns:', sf_df.columns.tolist())",
            "print('\\nSF Sample:')",
            "display(sf_df[['cad_number', 'received_datetime', 'call_type_original_desc', 'sensitive_call']].head())"
        ]),
        make_code_cell([
            "# Load clean Dallas sample (first 3 rows)",
            "dallas_df = pd.read_csv(PROJECT_ROOT / 'data' / 'interim' / 'dallas_narratives_clean.csv', nrows=3)",
            "print('Dallas Columns:', dallas_df.columns.tolist())",
            "print('\\nDallas Sample:')",
            "# Redact offensenarrative in displays for privacy",
            "dallas_sample = dallas_df[['offenseservicenumber', 'offensedate']].copy()",
            "dallas_sample['offensenarrative_redacted'] = '[REDACTED FOR PRIVACY]'",
            "display(dallas_sample)"
        ]),
        make_code_cell([
            "# Load clean Austin sample (first 5 rows)",
            "austin_df = pd.read_csv(PROJECT_ROOT / 'data' / 'interim' / 'austin_cad_clean.csv', nrows=5)",
            "print('Austin Columns:', austin_df.columns.tolist())",
            "print('\\nAustin Sample:')",
            "display(austin_df[['incident_number', 'date', 'initial_problem_description', 'final_problem_description']].head())"
        ])
    ]
    
    nb = make_notebook(cells)
    with open(NOTEBOOKS_DIR / "01_download_and_schema_check.ipynb", "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=2)
    print("Generated Notebook 1")

def generate_notebook_2():
    cells = [
        make_markdown_cell([
            "# 02: Unstructured Text Classifier Pilot",
            "",
            "This notebook evaluates the keyword-based Domestic Violence (DV) text classifier on San Francisco's unstructured note fields, reports on data missingness and redactions, and performs overlap diagnostics between structured codes and notes."
        ]),
        make_markdown_cell([
            "## 1. Setup & Imports",
            "We import the packages and the classification logic."
        ]),
        make_code_cell([
            "import os",
            "import pandas as pd",
            "import numpy as np",
            "from pathlib import Path",
            "from pilot_911_dv.src.classify_dv import classify_text",
            "",
            "PROJECT_ROOT = Path(os.getcwd()).resolve().parent",
            "PROCESSED_DIR = PROJECT_ROOT / 'data' / 'processed'"
        ]),
        make_markdown_cell([
            "## 2. Test Classifier on Synthetic Cases",
            "We validate our classifier using synthetic cases to verify correct handling of relationship words and negations."
        ]),
        make_code_cell([
            "synthetic_cases = [",
            "    'RP states husband hit her',",
            "    'boyfriend threatened caller',",
            "    'not dv, verbal only',",
            "    'no domestic violence reported',",
            "    'restraining order violation by ex boyfriend',",
            "    'roommate argument, no weapons',",
            "    'wife says husband choking her',",
            "    'civil standby for property exchange'",
            "]",
            "",
            "results = []",
            "for case in synthetic_cases:",
            "    res = classify_text(case)",
            "    results.append({",
            "        'text': case,",
            "        'dv_notes_flag': res['dv_notes_flag'],",
            "        'dv_negation_flag': res['dv_negation_flag'],",
            "        'dv_keyword_hit': res['dv_keyword_hit']",
            "    })",
            "display(pd.DataFrame(results))"
        ]),
        make_markdown_cell([
            "## 3. Load Classified SF Dataset",
            "Now let's load the classified SF CAD calls. To comply with privacy rules, raw text notes have been stripped from public outputs."
        ]),
        make_code_cell([
            "df = pd.read_csv(PROCESSED_DIR / 'sf_calls_classified.csv')",
            "print(f'Dataset size: {len(df)} rows')",
            "display(df[['cad_number', 'date', 'call_type_original_desc', 'dv_structured_flag', 'dv_notes_flag', 'dv_combined_flag', 'text_available_flag', 'text_redacted_flag']].head(10))"
        ]),
        make_markdown_cell([
            "## 4. Missingness, Redaction, and Sensitive Calls",
            "",
            "A critical finding of our exploratory analysis is that **sensitive calls** (such as suicide attempts and structured DV calls) have their original notes entirely omitted/suppressed (set to null) in the public dataset.",
            "Let's compute the share of missing and redacted notes."
        ]),
        make_code_cell([
            "n_total = len(df)",
            "text_available_rate = df['text_available_flag'].mean()",
            "text_redacted_rate = df['text_redacted_flag'].mean()",
            "",
            "print(f'Text available rate (non-null notes): {text_available_rate:.2%}')",
            "print(f'Text redacted rate (sensitive_call = True): {text_redacted_rate:.2%}')",
            "",
            "# Check if any sensitive calls contain notes",
            "sensitive_with_notes = df[df['text_redacted_flag'] == 1]['text_available_flag'].sum()",
            "print(f'Sensitive calls with notes: {sensitive_with_notes}')"
        ]),
        make_markdown_cell([
            "## 5. Overlap Diagnostics: Structured DV vs. Notes-based DV",
            "",
            "Because structured DV call notes are redacted/suppressed, the structured DV and notes-based DV flags are mutually exclusive in this dataset. Notes-based classification acts as an *orthogonal expander*: it identifies DV cases that were coded under general categories (such as 'FIGHT NO WEAPON' or 'WELL BEING CHECK') and thus were *not* flagged as sensitive originally.",
            "Let's inspect this diagnostic."
        ]),
        make_code_cell([
            "n_structured = df['dv_structured_flag'].sum()",
            "n_notes = df['dv_notes_flag'].sum()",
            "n_combined = df['dv_combined_flag'].sum()",
            "n_both = ((df['dv_structured_flag'] == 1) & (df['dv_notes_flag'] == 1)).sum()",
            "",
            "print(f'Structured DV calls count: {n_structured}')",
            "print(f'Notes-based DV calls count: {n_notes}')",
            "print(f'Combined DV calls count: {n_combined}')",
            "print(f'Overlap count (both flags True): {n_both}')",
            "",
            "# Let's show where the notes-based DV calls originally came from",
            "notes_dv_original_types = df[df['dv_notes_flag'] == 1]['call_type_original_desc'].value_counts()",
            "print('\\nOriginal call types for notes-identified DV calls:')",
            "print(notes_dv_original_types.head(10))"
        ]),
        make_markdown_cell([
            "## 6. Keyword Hits Distribution",
            "Let's see what keywords triggered our classifier on the notes-based DV calls."
        ]),
        make_code_cell([
            "kw_hits = df[df['dv_notes_flag'] == 1]['dv_keyword_hit'].value_counts()",
            "print('Top DV keyword hits in notes:')",
            "print(kw_hits.head(10))"
        ])
    ]
    
    nb = make_notebook(cells)
    with open(NOTEBOOKS_DIR / "02_text_dv_classifier_pilot.ipynb", "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=2)
    print("Generated Notebook 2")

def generate_notebook_3():
    cells = [
        make_markdown_cell([
            "# 03: Daily Aggregation and Environmental Shock Merge",
            "",
            "This notebook aggregates San Francisco DV measures into a daily panel, merges daily county-level Air Quality Index (AQI) values, and plots the temporal relationship."
        ]),
        make_markdown_cell([
            "## 1. Setup & Imports",
            "We import the packages and load the processed daily panel."
        ]),
        make_code_cell([
            "import os",
            "import pandas as pd",
            "import numpy as np",
            "import matplotlib.pyplot as plt",
            "from pathlib import Path",
            "",
            "PROJECT_ROOT = Path(os.getcwd()).resolve().parent",
            "PROCESSED_DIR = PROJECT_ROOT / 'data' / 'processed'"
        ]),
        make_markdown_cell([
            "## 2. Load Daily Panel",
            "Let's read `sf_daily_dv_aqi_panel.csv` and display its structure."
        ]),
        make_code_cell([
            "panel = pd.read_csv(PROCESSED_DIR / 'sf_daily_dv_aqi_panel.csv')",
            "panel['date'] = pd.to_datetime(panel['date'])",
            "print(f'Daily panel covers {len(panel)} continuous days from {panel[\"date\"].min().date()} to {panel[\"date\"].max().date()}')",
            "display(panel.head(10))"
        ]),
        make_markdown_cell([
            "## 3. Merge Diagnostics",
            "Let's verify the quality of the daily AQI merge."
        ]),
        make_code_cell([
            "n_days = len(panel)",
            "aqi_merged = panel['aqi'].notna().sum()",
            "aqi_merge_rate = panel['aqi'].notna().mean()",
            "smoke_days = panel['smoke_day'].sum()",
            "extreme_pollution_days = panel['extreme_pollution'].sum()",
            "",
            "print(f'Total days in panel: {n_days}')",
            "print(f'Days with AQI data merged: {aqi_merged} ({aqi_merge_rate:.2%})')",
            "print(f'PM2.5 smoke days (AQI > 50 & PM2.5 defining): {smoke_days}')",
            "print(f'Extreme pollution days (AQI > 100): {extreme_pollution_days}')"
        ]),
        make_markdown_cell([
            "## 4. Visualizations",
            "We display the daily counts of structured DV calls, combined DV calls, and the daily AQI."
        ]),
        make_code_cell([
            "# Load and display the plot generated by our script",
            "from IPython.display import Image, display as ipy_display",
            "plot_path = PROCESSED_DIR / 'dv_aqi_plot.png'",
            "if plot_path.exists():",
            "    ipy_display(Image(filename=str(plot_path)))",
            "else:",
            "    print('Plot file not found. Re-run build_daily_panel.py')"
        ]),
        make_markdown_cell([
            "## 5. Causal Shock Feasibility and Pilot Limitations",
            "",
            "While this pilot demonstrates the feasibility of combining unstructured CAD narrative-derived flags with daily county-level environmental data, several critical empirical limitations must be documented:",
            "",
            "1. **Measurement Error (Suppression bias):** Structured DV call notes are entirely suppressed (redacted) in the public dataset. Thus, we cannot validate the classifier's performance against structured DV labels *on the same call*. We can only evaluate notes-based DV flags for calls initially coded under non-DV labels.",
            "2. **Spatial Coarseness of the Shock:** County-level daily AQI is spatially aggregated. Pollution exposure (e.g. from highways, micro-climates, or local wildfire smoke plumes) varies significantly within San Francisco. A county-level measure is too coarse for robust causal designs.",
            "3. **Confounding and Endogeneity:** Simple time-series correlations are heavily confounded by seasonality, day-of-week reporting effects, extreme heat (which correlates with both pollution and violence), and local holidays. Any future research must incorporate strict weather controls, calendar fixed effects, and spatial variations (such as zipcode or census tract levels) if available.",
            "4. **No Causal Interpretation:** This proof of concept is strictly descriptive and exploratory. It does not establish a causal relationship between pollution and domestic violence."
        ])
    ]
    
    nb = make_notebook(cells)
    with open(NOTEBOOKS_DIR / "03_daily_counts_and_shock_merge.ipynb", "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=2)
    print("Generated Notebook 3")

def main():
    NOTEBOOKS_DIR.mkdir(parents=True, exist_ok=True)
    generate_notebook_1()
    generate_notebook_2()
    generate_notebook_3()

if __name__ == "__main__":
    main()
