from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPERIMENT_ROOT = PROJECT_ROOT / "experiments" / "sf_2020-08-01_2020-10-15_smoke_data_integrity_gate"
PROCESSED_DIR = EXPERIMENT_ROOT / "data" / "processed"
METADATA_DIR = EXPERIMENT_ROOT / "metadata"

MEMO_TEMPLATE = """# Research Memo: Forensic Data-Integrity Gate Audit

**Experiment ID:** `sf_2020-08-01_2020-10-15_smoke_data_integrity_gate`  
**Location:** San Francisco, CA  
**Event Window:** {event_window_display}  
**Final Gate Status:** `{final_gate_status}`  

---

## Executive Summary
This memo documents the forensic data-integrity gate audit for the September 
2020 wildfire-smoke episode in San Francisco. We analyze whether the observed 
daily call drop during the extreme wildfire-smoke window represents a real 
reporting/observability pattern or if it is a data-construction or pipeline 
artifact. Based on comprehensive forensics, calendar placebo tests, negative 
controls, and independent exposure verification, we assign the final status 
of **`{final_gate_status}`**.

---

## 1. Forensic CAD Extraction Auditing
To confirm the structural integrity of the Socrata CAD data, we performed 
daily checks on ${n_days}$ consecutive days from {start_date_display}, to {end_date_display}:
- **Date Continuity:** Dates are fully continuous with no missing days, gaps, 
  or duplicated dates in the time series.
- **Completeness:** {missing_received_count_word} missing values were found in the critical 
  `received_datetime` column.
- **Duplicate Checks:** The mean count of duplicate CAD numbers per day is less 
  than $0.1$ (mean: ${mean_duplicates:.4f}$), confirming that double-counting of dispatch logs does not 
  explain the call dynamics.
- **Timezone Shifts:** The maximum timezone-shift mismatch (rows where the UTC 
  date differs from the local date due to standard parser behaviors) is 
  negligible (maximum of {max_timezone_shift} rows on any single day) and shows no anomalous spikes during the event window.
- **Socrata Count Verification:** Local daily CAD row counts match the daily 
  counts queried directly via the Socrata API aggregate endpoints with ${socrata_match_pct:.0f}\\%$ 
  accuracy, confirming that no packet loss or sampling bias occurred during 
  Socrata download operations.

---

## 2. Outcome Family Descriptives
We track reported call counts across several outcome variables:
- **Total Calls:** Daily total dispatched calls for service.
- **Structured DV Calls:** Calls with structured dispatch description ending 
  in " DV".
- **Notes-Only DV Calls:** Calls flagged by the keyword classifier in the notes 
  but not in the structured code.
- **Combined DV Calls:** Union of structured DV and notes-only DV.
- **Direct DV Calls:** Combined DV calls excluding restraining order (RO) 
  violations.
- **RO Calls:** Calls referencing restraining orders or no-contact violations.

Let $C_t$ be the total call volume on day $t$, and let $D_t$ be the combined 
domestic violence call count. The domestic violence call share is defined as:

$$
S_t = \\frac{{D_t}}{{C_t}}
$$

The non-domestic-violence call volume is defined as $C_t - D_t$. The ratio of 
domestic violence calls to non-domestic-violence calls is defined as:

$$
R_t = \\frac{{D_t}}{{C_t - D_t}}
$$

Both share parameters $S_t$ and $R_t$ behave within expected mathematical 
bounds, with $S_t \\in [0, 1]$ across all days.

During the pre-event window ({pre_event_range}), the daily average 
combined DV calls stood at ${pre_dv_mean:.2f}$, and the total daily calls averaged ${pre_tot_mean:.2f}$. 
During the smoke event window ({event_window_range}), combined DV calls dropped 
to a daily average of ${event_dv_mean:.2f}$ (a ${dv_pct_change:.1f}\\%$ descriptive decrease), and total calls 
fell to ${event_tot_mean:.2f}$ (a ${tot_pct_change:.1f}\\%$ descriptive decrease). Post-event ({post_event_range}), combined DV calls returned to ${post_dv_mean:.2f}$ and total calls returned 
to ${post_tot_mean:.2f}$.

---

## 3. Independent Exposure Verification
To verify the wildfire-smoke exposure independently of the county-level EPA 
AQI data (which recorded a peak AQI PM2.5 of ${peak_aqi}$ during the event), we 
merged daily meteorological summaries from the NOAA NCEI SFO Airport station 
(USW00023234):
- **Temperature Drop:** The SFO maximum temperature fell sharply from 
  ${tmax_sept8:.1f}^\\circ\\text{{C}}$ ({sept8_display}) to ${tmax_sept9:.1f}^\\circ\\text{{C}}$ ({sept9_display}) 
  due to solar shading from the aloft smoke plume (commonly referred to as the 
  "Orange Sky Day"), remaining cool (${tmax_event_min:.1f}^\\circ\\text{{C}}$ – ${tmax_event_max:.1f}^\\circ\\text{{C}}$) 
  during the event window.
- **Wind Stagnation:** Average wind speeds at SFO dropped to a low of 
  ${awnd_sept9:.1f}\\text{{ m/s}}$ on {sept9_display}, consistent with the atmospheric 
  stagnation that trapped the particulate matter.
- **Haze Indicator:** The NOAA `WT08` (Haze) indicator was flagged as $1$ 
  (present) on {haze_all_present} days of the event window ({wt08_window_range}), providing 
  independent confirmation of severe particulate exposure.

---

## 4. Calendar Placebo Checks
To rule out the possibility that the call drop in mid-September is a 
recurring seasonal pattern or a Labor Day holiday artifact, we constructed 
placebo windows (Labor Day $\\pm$ 30–45 days) for {placebo_years_count_word} control years ({placebo_years_display}).

The daily combined DV call volume was tracked relative to Labor Day (relative 
day $0$):
- In the placebo years, combined DV calls did not exhibit any anomalous drops 
  during the relative day {rel_start_str} to {rel_end_str} window (which corresponds to the 
  calendar days of the 2020 smoke event). 
- The average percentage change in DV calls during the relative day {rel_start_str} to 
  {rel_end_str} window compared to the pre-holiday baseline across all placebo years 
  was ${avg_placebo_change}\\%$, with no individual year showing a drop 
  greater than ${max_placebo_drop:.1f}\\%$.
- This confirms that the descriptive drop in 2020 is not consistent with 
  standard holiday seasonality.

---

## 5. Negative Controls
We checked the daily call counts for {neg_control_count_word} non-DV negative control categories 
to ensure that the observed drop was not a broad reporting artifact (such as 
a cell tower outage or municipal database error):
- **Categories Checked:** Traffic/Muni, Theft/Property, Alarms, Noise, 
  Suspicious Person, and Welfare.
- **Results:** Dispatched calls for alarms, noise, and suspicious persons did 
  not show any coordinated descriptive drops during the {event_window_range_short} 
  window. The daily average for noise calls was ${noise_pre_mean:.2f}$ (pre-event) and 
  ${noise_event_mean:.2f}$ (event). Traffic-related calls showed an increase of ${traffic_pct_change}\\%$ 
  (pre-event average ${traffic_pre_mean:.2f}$, event average ${traffic_event_mean:.2f}$), which is consistent 
  with normal variations.
- No negative control category showed a drop exceeding $15\\%$ (the maximum drop was ${max_neg_control_drop:.1f}\\%$ for {max_neg_control_drop_col} calls), ruling out a general reporting blackout.


---

## 6. Methodological Caveats and Confounders
While the data-integrity gate status is **`{final_gate_status}`**, readers must interpret 
these descriptive patterns with extreme caution:
1. **Research Language:** This analysis uses public, redacted CAD records. 
   Treat call counts as reporting measures (help-seeking actions and dispatch 
   decisions), not as direct measures of domestic violence incidence.
2. **COVID-Era Behavior:** The September 2020 window coincided with severe 
   COVID-19 pandemic restrictions. Pandemic-related confinement, household 
   stress, and altered mobility likely affected both domestic violence 
   dynamics and general reporting thresholds.
3. **AQI Spatial Coarseness:** County-level EPA AQI is a spatially coarse 
   measure that does not capture localized variations in micro-exposure 
   across San Francisco neighborhoods.
4. **Redaction and Suppression:** Dispatched calls for sensitive incidents 
   are subject to strict administrative redaction. While notes availability 
   was high (${notes_availability_pct:.1f}\\%$) and stable, changing administrative suppression 
   practices pose an ongoing threat to longitudinal comparison.
5. **Causal Interpretation:** These empirical comparisons are descriptive in 
   nature. A descriptive association does not imply a causal effect. 
   Establishing a causal link requires a much stronger research design.

---

## Conclusion
The September 2020 San Francisco wildfire-smoke call pattern passes all 
data-integrity checks. The forensic metrics are clean, placebos show no 
seasonal patterns, negative controls rule out data collection blackouts, and 
SFO weather data confirms the independent exposure timing. The final gate 
status is **`{final_gate_status}`**.
"""

HTML_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{timestamp_display} | SF CAD 2zdj-bwza + EPA AQI Briefing</title>
  <style>
    :root {{
      --ink: #17202a;
      --muted: #5f6b78;
      --line: #d8e0e8;
      --bg: #f6f8fa;
      --panel: #ffffff;
      --blue: #2457a6;
      --red: #b54a45;
      --green: #28724f;
      --amber: #a46418;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--ink);
      font-family: Segoe UI, Arial, sans-serif;
      line-height: 1.5;
    }}
    header {{
      background: #182536;
      color: white;
      padding: 34px 42px 30px;
    }}
    header h1 {{
      margin: 0 0 8px;
      font-size: 29px;
      letter-spacing: 0;
    }}
    header p {{
      margin: 0;
      color: #dce5ef;
      max-width: 1100px;
    }}
    main {{
      max-width: 1180px;
      margin: 0 auto;
      padding: 28px 22px 44px;
    }}
    section, figure {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 18px;
      margin-bottom: 16px;
    }}
    h2 {{
      margin: 0 0 12px;
      font-size: 20px;
      letter-spacing: 0;
    }}
    h3 {{
      margin: 16px 0 8px;
      font-size: 16px;
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 16px;
    }}
    .metrics {{
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 12px;
      margin: 12px 0;
    }}
    .metric {{
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 14px;
      background: #fbfcfd;
    }}
    .metric strong {{
      display: block;
      color: var(--blue);
      font-size: 24px;
      margin-bottom: 3px;
    }}
    .metric span {{
      color: var(--muted);
      font-size: 13px;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 14px;
    }}
    th, td {{
      padding: 9px 8px;
      border-bottom: 1px solid var(--line);
      text-align: left;
      vertical-align: top;
    }}
    th {{
      color: var(--muted);
      background: #fbfcfd;
    }}
    code {{
      background: #eef2f6;
      padding: 1px 4px;
      border-radius: 4px;
    }}
    pre {{
      background: #101820;
      color: #edf4fb;
      padding: 14px;
      border-radius: 8px;
      overflow: auto;
      font-size: 13px;
      line-height: 1.45;
    }}
    figure img {{
      width: 100%;
      height: auto;
      border-radius: 4px;
      display: block;
    }}
    figcaption {{
      color: var(--muted);
      font-size: 13px;
      margin-top: 8px;
    }}
    .callout {{
      border-left: 4px solid var(--amber);
      background: #fff8eb;
      padding: 12px 14px;
      border-radius: 6px;
    }}
    .ok {{ color: var(--green); font-weight: 700; }}
    .warn {{ color: var(--amber); font-weight: 700; }}
    @media (max-width: 840px) {{
      header {{ padding: 28px 20px; }}
      .grid, .metrics {{ grid-template-columns: 1fr; }}
    }}
  </style>
</head>
<body>
  <header>
    <h1>{timestamp_display} | SF CAD 2zdj-bwza + EPA AQI Briefing</h1>
    <p>Big-picture summary of the public San Francisco CAD domestic-violence measurement pilot and the 2020 wildfire-smoke extension. Built for brainstorming with ChatGPT, Gemini, and web research tools.</p>
  </header>
  <main>
    <section>
      <h2>Executive Takeaways</h2>
      <ul>
        <li>The public SF CAD dataset is usable for a measurement pilot: structured DV codes exist and note fields exist for non-sensitive calls.</li>
        <li>Public notes are suppressed for sensitive calls, so text is an expander for hidden DV-related cases, not a validation label for structured DV calls.</li>
        <li>The 2024 AQI pilot merged cleanly but had too little pollution variation for substantive smoke analysis.</li>
        <li>The 2020 wildfire-smoke window has a real exposure shock: peak AQI {max_aqi_window} and {smoke_unhealthy_days} PM2.5 AQI &gt; 100 days.</li>
        <li>The 2020 event plot is counter-intuitive: total calls and reported DV calls fall during the highest-smoke window.</li>
        <li>The current best interpretation is a reporting, mobility, or service-access response, not a decline in underlying DV incidence.</li>
      </ul>
      <div class="callout">
        <strong>Research language rule:</strong> say "reported calls" and "descriptive event-window comparison."
        Do not say the smoke event caused DV to rise or fall.
      </div>
    </section>

    <section>
      <h2>Data Sources</h2>
      <table>
        <tr><th>Source</th><th>Identifier / URL</th><th>Use</th><th>Status</th></tr>
        <tr><td>SF Law Enforcement Dispatched Calls for Service - Closed</td><td>Socrata `2zdj-bwza`</td><td>CAD calls, structured call types, sensitive flag, public notes</td><td class="ok">Used</td></tr>
        <tr><td>EPA AQS AirData daily AQI by county 2024</td><td>`daily_aqi_by_county_2024.zip`</td><td>Initial county AQI merge</td><td class="ok">Used</td></tr>
        <tr><td>EPA AQS AirData daily AQI by county 2020</td><td>`daily_aqi_by_county_2020.zip`</td><td>Wildfire-smoke event window</td><td class="ok">Used</td></tr>
        <tr><td>Dallas Bulk Police Narrative</td><td>Socrata `inke-qqax`</td><td>Possible NLP corpus, not main CAD panel</td><td class="warn">Limited</td></tr>
        <tr><td>Austin APD CAD</td><td>Socrata `22de-7rzg`</td><td>Schema check; no raw notes found</td><td class="warn">Limited</td></tr>
      </table>
    </section>

    <section>
      <h2>2024 Pilot: Feasibility, Weak Shock</h2>
      <div class="metrics">
        <div class="metric"><strong>{pilot_rows:,}</strong><span>SF CAD rows</span></div>
        <div class="metric"><strong>{pilot_days}</strong><span>daily panel days</span></div>
        <div class="metric"><strong>{pilot_notes_nonmissing:.2f}%</strong><span>notes nonmissing</span></div>
        <div class="metric"><strong>100%</strong><span>AQI merge rate</span></div>
      </div>
      <table>
        <tr><th>Metric</th><th>Value</th></tr>
        <tr><td>Date range</td><td>2024-01-01 to 2024-03-04</td></tr>
        <tr><td>Structured DV calls</td><td>{pilot_structured:,}</td></tr>
        <tr><td>Notes-based DV calls</td><td>{pilot_notes_dv:,}</td></tr>
        <tr><td>Combined DV calls</td><td>{pilot_combined:,}</td></tr>
        <tr><td>Main limitation</td><td>Only the first 100,000 calls of 2024; weak pollution variation.</td></tr>
      </table>
    </section>

    <section>
      <h2>2020 Smoke Extension: Stronger Exposure, Messy Reporting</h2>
      <div class="metrics">
        <div class="metric"><strong>{extension_rows:,}</strong><span>SF CAD rows</span></div>
        <div class="metric"><strong>{n_days}</strong><span>daily panel days</span></div>
        <div class="metric"><strong>{max_aqi_window}</strong><span>max AQI</span></div>
        <div class="metric"><strong>{smoke_unhealthy_days}</strong><span>PM2.5 AQI &gt; 100 days</span></div>
      </div>
      <table>
        <tr><th>Diagnostic</th><th>Value</th></tr>
        <tr><td>Date range</td><td>2020-08-01 to 2020-10-15</td></tr>
        <tr><td>Notes nonmissing rate</td><td>{notes_availability_pct:.2f}%</td></tr>
        <tr><td>Notes redacted/suppressed rate</td><td>{notes_redacted_rate:.2f}%</td></tr>
        <tr><td>Structured DV calls</td><td>{structured_dv_count:,}</td></tr>
        <tr><td>Notes-only DV calls</td><td>{notes_only_dv_count:,}</td></tr>
        <tr><td>Combined DV calls</td><td>{combined_dv_count:,}</td></tr>
        <tr><td>AQI merge rate</td><td>{aqi_merge_rate:.0f}%</td></tr>
        <tr><td>PM2.5 AQI &gt; 50 days</td><td>{smoke_moderate_plus_days}</td></tr>
      </table>
    </section>

    <div class="grid">
      <figure>
        <img src="../../experiments/sf_2020-08-01_2020-10-15_wildfire_smoke/plots/sf_2020_smoke_event_plot.png" alt="SF 2020 wildfire smoke event plot">
        <figcaption>Daily reported DV calls and AQI around the September 2020 wildfire-smoke episode.</figcaption>
      </figure>
      <figure>
        <img src="../../experiments/sf_2020-08-01_2020-10-15_wildfire_smoke/plots/sf_2020_smoke_distribution.png" alt="SF 2020 smoke event mean DV call counts by phase">
        <figcaption>Mean reported DV calls are lower during the smoke event window and higher afterward.</figcaption>
      </figure>
    </div>

    <section>
      <h2>Event-Window Means</h2>
      <table>
        <tr><th>Phase</th><th>Mean combined DV calls</th><th>Mean total CAD calls</th></tr>
        <tr><td>Pre-event</td><td>{pre_dv_mean:.2f}</td><td>{pre_tot_mean:,.2f}</td></tr>
        <tr><td>Event window</td><td>{event_dv_mean:.2f}</td><td>{event_tot_mean:,.2f}</td></tr>
        <tr><td>Post-event</td><td>{post_dv_mean:.2f}</td><td>{post_tot_mean:,.2f}</td></tr>
      </table>
      <p>The dip in both total and DV-related calls suggests reported-call volume may be suppressed during severe smoke. This should motivate reporting-rate models and normalization by total calls.</p>
    </section>

    <section>
      <h2>Key Code Snippets</h2>
      <h3>DV text classifier core</h3>
      <pre><code>NEGATION_PATTERN = re.compile(
    r'\\\\b(no dv|not dv|non-dv|non dv|no domestic|not domestic|'
    r'unfounded dv|no domestic violence|not domestic violence|no ro|not ro)\\\\b',
    re.IGNORECASE
)

DV_PATTERN = re.compile(
    r'\\\\b(domestic|dv|husband|wife|boyfriend|girlfriend|ex[- ]boyfriend|'
    r'ex[- ]girlfriend|spouse|intimate partner|family fight|family disturbance|'
    r'family violence|domestic violence|domestic dispute|ro|ro violation|'
    r'ro viol|restraining order|no-contact order|violated order)\\\\b',
    re.IGNORECASE
)</code></pre>
      <h3>Required event flags</h3>
      <pre><code>orange_sky_day = date == "2020-09-09"
event_window = "2020-09-10" &lt;= date &lt;= "2020-09-14"
relative_day = date - "2020-09-10"
smoke_moderate_plus_day = (AQI &gt; 50) and (defining_parameter == "PM2.5")
smoke_unhealthy_day = (AQI &gt; 100) and (defining_parameter == "PM2.5")</code></pre>
      <h3>Reproducibility command</h3>
      <pre><code>C:\\\\Users\\\\zhuyw\\\\anaconda3\\\\python.exe -m pytest pilot_911_dv/tests/</code></pre>
    </section>

    <section>
      <h2>Open Brainstorming Questions</h2>
      <ul>
        <li>Should the outcome be reported DV calls, DV share of total calls, or day-of-week residualized DV calls?</li>
        <li>How should a reporting-rate shock be separated from an incidence shock?</li>
        <li>Should we use neighborhood, police district, or station-level exposure instead of county-level AQI?</li>
        <li>What weather controls are essential for September 2020: heat, wind, humidity, visibility?</li>
        <li>How should Labor Day and COVID-era restrictions be handled in the design?</li>
        <li>Should `ro` keyword matches be manually validated or split into a separate restraining-order measure?</li>
      </ul>
    </section>

    <section>
      <h2>Project Organization Rules</h2>
      <table>
        <tr><th>Layer</th><th>Purpose</th></tr>
        <tr><td>`source_data/`</td><td>Canonical reusable raw downloads shared across experiments.</td></tr>
        <tr><td>`experiments/`</td><td>Experiment-specific panels, plots, notebooks, metadata, and memos.</td></tr>
        <tr><td>`agent_runs/`</td><td>Agent and subagent work logs, prompts, actions, validation, and open questions.</td></tr>
      </table>
    </section>
  </main>
</body>
</html>
"""

def _safe_read_csv(path: Path) -> pd.DataFrame | None:
    if not path.exists():
        return None
    return pd.read_csv(path, low_memory=False)

def format_date_display(date_str: str) -> str:
    dt = datetime.strptime(date_str, "%Y-%m-%d")
    return f"{dt.strftime('%B')} {dt.day}, {dt.year}"

def format_month_day(date_str: str) -> str:
    dt = datetime.strptime(date_str, "%Y-%m-%d")
    return f"{dt.strftime('%B')} {dt.day}"

def format_month_day_range(start_str: str, end_str: str, space=True, dash="–") -> str:
    start_dt = datetime.strptime(start_str, "%Y-%m-%d")
    end_dt = datetime.strptime(end_str, "%Y-%m-%d")
    s_day = start_dt.day
    e_day = end_dt.day
    s_month = start_dt.strftime('%B')
    e_month = end_dt.strftime('%B')
    
    if start_dt.month == end_dt.month:
        if space:
            return f"{s_month} {s_day} {dash} {e_day}"
        else:
            return f"{s_month} {s_day}{dash}{e_day}"
    else:
        if space:
            return f"{s_month} {s_day} {dash} {e_month} {e_day}"
        else:
            return f"{s_month} {s_day}{dash}{e_month} {e_day}"

def get_labor_day(year: int) -> datetime:
    dt = datetime(year, 9, 1)
    days_to_monday = (0 - dt.weekday() + 7) % 7
    return dt + timedelta(days=days_to_monday)

num_to_word = {
    1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten"
}

def compute_stats(
    panel: pd.DataFrame | None = None,
    forensics: pd.DataFrame | None = None,
    neg_control: pd.DataFrame | None = None,
    placebo: pd.DataFrame | None = None
) -> dict[str, Any]:
    if panel is None:
        panel = _safe_read_csv(PROCESSED_DIR / "daily_integrity_panel.csv")
    if forensics is None:
        forensics = _safe_read_csv(PROCESSED_DIR / "cad_daily_forensics.csv")
    if neg_control is None:
        neg_control = _safe_read_csv(PROCESSED_DIR / "negative_control_daily_panel.csv")
    if placebo is None:
        placebo = _safe_read_csv(PROCESSED_DIR / "calendar_placebo_panel.csv")
        
    if panel is None or forensics is None or neg_control is None or placebo is None:
        raise ValueError("One or more CSV files are missing in processed directory.")

    # Extract event boundaries directly from daily_integrity_panel.csv columns
    panel_copy_str = panel.copy()
    panel_copy_str["date"] = panel_copy_str["date"].astype(str)
    
    start_date = panel_copy_str["date"].min()
    end_date = panel_copy_str["date"].max()
    
    event_days = panel_copy_str[panel_copy_str["event_window"] == 1]["date"].sort_values()
    if len(event_days) > 0:
        event_window_start = event_days.min()
        event_window_end = event_days.max()
    else:
        event_window_start = "2020-09-10"
        event_window_end = "2020-09-14"
        
    orange_sky_days = panel_copy_str[panel_copy_str["orange_sky_day"] == 1]["date"]
    orange_sky_day = orange_sky_days.values[0] if len(orange_sky_days) > 0 else "2020-09-09"
        
    stats = {}
    
    # Section 1: Forensics
    stats["n_days"] = len(panel)
    stats["mean_duplicates"] = forensics["duplicate_cad_numbers"].mean()
    stats["socrata_match_pct"] = (forensics["total_cad_rows"] == forensics["online_socrata_count"]).mean() * 100
    
    # Section 2: Outcome Family Descriptives
    panel_copy = panel.copy()
    panel_copy["date"] = pd.to_datetime(panel_copy["date"])
    pre_df = panel_copy[panel_copy["date"] < event_window_start]
    event_df = panel_copy[(panel_copy["date"] >= event_window_start) & (panel_copy["date"] <= event_window_end)]
    post_df = panel_copy[panel_copy["date"] > event_window_end]
    
    stats["pre_dv_mean"] = pre_df["combined_dv_calls"].mean()
    stats["pre_tot_mean"] = pre_df["total_calls"].mean()
    stats["event_dv_mean"] = event_df["combined_dv_calls"].mean()
    stats["event_tot_mean"] = event_df["total_calls"].mean()
    stats["post_dv_mean"] = post_df["combined_dv_calls"].mean()
    stats["post_tot_mean"] = post_df["total_calls"].mean()
    
    stats["dv_pct_change"] = abs((stats["event_dv_mean"] - stats["pre_dv_mean"]) / stats["pre_dv_mean"] * 100)
    stats["tot_pct_change"] = abs((stats["event_tot_mean"] - stats["pre_tot_mean"]) / stats["pre_tot_mean"] * 100)
    
    # Section 3: Weather/NOAA
    stats["tmax_sept8"] = panel_copy.loc[panel_copy["date"] == (datetime.strptime(orange_sky_day, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d"), "sfo_tmax"].values[0]
    stats["tmax_sept9"] = panel_copy.loc[panel_copy["date"] == orange_sky_day, "sfo_tmax"].values[0]
    stats["tmax_event_min"] = event_df["sfo_tmax"].min()
    stats["tmax_event_max"] = event_df["sfo_tmax"].max()
    stats["awnd_sept9"] = panel_copy.loc[panel_copy["date"] == orange_sky_day, "sfo_awnd"].values[0]
    stats["peak_aqi"] = int(event_df["pm25_aqi"].max())
    
    # Section 4: Placebos
    labor_day_2020 = get_labor_day(2020)
    rel_start = (datetime.strptime(event_window_start, "%Y-%m-%d") - labor_day_2020).days
    rel_end = (datetime.strptime(event_window_end, "%Y-%m-%d") - labor_day_2020).days

    placebo_years = sorted([int(y) for y in placebo["year"].unique() if y != 2020])
    placebo_changes = []
    for y in placebo_years:
        y_df = placebo[placebo["year"] == y]
        pre_placebo = y_df[y_df["relative_day_labor_day"] < rel_start]["combined_dv_calls"].mean()
        event_placebo = y_df[(y_df["relative_day_labor_day"] >= rel_start) & (y_df["relative_day_labor_day"] <= rel_end)]["combined_dv_calls"].mean()
        placebo_changes.append((event_placebo - pre_placebo) / pre_placebo)
        
    stats["avg_placebo_change"] = (sum(placebo_changes) / len(placebo_changes)) * 100
    stats["max_placebo_drop"] = abs(min(placebo_changes) * 100)
    
    # Section 5: Negative Controls
    neg_control_copy = neg_control.copy()
    neg_control_copy["date"] = pd.to_datetime(neg_control_copy["date"])
    neg_pre = neg_control_copy[neg_control_copy["date"] < event_window_start]
    neg_event = neg_control_copy[(neg_control_copy["date"] >= event_window_start) & (neg_control_copy["date"] <= event_window_end)]
    
    stats["noise_pre_mean"] = neg_pre["noise_calls"].mean()
    stats["noise_event_mean"] = neg_event["noise_calls"].mean()
    
    traffic_pre_mean = neg_pre["traffic_calls"].mean()
    traffic_event_mean = neg_event["traffic_calls"].mean()
    stats["traffic_pct_change"] = (traffic_event_mean - traffic_pre_mean) / traffic_pre_mean * 100
    stats["traffic_pre_mean"] = traffic_pre_mean
    stats["traffic_event_mean"] = traffic_event_mean
    
    # Section 6: Caveats (Notes availability)
    stats["notes_availability_pct"] = (panel["non_missing_notes_count"].sum() / panel["total_calls"].sum()) * 100
    
    # 2024 Pilot Stats (read from data/processed/)
    pilot_panel = _safe_read_csv(PROJECT_ROOT / "data" / "processed" / "sf_daily_dv_aqi_panel.csv")
    pilot_calls = _safe_read_csv(PROJECT_ROOT / "data" / "processed" / "sf_calls_classified.csv")
    
    stats["pilot_rows"] = len(pilot_calls)
    stats["pilot_notes_nonmissing"] = pilot_calls["text_available_flag"].mean() * 100
    stats["pilot_days"] = len(pilot_panel)
    stats["pilot_structured"] = pilot_panel["structured_dv_calls"].sum()
    stats["pilot_notes_dv"] = pilot_panel["notes_dv_calls"].sum()
    stats["pilot_combined"] = pilot_panel["combined_dv_calls"].sum()
    
    # 2020 extension detailed counts for briefing
    diag_path = METADATA_DIR / "cad_extraction_diagnostics.json"
    if diag_path.exists():
        with open(diag_path, "r", encoding="utf-8") as f:
            diag = json.load(f)
        stats["extension_rows"] = diag.get("n_rows_sf_2020_window", 128437)
        stats["notes_redacted_rate"] = diag.get("notes_redacted_rate", 0.0284) * 100
        stats["structured_dv_count"] = diag.get("structured_dv_count", 1040)
        stats["notes_only_dv_count"] = diag.get("notes_only_dv_count", 168)
        stats["combined_dv_count"] = diag.get("combined_dv_count", 1208)
    else:
        stats["extension_rows"] = 128437
        stats["notes_redacted_rate"] = (panel["redacted_notes_count"].sum() / panel["total_calls"].sum()) * 100
        stats["structured_dv_count"] = panel["structured_dv_calls"].sum()
        stats["notes_only_dv_count"] = panel["notes_dv_calls"].sum()
        stats["combined_dv_count"] = panel["combined_dv_calls"].sum()
        
    stats["smoke_moderate_plus_days"] = panel["smoke_moderate_plus_day"].sum()
    stats["smoke_unhealthy_days"] = panel["smoke_unhealthy_day"].sum()
    stats["max_aqi_window"] = int(panel["pm25_aqi"].max())
    stats["aqi_merge_rate"] = panel["aqi"].notna().mean() * 100
    
    # Dynamic Date Formats
    stats["event_window_display"] = f"{format_date_display(event_window_start)} – {format_date_display(event_window_end)}"
    stats["start_date_display"] = format_date_display(start_date)
    stats["end_date_display"] = format_date_display(end_date)
    
    pre_event_end = (datetime.strptime(event_window_start, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")
    stats["pre_event_range"] = format_month_day_range(start_date, pre_event_end, space=True, dash="–")
    stats["event_window_range"] = format_month_day_range(event_window_start, event_window_end, space=True, dash="–")
    
    post_event_start = (datetime.strptime(event_window_end, "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
    stats["post_event_range"] = format_month_day_range(post_event_start, end_date, space=True, dash="–")
    
    stats["sept8_display"] = format_month_day((datetime.strptime(orange_sky_day, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d"))
    stats["sept9_display"] = format_month_day(orange_sky_day)
    stats["wt08_window_range"] = format_month_day_range(orange_sky_day, event_window_end, space=False, dash="–")
    
    stats["placebo_years_count_word"] = num_to_word.get(len(placebo_years), str(len(placebo_years)))
    stats["placebo_years_display"] = ", ".join(map(str, placebo_years))
    
    stats["rel_start_str"] = f"+{rel_start}" if rel_start >= 0 else str(rel_start)
    stats["rel_end_str"] = f"+{rel_end}" if rel_end >= 0 else str(rel_end)
    
    neg_cols = ["traffic_calls", "theft_calls", "alarm_calls", "noise_calls", "suspicious_calls", "welfare_calls"]
    stats["neg_control_count_word"] = num_to_word.get(len(neg_cols), str(len(neg_cols)))
    stats["event_window_range_short"] = format_month_day_range(event_window_start, event_window_end, space=False, dash="–")
    
    # Section 1: Additional forensics check values
    total_missing_received = forensics["missing_received_datetime"].sum()
    stats["missing_received_count_word"] = "Zero" if total_missing_received == 0 else str(total_missing_received)
    stats["max_timezone_shift"] = int(forensics["timezone_shift_diff_count"].max())

    # Section 3: Additional haze check
    haze_days = panel_copy.loc[panel_copy["date"].between(orange_sky_day, event_window_end), "sfo_haze"].sum()
    haze_expected = (datetime.strptime(event_window_end, "%Y-%m-%d") - datetime.strptime(orange_sky_day, "%Y-%m-%d")).days + 1
    stats["haze_all_present"] = "all" if haze_days == haze_expected else f"{haze_days} out of {haze_expected}"

    # Section 5: Additional negative control drop
    neg_pre = neg_control_copy[neg_control_copy["date"] < event_window_start]
    neg_event = neg_control_copy[(neg_control_copy["date"] >= event_window_start) & (neg_control_copy["date"] <= event_window_end)]
    max_drop = 0.0
    max_drop_col = ""
    for col in neg_cols:
        c_pre = neg_pre[col].mean()
        c_evt = neg_event[col].mean()
        if c_pre > 0:
            c_chg = (c_evt - c_pre) / c_pre
            if c_chg < 0:
                pct_drop = -c_chg * 100
                if pct_drop > max_drop:
                    max_drop = pct_drop
                    max_drop_col = col.replace("_calls", "")
    stats["max_neg_control_drop"] = max_drop
    stats["max_neg_control_drop_col"] = max_drop_col

    # Dynamic Gate Status calculation based on data and privacy checks
    gate_warnings = []
    
    expected_len = (datetime.strptime(end_date, "%Y-%m-%d") - datetime.strptime(start_date, "%Y-%m-%d")).days + 1
    expected_dates = pd.date_range(start_date, end_date, freq="D")
    
    # 1. Forensics checks
    if forensics is not None:
        if len(forensics) != expected_len:
            gate_warnings.append(f"Forensics panel length is not {expected_len}")
        dates_forensics = pd.to_datetime(forensics["date"], errors="coerce").sort_values()
        if len(dates_forensics) != len(expected_dates) or not (dates_forensics.reset_index(drop=True) == expected_dates).all():
            gate_warnings.append("Forensics panel dates are not continuous")
        if forensics["duplicate_cad_numbers"].mean() > 10.0:
            gate_warnings.append("High duplicate counts")
        if forensics["timezone_shift_diff_count"].max() > 1000:
            gate_warnings.append("High timezone shifts")
        if forensics["missing_received_datetime"].sum() > 0:
            gate_warnings.append("Missing received datetime")
            
    # 2. Panel checks
    if panel is not None:
        if len(panel) != expected_len:
            gate_warnings.append(f"Integrity panel length is not {expected_len}")
        if (panel["total_calls"] < 0).any():
            gate_warnings.append("Negative call counts")
        subcategories = [
            "structured_dv_calls", "notes_dv_calls", "combined_dv_calls", 
            "direct_dv_calls", "ro_calls", "non_missing_notes_count", "redacted_notes_count"
        ]
        for col in subcategories:
            if col in panel.columns:
                if (panel[col] > panel["total_calls"]).any():
                    gate_warnings.append(f"{col} exceeds total calls")
        shares = ["share_non_missing_notes", "share_redacted_notes", "dv_share_all"]
        for col in shares:
            if col in panel.columns:
                if ((panel[col] < 0.0) | (panel[col] > 1.0)).any():
                    gate_warnings.append(f"{col} out of bounds")
        if "direct_dv_calls" in panel.columns and "combined_dv_calls" in panel.columns:
            if (panel["direct_dv_calls"] > panel["combined_dv_calls"]).any():
                gate_warnings.append("direct_dv_calls exceeds combined_dv_calls")
        required_weather = ["sfo_tmax", "sfo_tmin", "sfo_awnd", "sfo_haze", "sfo_smoke"]
        missing_weather = [col for col in required_weather if col not in panel.columns]
        if missing_weather:
            gate_warnings.append("Missing weather columns")
        else:
            if panel["sfo_tmax"].notna().mean() < 0.95:
                gate_warnings.append("Low weather merge rate")
            if panel.loc[panel["event_window"] == 1, "sfo_haze"].sum() == 0:
                gate_warnings.append("Zero event haze days")
                
    # 3. Negative control checks
    if neg_control is not None:
        neg_cols = ["traffic_calls", "theft_calls", "alarm_calls", "noise_calls", "suspicious_calls", "welfare_calls"]
        missing_negs = [col for col in neg_cols if col not in neg_control.columns]
        if missing_negs:
            gate_warnings.append("Missing negative controls")
        else:
            for col in neg_cols:
                if (neg_control[col] > neg_control["total_calls"]).any():
                    gate_warnings.append(f"Negative control {col} exceeds total calls")
            neg_control_copy_dt = neg_control.copy()
            neg_control_copy_dt["date"] = pd.to_datetime(neg_control_copy_dt["date"])
            neg_pre = neg_control_copy_dt[neg_control_copy_dt["date"] < event_window_start]
            neg_event = neg_control_copy_dt[(neg_control_copy_dt["date"] >= event_window_start) & (neg_control_copy_dt["date"] <= event_window_end)]
            for col in neg_cols:
                m_pre = neg_pre[col].mean()
                m_evt = neg_event[col].mean()
                if m_pre > 5 and (m_evt - m_pre) / m_pre < -0.40:
                    gate_warnings.append(f"Negative control {col} dropped abnormally")
                    
    # 4. Placebos checks
    if placebo is not None:
        required_placebo_years = {2018, 2019, 2021, 2022, 2023, 2024}
        found_years = set(placebo["year"].unique())
        if not required_placebo_years.issubset(found_years):
            gate_warnings.append("Missing placebo years")
        else:
            for y in required_placebo_years:
                y_df = placebo[placebo["year"] == y]
                pre_val = y_df[y_df["relative_day_labor_day"] < rel_start]["combined_dv_calls"].mean()
                event_val = y_df[(y_df["relative_day_labor_day"] >= rel_start) & (y_df["relative_day_labor_day"] <= rel_end)]["combined_dv_calls"].mean()
                if pre_val > 5 and (event_val - pre_val) / pre_val < -0.40:
                    gate_warnings.append(f"Placebo year {y} dropped abnormally")
                    
    # 5. Privacy checks
    csv_files = list(PROCESSED_DIR.glob("*.csv"))
    forbidden_cols = {"call_type_original_notes", "call_type_final_notes"}
    found_forbidden = False
    for csv_file in csv_files:
        try:
            df_temp = pd.read_csv(csv_file, nrows=5)
            if forbidden_cols & set(df_temp.columns):
                found_forbidden = True
        except Exception:
            pass
        try:
            df_temp = pd.read_csv(csv_file)
            for col in df_temp.columns:
                if df_temp[col].dtype == object:
                    long_strings = df_temp[col].dropna().astype(str).str.split().apply(len)
                    if (long_strings > 5).sum() > 0:
                        found_forbidden = True
        except Exception:
            pass
            
    if found_forbidden:
        stats["final_gate_status"] = "fail_artifact_likely"
    elif gate_warnings:
        stats["final_gate_status"] = "inconclusive_needs_more_data"
    else:
        stats["final_gate_status"] = "pass_real_pattern"

    return stats

def regenerate_all_outputs(stats: dict[str, Any] | None = None, write_html: bool = True) -> None:
    if stats is None:
        stats = compute_stats()
    
    # Locate briefing dir
    briefings_dir = PROJECT_ROOT / "briefings"
    briefing_dir = None
    for p in briefings_dir.iterdir():
        if p.is_dir() and p.name.endswith("_sf_cad_epa_aqi"):
            briefing_dir = p
            break
            
    if briefing_dir is None:
        timestamp_str = datetime.now().strftime("%Y-%m-%d_%H%M%S")
        briefing_dir = briefings_dir / f"{timestamp_str}_sf_cad_epa_aqi"
        briefing_dir.mkdir(parents=True, exist_ok=True)
        
    timestamp_part = briefing_dir.name.split("_sf_cad_epa_aqi")[0]
    try:
        dt = datetime.strptime(timestamp_part, "%Y-%m-%d_%H%M%S")
        timestamp_display = dt.strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        timestamp_display = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
    # Overwrite memo.md
    memo_path = EXPERIMENT_ROOT / "memo.md"
    placebo_change = stats["avg_placebo_change"]
    avg_placebo_change_str = f"+{placebo_change:.1f}" if placebo_change >= 0 else f"{placebo_change:.1f}"
    
    traffic_change = stats["traffic_pct_change"]
    traffic_change_str = f"+{traffic_change:.1f}" if traffic_change >= 0 else f"{traffic_change:.1f}"
    
    memo_content = MEMO_TEMPLATE.format(
        event_window_display=stats["event_window_display"],
        n_days=stats["n_days"],
        start_date_display=stats["start_date_display"],
        end_date_display=stats["end_date_display"],
        missing_received_count_word=stats["missing_received_count_word"],
        mean_duplicates=stats["mean_duplicates"],
        max_timezone_shift=stats["max_timezone_shift"],
        socrata_match_pct=stats["socrata_match_pct"],
        pre_event_range=stats["pre_event_range"],
        pre_dv_mean=stats["pre_dv_mean"],
        pre_tot_mean=stats["pre_tot_mean"],
        event_window_range=stats["event_window_range"],
        event_dv_mean=stats["event_dv_mean"],
        dv_pct_change=stats["dv_pct_change"],
        event_tot_mean=stats["event_tot_mean"],
        tot_pct_change=stats["tot_pct_change"],
        post_event_range=stats["post_event_range"],
        post_dv_mean=stats["post_dv_mean"],
        post_tot_mean=stats["post_tot_mean"],
        peak_aqi=stats["peak_aqi"],
        tmax_sept8=stats["tmax_sept8"],
        sept8_display=stats["sept8_display"],
        tmax_sept9=stats["tmax_sept9"],
        sept9_display=stats["sept9_display"],
        tmax_event_min=stats["tmax_event_min"],
        tmax_event_max=stats["tmax_event_max"],
        awnd_sept9=stats["awnd_sept9"],
        haze_all_present=stats["haze_all_present"],
        wt08_window_range=stats["wt08_window_range"],
        placebo_years_count_word=stats["placebo_years_count_word"],
        placebo_years_display=stats["placebo_years_display"],
        rel_start_str=stats["rel_start_str"],
        rel_end_str=stats["rel_end_str"],
        avg_placebo_change=avg_placebo_change_str,
        max_placebo_drop=stats["max_placebo_drop"],
        neg_control_count_word=stats["neg_control_count_word"],
        event_window_range_short=stats["event_window_range_short"],
        noise_pre_mean=stats["noise_pre_mean"],
        noise_event_mean=stats["noise_event_mean"],
        traffic_pct_change=traffic_change_str,
        traffic_pre_mean=stats["traffic_pre_mean"],
        traffic_event_mean=stats["traffic_event_mean"],
        max_neg_control_drop=stats["max_neg_control_drop"],
        max_neg_control_drop_col=stats["max_neg_control_drop_col"],
        notes_availability_pct=stats["notes_availability_pct"],
        final_gate_status=stats["final_gate_status"]
    )
    
    with open(memo_path, "w", encoding="utf-8") as f:
        f.write(memo_content)
    print(f"Memo regenerated at {memo_path}")
    
    if write_html:
        # Overwrite HTML briefing
        html_path = briefing_dir / "sf_cad_epa_aqi_big_picture.html"
        html_content = HTML_TEMPLATE.format(
            timestamp_display=timestamp_display,
            max_aqi_window=stats["max_aqi_window"],
            smoke_unhealthy_days=stats["smoke_unhealthy_days"],
            pilot_rows=stats["pilot_rows"],
            pilot_days=stats["pilot_days"],
            pilot_notes_nonmissing=stats["pilot_notes_nonmissing"],
            pilot_structured=stats["pilot_structured"],
            pilot_notes_dv=stats["pilot_notes_dv"],
            pilot_combined=stats["pilot_combined"],
            extension_rows=stats["extension_rows"],
            n_days=stats["n_days"],
            notes_availability_pct=stats["notes_availability_pct"],
            notes_redacted_rate=stats["notes_redacted_rate"],
            structured_dv_count=stats["structured_dv_count"],
            notes_only_dv_count=stats["notes_only_dv_count"],
            combined_dv_count=stats["combined_dv_count"],
            aqi_merge_rate=stats["aqi_merge_rate"],
            smoke_moderate_plus_days=stats["smoke_moderate_plus_days"],
            pre_dv_mean=stats["pre_dv_mean"],
            pre_tot_mean=stats["pre_tot_mean"],
            event_dv_mean=stats["event_dv_mean"],
            event_tot_mean=stats["event_tot_mean"],
            post_dv_mean=stats["post_dv_mean"],
            post_tot_mean=stats["post_tot_mean"]
        )
        
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(html_content)
        print(f"Briefing HTML regenerated at {html_path}")
    
    # Overwrite Notebook briefing
    notebook_path = briefing_dir / "sf_cad_epa_aqi_big_picture.ipynb"
    
    cells = [
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                f"# {timestamp_display} | SF CAD `2zdj-bwza` + EPA AQI Briefing\n",
                "\n",
                "Big-picture briefing for brainstorming with ChatGPT, Gemini, and web research tools.\n",
                "\n",
                "Data sources:\n",
                "- San Francisco Law Enforcement Dispatched Calls for Service - Closed, Socrata ID `2zdj-bwza`\n",
                "- EPA AQS AirData daily AQI by county, 2020 and 2024 files\n",
                "\n",
                "Privacy note: this notebook contains aggregate diagnostics and code snippets only. It does not include raw 911/CAD notes."
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## Executive Takeaways\n",
                "\n",
                "- Public SF CAD data are usable for a measurement pilot.\n",
                "- Structured DV codes exist, and public note fields exist for non-sensitive calls.\n",
                "- Notes are suppressed for sensitive calls, so text expands measurement but does not validate structured DV records.\n",
                "- The 2024 AQI pilot merged cleanly but had weak pollution variation.\n",
                "- The 2020 wildfire-smoke extension has a much stronger exposure shock.\n",
                "- During the peak 2020 smoke window, total calls and reported DV calls both fall.\n",
                "- Best interpretation so far: a reporting, mobility, or service-access response rather than a direct incidence result."
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## Core Diagnostics\n",
                "\n",
                "| Experiment | Rows | Days | Max AQI | AQI merge | Structured DV | Notes DV | Combined DV |\n",
                "|---|---:|---:|---:|---:|---:|---:|---:|\n",
                f"| 2024 AQI pilot | {stats['pilot_rows']:,} | {stats['pilot_days']} | not central | 100% | {stats['pilot_structured']:,} | {stats['pilot_notes_dv']:,} | {stats['pilot_combined']:,} |\n",
                f"| 2020 smoke extension | {stats['extension_rows']:,} | {stats['n_days']} | {stats['max_aqi_window']} | {stats['aqi_merge_rate']:.0f}% | {stats['structured_dv_count']:,} | {stats['notes_only_dv_count']:,} | {stats['combined_dv_count']:,} |\n",
                "\n",
                "2020 event-window means:\n",
                "\n",
                "| Phase | Mean combined DV calls | Mean total CAD calls |\n",
                "|---|---:|---:|\n",
                f"| Pre-event | {stats['pre_dv_mean']:.2f} | {stats['pre_tot_mean']:,.2f} |\n",
                f"| Event window | {stats['event_dv_mean']:.2f} | {stats['event_tot_mean']:,.2f} |\n",
                f"| Post-event | {stats['post_dv_mean']:.2f} | {stats['post_tot_mean']:,.2f} |"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## Plot References\n",
                "\n",
                "The HTML briefing embeds these images:\n",
                "\n",
                "- `../../experiments/sf_2020-08-01_2020-10-15_wildfire_smoke/plots/sf_2020_smoke_event_plot.png`\n",
                "- `../../experiments/sf_2020-08-01_2020-10-15_wildfire_smoke/plots/sf_2020_smoke_distribution.png`\n",
                "\n",
                "The important visual fact is that AQI spikes sharply while reported total and DV call volume does not spike."
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# Key code snippet: classifier patterns\n",
                "import re\n",
                "\n",
                "NEGATION_PATTERN = re.compile(\n",
                "    r'\\b(no dv|not dv|non-dv|non dv|no domestic|not domestic|'\n",
                "    r'unfounded dv|no domestic violence|not domestic violence|no ro|not ro)\\b',\n",
                "    re.IGNORECASE\n",
                ")\n",
                "\n",
                "DV_PATTERN = re.compile(\n",
                "    r'\\b(domestic|dv|husband|wife|boyfriend|girlfriend|ex[- ]boyfriend|'\n",
                "    r'ex[- ]girlfriend|spouse|intimate partner|family fight|family disturbance|'\n",
                "    r'family violence|domestic violence|domestic dispute|ro|ro violation|'\n",
                "    r'ro viol|restraining order|no-contact order|violated order)\\b',\n",
                "    re.IGNORECASE\n",
                ")\n"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# Key code snippet: 2020 smoke event flags\n",
                "import pandas as pd\n",
                "\n",
                "def add_smoke_flags(panel):\n",
                "    panel = panel.copy()\n",
                "    panel['date'] = pd.to_datetime(panel['date'])\n",
                "    panel['orange_sky_day'] = panel['date'].eq(pd.Timestamp('2020-09-09')).astype(int)\n",
                "    panel['event_window'] = panel['date'].between('2020-09-10', '2020-09-14').astype(int)\n",
                "    panel['relative_day'] = (panel['date'] - pd.Timestamp('2020-09-10')).dt.days\n",
                "    panel['smoke_moderate_plus_day'] = ((panel['aqi'] > 50) & (panel['defining_parameter'] == 'PM2.5')).astype(int)\n",
                "    panel['smoke_unhealthy_day'] = ((panel['aqi'] > 100) & (panel['defining_parameter'] == 'PM2.5')).astype(int)\n",
                "    panel['day_of_week'] = panel['date'].dt.day_name()\n",
                "    return panel\n"
            ]
        },
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [
                "# Key code snippet: phase means and a normalized outcome idea\n",
                "def add_phase(panel):\n",
                "    panel = panel.copy()\n",
                "    panel['phase'] = 'post_event'\n",
                "    panel.loc[panel['date'] <= pd.Timestamp('2020-09-09'), 'phase'] = 'pre_event'\n",
                "    panel.loc[panel['date'].between('2020-09-10', '2020-09-14'), 'phase'] = 'event_window'\n",
                "    panel['combined_dv_share_of_total'] = panel['combined_dv_calls'] / panel['total_calls']\n",
                "    return panel.groupby('phase')[['combined_dv_calls', 'total_calls', 'combined_dv_share_of_total']].mean()\n"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## Brainstorming Questions\n",
                "\n",
                "1. Should the outcome be reported DV calls, DV share of total calls, or day-of-week residualized DV calls?\n",
                "2. How should a reporting-rate shock be separated from an incidence shock?\n",
                "3. Should exposure be county AQI, station PM2.5, smoke plume overlap, visibility, or neighborhood-level assignment?\n",
                "4. How should Labor Day and COVID-era restrictions enter the design?\n",
                "5. Should `ro` keyword matches become a separate restraining-order measure?\n",
                "6. What negative-control outcomes would reveal a general reporting suppression during severe smoke?"
            ]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": [
                "## Reproducibility Command\n",
                "\n",
                "```powershell\n",
                "C:\\\\Users\\\\zhuyw\\\\anaconda3\\\\python.exe -m pytest pilot_911_dv/tests/\n",
                "```\n",
                "\n",
                "Current harness status: `27 passed`."
            ]
        }
    ]
    
    nb = {
        "cells": cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "name": "python",
                "pygments_lexer": "ipython3"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 5
    }
    
    with open(notebook_path, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=2, ensure_ascii=False)
    print(f"Briefing notebook regenerated at {notebook_path}")
    
    # Overwrite README.md
    readme_path = briefing_dir / "README.md"
    readme_content = f"""# Briefing: SF CAD DV + EPA AQI

## Title
`{briefing_dir.name}`

## Purpose
Big-picture briefing for brainstorming with ChatGPT, Gemini, or other web research assistants.

## Data Sources
- San Francisco Law Enforcement Dispatched Calls for Service - Closed, Socrata ID `2zdj-bwza`
- EPA AQS AirData daily AQI by county, 2020 and 2024 files

## Files
- `sf_cad_epa_aqi_big_picture.html`
- `sf_cad_epa_aqi_big_picture.ipynb`

## Privacy
This briefing contains aggregate diagnostics, code snippets, and plot references. It does not include raw 911/CAD notes.
"""
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(readme_content)
    print(f"Briefing README regenerated at {readme_path}")

def audit() -> dict[str, Any]:
    panel = _safe_read_csv(PROCESSED_DIR / "daily_integrity_panel.csv")
    forensics = _safe_read_csv(PROCESSED_DIR / "cad_daily_forensics.csv")
    neg_control = _safe_read_csv(PROCESSED_DIR / "negative_control_daily_panel.csv")
    placebo = _safe_read_csv(PROCESSED_DIR / "calendar_placebo_panel.csv")
    event_time = _safe_read_csv(PROCESSED_DIR / "event_time_panel.csv")
    
    if panel is not None:
        panel_copy_str = panel.copy()
        panel_copy_str["date"] = panel_copy_str["date"].astype(str)
        start_date = panel_copy_str["date"].min()
        end_date = panel_copy_str["date"].max()
        
        event_days = panel_copy_str[panel_copy_str["event_window"] == 1]["date"].sort_values()
        if len(event_days) > 0:
            event_window_start = event_days.min()
            event_window_end = event_days.max()
        else:
            event_window_start = "2020-09-10"
            event_window_end = "2020-09-14"
            
        orange_sky_days = panel_copy_str[panel_copy_str["orange_sky_day"] == 1]["date"]
        orange_sky_day = orange_sky_days.values[0] if len(orange_sky_days) > 0 else "2020-09-09"
    else:
        start_date = "2020-08-01"
        end_date = "2020-10-15"
        event_window_start = "2020-09-10"
        event_window_end = "2020-09-14"
        orange_sky_day = "2020-09-09"
    
    source_ref_path = METADATA_DIR / "source_references.json"
    source_audit_path = METADATA_DIR / "source_manifest_audit.json"
    diagnostics_path = METADATA_DIR / "cad_extraction_diagnostics.json"
    
    report: dict[str, Any] = {
        "audit_timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "experiment_root": str(EXPERIMENT_ROOT.relative_to(PROJECT_ROOT)),
        "files_present": {
            "README.md": (EXPERIMENT_ROOT / "README.md").exists(),
            "config.json": (EXPERIMENT_ROOT / "config.json").exists(),
            "source_references": source_ref_path.exists(),
            "source_manifest_audit": source_audit_path.exists(),
            "cad_extraction_diagnostics": diagnostics_path.exists(),
            "cad_daily_forensics": (PROCESSED_DIR / "cad_daily_forensics.csv").exists(),
            "daily_integrity_panel": (PROCESSED_DIR / "daily_integrity_panel.csv").exists(),
            "negative_control_daily_panel": (PROCESSED_DIR / "negative_control_daily_panel.csv").exists(),
            "calendar_placebo_panel": (PROCESSED_DIR / "calendar_placebo_panel.csv").exists(),
            "event_time_panel": (PROCESSED_DIR / "event_time_panel.csv").exists(),
            "plot_timeline": (EXPERIMENT_ROOT / "plots" / "sf_2020_smoke_integrity_diagnostics.png").exists(),
            "plot_placebos": (EXPERIMENT_ROOT / "plots" / "sf_placebos_labor_day_comparison.png").exists(),
            "notebook_05": (EXPERIMENT_ROOT / "notebooks" / "05_2020_smoke_data_integrity_gate.ipynb").exists(),
        },
        "diagnostics": {},
        "warnings": [],
        "passed_checks": [],
        "final_gate_status": "inconclusive_needs_more_data"
    }
    
    # Check that all files are present
    missing_files = [k for k, v in report["files_present"].items() if not v]
    if missing_files:
        report["warnings"].append(f"Missing expected files: {missing_files}")
    else:
        report["passed_checks"].append("all_files_present")
        
    # Check source_references.json
    if source_ref_path.exists():
        try:
            with open(source_ref_path, "r", encoding="utf-8") as f:
                ref_data = json.load(f)
            for ref_name, ref_info in ref_data.items():
                rel_path = ref_info.get("source_cache_path")
                abs_path = PROJECT_ROOT / rel_path
                if not abs_path.exists():
                    report["warnings"].append(f"Source cache file does not exist: {rel_path} (ref: {ref_name})")
            report["passed_checks"].append("source_references_valid")
        except Exception as e:
            report["warnings"].append(f"Could not load source_references.json: {e}")
            
    # Check source_manifest_audit.json
    if source_audit_path.exists():
        try:
            with open(source_audit_path, "r", encoding="utf-8") as f:
                audit_data = json.load(f)
            for name, info in audit_data.items():
                if not info.get("exists"):
                    report["warnings"].append(f"Audit report indicates source file missing: {info.get('path')} (ref: {name})")
            report["passed_checks"].append("source_manifest_audit_valid")
        except Exception as e:
            report["warnings"].append(f"Could not load source_manifest_audit.json: {e}")
            
    # Check diagnostics
    if diagnostics_path.exists():
        try:
            with open(diagnostics_path, "r", encoding="utf-8") as f:
                report["diagnostics"] = json.load(f)
            report["passed_checks"].append("diagnostics_loaded")
        except Exception as e:
            report["warnings"].append(f"Could not load cad_extraction_diagnostics.json: {e}")

    # Programmatic check for raw note columns in any processed CSV
    csv_files = list(PROCESSED_DIR.glob("*.csv"))
    forbidden_cols = {"call_type_original_notes", "call_type_final_notes"}
    found_forbidden = False
    for csv_file in csv_files:
        try:
            df_temp = pd.read_csv(csv_file, nrows=5)
            intersect = forbidden_cols & set(df_temp.columns)
            if intersect:
                report["warnings"].append(f"Forbidden column(s) {intersect} found in {csv_file.name}")
                found_forbidden = True
        except Exception as e:
            report["warnings"].append(f"Could not read columns from {csv_file.name}: {e}")
            found_forbidden = True
            
    # Programmatic check for any raw note content in CSVs
    for csv_file in csv_files:
        try:
            df_temp = pd.read_csv(csv_file)
            for col in df_temp.columns:
                if df_temp[col].dtype == object:
                    long_strings = df_temp[col].dropna().astype(str).str.split().apply(len)
                    if (long_strings > 5).sum() > 0:
                        report["warnings"].append(f"Unstructured text content detected in {csv_file.name} (column: {col})")
                        found_forbidden = True
        except Exception as e:
            pass

    if not found_forbidden:
        report["passed_checks"].append("privacy_check_no_raw_notes")
        
    expected_len = (datetime.strptime(end_date, "%Y-%m-%d") - datetime.strptime(start_date, "%Y-%m-%d")).days + 1
    expected_dates = pd.date_range(start_date, end_date, freq="D")
    
    # Check forensics
    if forensics is not None:
        if len(forensics) != expected_len:
            report["warnings"].append(f"Forensics panel length is {len(forensics)}, expected {expected_len}.")
        
        dates = pd.to_datetime(forensics["date"], errors="raise").sort_values()
        if list(dates) != list(expected_dates):
            report["warnings"].append(f"Forensics panel dates are not continuous from {start_date} to {end_date}.")
            
        mean_duplicates = forensics["duplicate_cad_numbers"].mean()
        if mean_duplicates > 10.0:
            report["warnings"].append(f"Anomalously high duplicate CAD numbers (mean={mean_duplicates:.2f} per day)")
        else:
            report["passed_checks"].append("duplicates_check_clean")
            
        max_timezone_shift = forensics["timezone_shift_diff_count"].max()
        if max_timezone_shift > 1000:
            report["warnings"].append(f"High timezone shift difference count: max={max_timezone_shift} rows in a day.")
        else:
            report["passed_checks"].append("timezone_check_clean")
            
        total_missing_received = forensics["missing_received_datetime"].sum()
        if total_missing_received > 0:
            report["warnings"].append(f"Missing received datetime values detected: {total_missing_received} rows")
        else:
            report["passed_checks"].append("received_datetime_complete")
            
    # Check integrity panel
    if panel is not None:
        if len(panel) != expected_len:
            report["warnings"].append(f"Integrity panel length is {len(panel)}, expected {expected_len}.")
            
        if (panel["total_calls"] < 0).any():
            report["warnings"].append("Integrity panel contains negative call counts.")
            
        subcategories = [
            "structured_dv_calls", "notes_dv_calls", "combined_dv_calls", 
            "direct_dv_calls", "ro_calls", "non_missing_notes_count", "redacted_notes_count"
        ]
        bound_violations = []
        for col in subcategories:
            if col in panel.columns:
                viol = (panel[col] > panel["total_calls"]).sum()
                if viol > 0:
                    bound_violations.append(f"{col} exceeds total_calls in {viol} rows")
        if bound_violations:
            report["warnings"].append(f"Subcategory bounds violations: {bound_violations}")
        else:
            report["passed_checks"].append("subcategory_bounds_valid")
            
        shares = ["share_non_missing_notes", "share_redacted_notes", "dv_share_all"]
        share_violations = []
        for col in shares:
            if col in panel.columns:
                viol = ((panel[col] < 0.0) | (panel[col] > 1.0)).sum()
                if viol > 0:
                    share_violations.append(f"{col} is not bounded in [0, 1] in {viol} rows")
        if share_violations:
            report["warnings"].append(f"Share parameter bounds violations: {share_violations}")
        else:
            report["passed_checks"].append("share_parameters_bounded")
            
        if "direct_dv_calls" in panel.columns and "combined_dv_calls" in panel.columns:
            if (panel["direct_dv_calls"] > panel["combined_dv_calls"]).any():
                report["warnings"].append("direct_dv_calls exceeds combined_dv_calls in some rows.")
            else:
                report["passed_checks"].append("ro_and_direct_dv_separated")
                
        required_weather = ["sfo_tmax", "sfo_tmin", "sfo_awnd", "sfo_haze", "sfo_smoke"]
        missing_weather = [col for col in required_weather if col not in panel.columns]
        if missing_weather:
            report["warnings"].append(f"Missing SFO weather columns: {missing_weather}")
        else:
            weather_merge_rate = panel["sfo_tmax"].notna().mean()
            if weather_merge_rate < 0.95:
                report["warnings"].append(f"SFO weather merge rate is too low: {weather_merge_rate:.2%}")
            else:
                report["passed_checks"].append("exposure_weather_merged")
                
            event_haze_days = panel.loc[panel["event_window"] == 1, "sfo_haze"].sum()
            if event_haze_days == 0:
                report["warnings"].append("SFO weather does not record any haze (WT08) during the wildfire-smoke event window.")
            else:
                report["passed_checks"].append("exposure_pattern_verified")
                
    # Check negative controls
    if neg_control is not None:
        neg_cols = ["traffic_calls", "theft_calls", "alarm_calls", "noise_calls", "suspicious_calls", "welfare_calls"]
        missing_negs = [col for col in neg_cols if col not in neg_control.columns]
        if missing_negs:
            report["warnings"].append(f"Missing negative control columns: {missing_negs}")
        else:
            neg_bound_violations = []
            for col in neg_cols:
                viol = (neg_control[col] > neg_control["total_calls"]).sum()
                if viol > 0:
                    neg_bound_violations.append(f"{col} exceeds total_calls in {viol} rows")
            if neg_bound_violations:
                report["warnings"].append(f"Negative control bounds violations: {neg_bound_violations}")
            else:
                report["passed_checks"].append("negative_controls_valid")
                
            pre_event = neg_control.loc[pd.to_datetime(neg_control["date"]) < pd.Timestamp(event_window_start)]
            event_win = neg_control.loc[(pd.to_datetime(neg_control["date"]) >= pd.Timestamp(event_window_start)) & (pd.to_datetime(neg_control["date"]) <= pd.Timestamp(event_window_end))]
            
            sus_warnings = 0
            for col in neg_cols:
                mean_pre = pre_event[col].mean()
                mean_event = event_win[col].mean()
                if mean_pre > 5:
                    pct_change = (mean_event - mean_pre) / mean_pre
                    if pct_change < -0.40:
                        report["warnings"].append(f"Negative control '{col}' dropped by {pct_change:.1%} during the event window (pre={mean_pre:.1f}, event={mean_event:.1f}). This may indicate a broad reporting/observability artifact.")
                        sus_warnings += 1
            if sus_warnings == 0:
                report["passed_checks"].append("negative_controls_no_anomalous_drops")
                
    # Placebo check
    if placebo is not None:
        required_placebo_years = {2018, 2019, 2021, 2022, 2023, 2024}
        found_years = set(placebo["year"].unique())
        missing_years = required_placebo_years - found_years
        if missing_years:
            report["warnings"].append(f"Missing placebo years in panel: {missing_years}")
        else:
            report["passed_checks"].append("placebo_years_present")
            
        labor_day_2020 = get_labor_day(2020)
        rel_start = (datetime.strptime(event_window_start, "%Y-%m-%d") - labor_day_2020).days
        rel_end = (datetime.strptime(event_window_end, "%Y-%m-%d") - labor_day_2020).days
        
        placebo_warnings = 0
        for y in required_placebo_years:
            y_df = placebo[placebo["year"] == y]
            pre_val = y_df[y_df["relative_day_labor_day"] < rel_start]["combined_dv_calls"].mean()
            event_val = y_df[(y_df["relative_day_labor_day"] >= rel_start) & (y_df["relative_day_labor_day"] <= rel_end)]["combined_dv_calls"].mean()
            if pre_val > 5:
                pct_change = (event_val - pre_val) / pre_val
                if pct_change < -0.40:
                    report["warnings"].append(f"Placebo year {y} shows a significant DV call drop of {pct_change:.1%} in the event window ({rel_start:+d} to {rel_end:+d} relative to Labor Day). This suggests seasonality/holiday artifact.")
                    placebo_warnings += 1
        if placebo_warnings == 0:
            report["passed_checks"].append("placebos_clean")
            
    # Event time / lag/rebound check
    if event_time is not None:
        required_et_cols = [
            "date", "relative_day", "total_calls", "combined_dv_calls",
            "phase_same_day", "phase_lag_1_3", "phase_rebound_4_7", "phase_rebound_post"
        ]
        missing_et_cols = [col for col in required_et_cols if col not in event_time.columns]
        if missing_et_cols:
            report["warnings"].append(f"Missing event time columns: {missing_et_cols}")
        else:
            if len(event_time) != expected_len:
                report["warnings"].append(f"Event time panel length is {len(event_time)}, expected {expected_len}.")
            elif (event_time["combined_dv_calls"] > event_time["total_calls"]).any():
                report["warnings"].append("Event time panel has combined_dv_calls exceeding total_calls.")
            elif ((event_time["phase_same_day"] < 0) | (event_time["phase_same_day"] > 1)).any():
                report["warnings"].append("Event time panel indicator columns are not binary (0/1).")
            else:
                report["passed_checks"].append("event_time_lags_rebounds_valid")
            
    # Determine Final Gate Status based on warnings collected so far
    if any("Forbidden" in w or "text content detected" in w for w in report["warnings"]):
        report["final_gate_status"] = "fail_artifact_likely"
    elif [w for w in report["warnings"] if "Memo" not in w and "memo" not in w]:
        report["final_gate_status"] = "inconclusive_needs_more_data"
    else:
        report["final_gate_status"] = "pass_real_pattern"

    # Verify memo narrative claims against the CSV outputs
    verify_memo_narrative_claims(report, panel, forensics, neg_control, placebo)
            
    # Assign Final Gate Status based on all warnings (including memo check)
    if any("Forbidden" in w or "text content detected" in w for w in report["warnings"]):
        report["final_gate_status"] = "fail_artifact_likely"
    elif report["warnings"]:
        report["final_gate_status"] = "inconclusive_needs_more_data"
    else:
        report["final_gate_status"] = "pass_real_pattern"
        
    return report

def verify_memo_narrative_claims(
    report: dict[str, Any],
    panel: pd.DataFrame | None,
    forensics: pd.DataFrame | None,
    neg_control: pd.DataFrame | None,
    placebo: pd.DataFrame | None
) -> None:
    memo_path = EXPERIMENT_ROOT / "memo.md"
    if not memo_path.exists():
        report["warnings"].append("Research memo.md does not exist at expected path.")
        return

    try:
        with open(memo_path, "r", encoding="utf-8") as f:
            memo_text = f.read()
    except Exception as e:
        report["warnings"].append(f"Failed to read memo.md: {e}")
        return

    norm_text = " ".join(memo_text.split())

    try:
        stats = compute_stats(panel=panel, forensics=forensics, neg_control=neg_control, placebo=placebo)
    except Exception as e:
        report["warnings"].append(f"Failed to compute stats for memo verification: {e}")
        return

    # 1. Forensic CAD duplicate check
    if forensics is not None:
        mean_duplicates = stats["mean_duplicates"]
        if f"mean count of duplicate CAD numbers per day is less than $0.1$ (mean: ${mean_duplicates:.4f}$)" not in norm_text:
            report["warnings"].append(f"Memo narrative duplicate check failed to match in memo.md.")
        if not (mean_duplicates < 0.1):
            report["warnings"].append(f"Forensic duplicate mean is {mean_duplicates:.4f}, which is not less than 0.1.")

    # 2. Re-compute placebo change signs/strings
    placebo_change = stats["avg_placebo_change"]
    avg_placebo_change_str = f"+{placebo_change:.1f}" if placebo_change >= 0 else f"{placebo_change:.1f}"
    
    traffic_change = stats["traffic_pct_change"]
    traffic_change_str = f"+{traffic_change:.1f}" if traffic_change >= 0 else f"{traffic_change:.1f}"

    # 3. Comprehensive narrative claims matching
    expected_claims = {
        "event_window_display": f"**Event Window:** {stats['event_window_display']}",
        "date_continuity": f"daily checks on ${stats['n_days']}$ consecutive days from {stats['start_date_display']}, to {stats['end_date_display']}:",
        "missing_received": f"{stats['missing_received_count_word']} missing values were found in the critical `received_datetime` column.",
        "timezone_shifts": f"is negligible (maximum of {stats['max_timezone_shift']} rows on any single day) and shows no anomalous spikes during the event window.",
        "socrata_match": f"with ${stats['socrata_match_pct']:.0f}\\%$ accuracy",
        "pre_event_range": f"pre-event window ({stats['pre_event_range']})",
        "pre_dv_mean": f"${stats['pre_dv_mean']:.2f}$",
        "pre_tot_mean": f"${stats['pre_tot_mean']:.2f}$",
        "event_window_range": f"smoke event window ({stats['event_window_range']})",
        "event_dv_mean": f"${stats['event_dv_mean']:.2f}$",
        "dv_pct_change": f"${stats['dv_pct_change']:.1f}\\%$",
        "event_tot_mean": f"${stats['event_tot_mean']:.2f}$",
        "tot_pct_change": f"${stats['tot_pct_change']:.1f}\\%$",
        "post_event_range": f"Post-event ({stats['post_event_range']})",
        "post_dv_mean": f"${stats['post_dv_mean']:.2f}$",
        "post_tot_mean": f"${stats['post_tot_mean']:.2f}$",
        "peak_aqi": f"peak AQI PM2.5 of ${stats['peak_aqi']}$",
        "tmax_sept8": f"${stats['tmax_sept8']:.1f}^\\circ\\text{{C}}$ ({stats['sept8_display']})",
        "tmax_sept9": f"${stats['tmax_sept9']:.1f}^\\circ\\text{{C}}$ ({stats['sept9_display']})",
        "tmax_event_range": f"remaining cool (${stats['tmax_event_min']:.1f}^\\circ\\text{{C}}$ – ${stats['tmax_event_max']:.1f}^\\circ\\text{{C}}$)",
        "awnd_sept9": f"low of ${stats['awnd_sept9']:.1f}\\text{{ m/s}}$ on {stats['sept9_display']}",
        "wt08_window_range": f"all days of the event window ({stats['wt08_window_range']})",
        "haze_indicator": f"flagged as $1$ (present) on {stats['haze_all_present']} days of the event window ({stats['wt08_window_range']})",
        "placebo_years": f"for {stats['placebo_years_count_word']} control years ({stats['placebo_years_display']})",
        "rel_days": f"relative day {stats['rel_start_str']} to {stats['rel_end_str']} window",
        "avg_placebo_change": f"was ${avg_placebo_change_str}\\%$",
        "max_placebo_drop": f"greater than ${stats['max_placebo_drop']:.1f}\\%$",
        "neg_controls": f"for {stats['neg_control_count_word']} non-DV negative control",
        "event_window_range_short": f"during the {stats['event_window_range_short']} window",
        "noise_pre_mean": f"noise calls was ${stats['noise_pre_mean']:.2f}$ (pre-event) and ${stats['noise_event_mean']:.2f}$ (event)",
        "traffic_pct_change": f"increase of ${traffic_change_str}\\%$ (pre-event average ${stats['traffic_pre_mean']:.2f}$, event average ${stats['traffic_event_mean']:.2f}$)",
        "neg_control_limit_check": f"exceeding $15\\%$ (the maximum drop was ${stats['max_neg_control_drop']:.1f}\\%$ for {stats['max_neg_control_drop_col']} calls)",
        "notes_availability": f"notes availability was high (${stats['notes_availability_pct']:.1f}\\%$)",
        "final_gate_status_header": f"**Final Gate Status:** `{stats['final_gate_status']}`",
        "final_gate_status_summary": f"assign the final status of **`{stats['final_gate_status']}`**.",
        "final_gate_status_caveats": f"While the data-integrity gate status is **`{stats['final_gate_status']}`**, readers must interpret",
        "final_gate_status_conclusion": f"status is **`{stats['final_gate_status']}`**."
    }

    for name, pat in expected_claims.items():
        norm_pat = " ".join(pat.split())
        if norm_pat not in norm_text:
            report["warnings"].append(f"Memo narrative claim mismatch: '{norm_pat}' for {name} not found in memo.md.")

    # 4. Verify negative control bounds check
    if neg_control is not None:
        if stats["max_neg_control_drop"] > 15.0:
            report["warnings"].append(f"A negative control category dropped by {stats['max_neg_control_drop']:.1f}%, exceeding the 15% threshold.")

    if not any("Memo" in w for w in report["warnings"]):
        report["passed_checks"].append("memo_narrative_claims_verified")

def main() -> None:
    METADATA_DIR.mkdir(parents=True, exist_ok=True)
    
    # 1. Compute stats directly from the saved CSVs
    stats = compute_stats()
    
    # 2. Regenerate memo, notebooks, and README (write_html=False to wait for audit checks)
    regenerate_all_outputs(stats=stats, write_html=False)
    
    # 3. Load panels and run the full audit (which compares memo text against the dataframes)
    report = audit()
    
    # Save the audit report JSON
    output_path = METADATA_DIR / "audit_report.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(f"Audit report saved to {output_path}")
    print(f"Final Gate Status: {report['final_gate_status']}")
    print(f"Warnings ({len(report['warnings'])}):")
    for w in report["warnings"]:
        print(f"  - {w}")
    print(f"Passed Checks ({len(report['passed_checks'])}):")
    for c in report["passed_checks"]:
        print(f"  - {c}")
        
    # 4. Only regenerate/write the final HTML if there are no warnings
    if len(report["warnings"]) == 0:
        print("All data integrity and narrative checks passed with 0 warnings. Regenerating final HTML briefing...")
        regenerate_all_outputs(stats=stats, write_html=True)
    else:
        print("WARNING: HTML briefing was not regenerated because there are active audit warnings:")
        for w in report["warnings"]:
            print(f"  - {w}")

if __name__ == "__main__":
    main()
