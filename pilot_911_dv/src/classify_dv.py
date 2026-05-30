from __future__ import annotations

import re
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
INTERIM_DIR = PROJECT_ROOT / "data" / "interim"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

# Regex patterns for classification
# NEGATION pattern captures phrases like "no dv", "not dv", "unfounded dv", "not domestic", "no domestic", etc.
NEGATION_PATTERN = re.compile(
    r'\b(no dv|not dv|non-dv|non dv|no domestic|not domestic|unfounded dv|no domestic violence|not domestic violence|no ro|not ro)\b',
    re.IGNORECASE
)

# DV relationship & context keywords
DV_PATTERN = re.compile(
    r'\b(domestic|dv|husband|wife|boyfriend|girlfriend|ex[- ]boyfriend|ex[- ]girlfriend|spouse|intimate partner|family fight|family disturbance|family violence|domestic violence|domestic dispute|ro|ro violation|ro viol|restraining order|no-contact order|violated order)\b',
    re.IGNORECASE
)

def classify_text(text: str | None) -> dict:
    """
    Classifies a single text string for domestic violence notes indicators.
    Returns a dict with:
      - dv_notes_flag: bool
      - dv_negation_flag: bool
      - dv_keyword_hit: str
    """
    if not text or not isinstance(text, str):
        return {
            "dv_notes_flag": False,
            "dv_negation_flag": False,
            "dv_keyword_hit": ""
        }
        
    text_lower = text.lower()
    
    # Check negation pattern first
    negation_match = NEGATION_PATTERN.search(text_lower)
    dv_negation_flag = bool(negation_match)
    
    # Check DV keywords
    matches = DV_PATTERN.findall(text_lower)
    unique_matches = sorted(list(set(matches)))
    dv_keyword_hit = ", ".join(unique_matches)
    
    # If it contains negations, notes flag is False. Otherwise True if keywords matched.
    dv_notes_flag = False if dv_negation_flag else bool(unique_matches)
    
    return {
        "dv_notes_flag": dv_notes_flag,
        "dv_negation_flag": dv_negation_flag,
        "dv_keyword_hit": dv_keyword_hit
    }

def main():
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    clean_path = INTERIM_DIR / "sf_calls_clean.csv"
    if not clean_path.exists():
        raise FileNotFoundError(f"Cleaned SF calls not found at {clean_path}")
        
    print(f"Reading cleaned SF calls from {clean_path}...")
    df = pd.read_csv(clean_path)
    
    # Generate structured flag
    df["dv_structured_flag"] = df["call_type_original_desc"].fillna("").str.endswith(" DV").astype(int)
    
    # Generate notes flags by applying classify_text
    notes_classified = df["call_type_original_notes"].astype(str).apply(classify_text)
    
    df["dv_notes_flag"] = [int(item["dv_notes_flag"]) for item in notes_classified]
    df["dv_negation_flag"] = [int(item["dv_negation_flag"]) for item in notes_classified]
    df["dv_keyword_hit"] = [item["dv_keyword_hit"] for item in notes_classified]
    
    # Combined flag: OR of structured and notes flags
    df["dv_combined_flag"] = ((df["dv_structured_flag"] == 1) | (df["dv_notes_flag"] == 1)).astype(int)
    
    # Text available flag: 1 if call_type_original_notes is present and not empty
    df["text_available_flag"] = (
        df["call_type_original_notes"].notna() & 
        (df["call_type_original_notes"].astype(str).str.strip() != "") &
        (df["call_type_original_notes"].astype(str).str.lower() != "nan") &
        (df["call_type_original_notes"].astype(str).str.lower() != "none")
    ).astype(int)
    
    # Text redacted flag: 1 if call was flagged as sensitive (notes suppressed)
    # (Checking the Socrata 'sensitive_call' flag)
    df["text_redacted_flag"] = df["sensitive_call"].fillna(False).astype(bool).astype(int)
    
    # Drop raw note columns and other notes to enforce privacy controls
    cols_to_drop = ["call_type_original_notes", "call_type_final_notes", "dup_cad_number"]
    existing_drops = [col for col in cols_to_drop if col in df.columns]
    df_classified = df.drop(columns=existing_drops)
    
    # Save output
    out_path = PROCESSED_DIR / "sf_calls_classified.csv"
    df_classified.to_csv(out_path, index=False, encoding="utf-8")
    print(f"Classified SF calls saved to {out_path} ({len(df_classified)} rows)")

if __name__ == "__main__":
    main()
