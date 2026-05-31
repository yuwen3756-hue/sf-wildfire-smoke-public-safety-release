# What the Orange Sky Can Reveal About Environmental Exposure, Emergency Workload, and Measurement

**Professor-Facing Synthesis Report**

**Release Package:** `sf_wildfire_smoke_public_safety_aqi`

**Date:** 2026-05-29

### How to Verify This Package

| Item | Path |
|---|---|---|
| Main synthesis report | `report/01_full_cad_classification_and_workload_report.md` |
| Reproduction notebook | `notebooks/reviewer_reproduce_and_explore.ipynb` |
| Main report index | `report/index.md` |
| Methodology guide | `report/02_methods_and_reproduction_guide.md` |
| Output manifest | `metadata/release_manifest.json` |

### Interactive Reproduction & Exploration

For guided, cell-by-cell reproduction of the key empirical results, including the Workload Index v3 reconstruction and denominator tier sensitivity testing, see the reviewer notebook:

- **[`notebooks/reviewer_reproduce_and_explore.ipynb`](../notebooks/reviewer_reproduce_and_explore.ipynb)** — Section 7: Workload Index v3 Reconstruction | Section 5: Aggregation and Denominator Tiers

---

## 1. Research Question

The September 2020 "Orange Sky" event--six days in which wildfire smoke from California mega-fires turned the skies of San Francisco an apocalyptic orange--offers a distinctive natural event window for studying how severe environmental shocks interact with urban emergency services. This report asks: **Does extreme wildfire-smoke exposure produce a detectable surge in composite police workload, as measured through public administrative data?**

The Orange Sky window is well suited for this question on several dimensions. First, the event is time-bounded and geographically localized: the dense smoke layer descended sharply on September 10, 2020, and lifted by September 15, 2020, creating a six-day exposure window amenable to event-study comparison with surrounding 30-day pre- and post-event windows. Second, the San Francisco Bay Area's public data infrastructure--including the Socrata-hosted CAD (Computer-Aided Dispatch) closed-calls archive, SFPD Incident Reports, RIPA Stop Data, and Police Use of Force records--provides a rare opportunity to cross-reference emergency workload with administrative police-production datasets. Third, the Orange Sky event sits within a larger panel of six major wildfire-smoke episodes affecting San Francisco between 2017 and 2021, allowing the event-specific micro-dynamics analysis to be triangulated against a historical pooled-events panel.

Critically, however, the Orange Sky event also forces the researcher to confront a set of measurement puzzles that are endemic to public administrative data: text-availability selection biases, officer-initiated versus citizen-call composition shifts, spatial redaction of sensitive call types, and the limitations of county-level exposure assignment. This report traces how those measurement puzzles were diagnosed, corrected, and ultimately integrated into the interpretive framework.

---

## 2. Data Sources

The analysis draws on four public DataSF datasets, each capturing a distinct layer of the public-safety production process.

### 2.1 CAD Closed Calls (`2zdj-bwza`)

The CAD Closed Calls dataset is the primary workload dataset. It records every emergency call dispatched through the San Francisco Department of Emergency Management, spanning from December 2014 to the present (over 7.7 million rows). Each record includes timestamps (received, dispatched, en-route, on-scene, closed), call-type descriptions (original and final), priority levels, disposition codes, and supervisor-district identifiers.

This dataset is continuous across all six wildfire-smoke events from 2017 through 2021. However, it carries an important spatial limitation: supervisor-district and coordinate fields are systematically redacted for sensitive call types--domestic violence, sexual assault, child and elder abuse, suicide, and psychiatric holds. This redaction makes CAD unsuitable for geocoded domestic-violence outcome analysis at the district level.

### 2.2 SFPD Incident Reports (`wg3w-h783`)

The SFPD Incident Reports dataset records officer-written incident reports from January 2018 onward (over 1 million rows). Each report includes incident descriptions, report codes, supervisor and police district identifiers, and--critically for domestic-violence analysis--retains district geocoding even for DV-related incidents (mapped to nearby intersections rather than exact addresses). This bypasses the CAD spatial redaction wall.

Coverage begins in 2018, so the two 2017 smoke events (September 2017 Local Fires and October 2017 North Bay Fires) are absent from the incidents panel.

### 2.3 RIPA Stop Data (`ubqf-aqzw`)

The Racial and Identity Profiling Act (RIPA) Stop Data records officer-initiated pedestrian and vehicle stops from July 2018 onward (over 337,000 person-level rows). Each record captures stop type, outcome (citation, arrest, warning), perceived demographic characteristics, and supervisor-district identifiers.

Coverage begins in July 2018, excluding both 2017 events and the early portion of the November 2018 Camp Fire window.

### 2.4 Police Use of Force (`hrt5-562g`)

The Use of Force dataset catalogs force incidents from December 2016 through April 2022 (approximately 8,166 rows). Each record captures force type, involved-officer information, and incident identifiers. This dataset covers all six wildfire-smoke events, including both 2017 events that are missing from the incidents and stops panels.

### 2.5 Four Public-Safety Datasets Integration Roadmap

To prevent severe selection bias and spatial redaction distortions, the four public-safety datasets are analyzed as **parallel daily supervisor-district panels** rather than being merged into a single database:

- **CAD Closed Calls (`2zdj-bwza`)**: Captures citizen dispatch volume and operational timings. Structurally excludes geocoded DV due to spatial privacy redactions.
- **SFPD Incident Reports (`wg3w-h783`)**: Retains geocoding for DV incidents, allowing spatial DV analysis in a parallel stream.
- **RIPA Stop Data (`ubqf-aqzw`)**: Captures officer-initiated pedestrian and vehicle stops to evaluate proactive policing.
- **Police Use of Force (`hrt5-562g`)**: Catalogs physical force outcomes.

By keeping these panels separate, we run independent panel regressions for each stream, treating them as mutual robustness checks rather than forcing them into a single compromised panel. This architecture avoids the spatial redaction wall in the CAD dataset for DV outcomes, sidesteps sample-mismatch issues from differing temporal coverage (e.g., incidents and stops beginning in 2018), and preserves the distinct measurement properties of each data stream.

---

## 3. The Text-Only NLP Subset Limitation

The initial analytical pipeline (v0.2) restricted the Orange Sky workload analysis to records where raw text narratives were available for NLP classification. This produced a panel of 43,222 records for classification into first-order call categories (traffic/vehicle, welfare/mental health, assault/threat/fight, property/theft/burglary, and so on).

This restriction introduced systematic selection bias on three dimensions:

**Complexity and Severity Bias.** Text narratives are systematically more likely to be recorded for complex, severe, or high-discretion calls. Routine administrative tasks--towing, vehicle violations, alarm responses--frequently record zero narrative text. The v0.2 text-only sample therefore overrepresented high-complexity, longer-duration calls and underrepresented the large volume of routine CAD activity.

**Timing Distortion.** The v0.2 event-window median received-to-dispatch time was 21.3 minutes. Once the missing-text CAD records are included in the full v0.3 panel, this median falls to 3.8 minutes. The text-only sample selected for calls with longer dispatch queues, inflating the timing subindex of the workload composite.

**Geographic Skew.** The v0.2 event window exhibited a geographic subindex elevation of +0.320 SD, suggesting a spatial shift in reporting during the Orange Sky event. In the full CAD dataset (v0.3), the geographic subindex collapses to a neutral -0.027 SD. The apparent spatial shift in v0.2 was an artifact of non-random text availability across police districts during the event--districts with higher text-recording rates appeared to show elevated activity, but this was a documentation artifact rather than a true spatial workload shift.

Furthermore, the text-only restriction inflated the unclassifiable rate of secondary domestic-violence labels to 44.7%, reducing statistical power for secondary DV observability. These biases, taken together, made the v0.2 dataset unsuitable for drawing reliable workload conclusions.

---

## 4. v0.3 Hybrid Classification Scale-Up

The v0.3 pipeline corrected the text-availability selection problem by adopting a two-track classification architecture:

- **Track 1 (NLP Classification):** Records with available narrative text (43,222 records) were classified via DeepSeek-V4-Flash into first-order call categories using a structured prompt taxonomy. This preserved the fine-grained semantic classification of the v0.2 pipeline.

- **Track 2 (Deterministic CAD Dictionary Fallback):** Records missing narrative text (112,119 records) were classified using structured CAD-code operational mappings. Each record's original and final call-type descriptions were matched against a curated dictionary that maps CAD administrative codes to the same first-order taxonomy used by the NLP track.

The combined panel yields a total of **155,341 eligible records** in the full study window, representing a $3.6\times$ expansion over the v0.2 text-only sample. Table 1 summarizes the denominator expansion.

**Table 1: v0.2 vs. v0.3 Panel Composition**

| Component | v0.2 Text-Only | v0.3 Full CAD |
|---|---|---|
| Total Panel Records | 43,222 | 155,341 |
| Text-Available (NLP) | 43,222 | 43,222 |
| Missing-Text (CAD Fallback) | 0 | 112,119 |
| Event-Window Records | 2,552 | 9,798 |
| Pre-30 Window Records | 14,039 | 51,423 |
| Post-30 Window Records | 14,454 | 51,624 |

The scale-up fundamentally reshaped the first-order class distribution. The dominant fallback class, `other_interpretable`, grew from 0.72% to 35.66% of the panel, reflecting the routine/administrative nature of the majority of missing-text CAD records. The traffic/vehicle share dropped from 45.69% to 19.44%, confirming that the text-only sample overrepresented traffic calls. Proportionally stable categories included suspicious/trespass/security and noise/disturbance. Domestic/family conflict volume increased by a factor of $6.7\times$, showing high representation in CAD fallback codes, though the overall share remained modest at 0.95%.

Critically, the `unclassifiable_code_context` category--which represented 5.95% of the v0.2 sample--was fully resolved to 0.00% in v0.3, as the deterministic CAD dictionary provided unambiguous mappings for every record.

### 4.1 Hybrid Classification Pipeline & Reproducibility Controls

To classify the full panel of 155,341 records without incurring high API costs or non-deterministic drift, the v0.3 pipeline uses a hybrid Track 1 / Track 2 strategy:

- **Track 1 (NLP Track)**: Uses DeepSeek-V4-Flash to classify text-available records ($N = 43,222$) based on versioned prompts.
  - **Classifier Design & Prompts**: The prompt templates are defined and shipped in this release in the file **[src/classification/nlp_cache.py](../src/classification/nlp_cache.py)**.
  - **System Prompt**:
    ```text
    You are an expert public-safety CAD classifier. Assign one of the following first-order classes based on the incident description: Assault / Threat / Fight; Traffic / Vehicle; Theft / Property; Alarm; Noise / Nuisance; Suspicious; Welfare / Mental Health; Weapons / Violence / Public Safety; Medical / EMS; Fire / Smoke / Hazard; Administrative; Civil Standby; Missing Person / Child Custody; Domestic / Family Conflict (Gendered DV / IPV / Conflict). If no class fits well, return 'Other'.
    ```
  - **User Prompt Template**:
    ```text
    Classify this CAD incident description into one first-order class:

    INCIDENT: {record_text}

    Return ONLY the class name, nothing else.
    ```
- **Track 2 (Dictionary Fallback)**: Uses a deterministic CAD dictionary to map records missing narrative text ($N = 112,119$) based on official CAD call-type codes.
  - **Dictionary Location**: The dictionary file is included in this release at **[src/classification/cad_dictionary.py](../src/classification/cad_dictionary.py)**. It maps 500+ unique CAD call-type/group codes (sourced from the official DataSF [Police Call Types dataset](https://data.sfgov.org/Public-Safety/Police-Call-Types/92ue-2pfu)) to first-order categories.
- **Uncertainty Control & Caching**: All LLM outputs are cached locally in a checked-in file (`nlp_cache.py`). Rerunning the pipeline uses the cache to prevent API-drift. Fresh API runs are treated as validation checks. The pipeline runs with any standard OpenAI-compatible access key if environment variables are set.
- **DV Protections**: The fallback dictionary maps *only* first-order operational classes and does **not** create DV-positive labels or recover suppressed narratives for missing-text/redacted records, ensuring DV counts remain conservative.

#### Design Flow & NLP Classification Pipeline
The classification flow process is diagrammed below:

```text
[ Raw CAD Record ]
       │
       ▼
┌──────────────────────────────┐
│  Track 2: Deterministic      │
│  cad_dictionary.py Match?    │
└──────────────┬───────────────┘
               │
        ┌──────┴──────┐
        │             │
     [ Yes ]        [ No ]
        │             │
        │             ▼
        │      ┌──────────────────────────────┐
        │      │   Check Notes Availability:  │
        │      │   _has_notes(row)?           │
        │      └──────────────┬───────────────┘
        │                     │
        │              ┌──────┴──────┐
        │              │             │
        │           [ Yes ]        [ No ]
        │              │             │
        │              │             ▼
        │              │      Retain Class "Other"
        │              │
        │              ▼
        │      ┌──────────────────────────────┐
        │      │   Track 1: Compute Hash:     │
        │      │   _hash_prompt_content()     │
        │      └──────────────┬───────────────┘
        │                     │
        │                     ▼
        │      ┌──────────────────────────────┐
        │      │     Cache File Lookup:       │
        │      │     Check In-Memory Cache?   │
        │      └──────────────┬───────────────┘
        │                     │
        │              ┌──────┴──────┐
        │              │             │
        │           [ Hit ]       [ Miss ]
        │              │             │
        │              │             ▼
        │              │      ┌──────────────────────────────┐
        │              │      │      API completions Call:   │
        │              │      │      api.deepseek.com        │
        │              │      │      (temp=0.0, max_tokens=32)│
        │              │      └──────────────┬───────────────┘
        │              │                     │
        │              │                     ▼
        │              │              Write to Cache File
        │              │                     │
        │              ├─────────────────────┘
        │              │
        ▼              ▼
┌──────────────────────────────┐
│ Validate Output and Parse    │
│ Class (Taxonomy Normalization)│
└──────────────┬───────────────┘
               │
               ▼
      [ Assign Call Class ]
```

##### 1. Deterministic Pre-Pass (Track 2)
The pipeline first attempts to match the record's `call_type` and `call_type_group` against the dictionary of 500+ operational mappings in `cad_dictionary.py`. If a match is found, it is labeled with the suffix `_dict` in metadata and bypasses the LLM to conserve API calls.

##### 2. Notes Filtering and Eligibility Check
Records that fall through the dictionary pass to the "Other" category. If they possess non-empty narrative text in `call_type_original_notes` or `call_type_final_notes`, they are eligible for Track 1 (NLP Track).

##### 3. Cache Hashing & Cache-First Lookup
To prevent LLM API non-determinism, a 16-character SHA-256 hash is computed from the concatenated system prompt, user prompt, and the static prompt version identifier (`v3.0.1`):
$$
Hash = \text{SHA256}(\text{SystemPrompt} + \text{UserPrompt} + \text{Version})[:16]
$$
The pipeline queries the loaded in-memory dictionary. If a cache hit is found, it returns the cached classification string.

##### 4. Call completions and Cache Appending
For cache misses, Cline calls the DeepSeek API endpoint `https://api.deepseek.com/v1/chat/completions` with a temperature of `0.0` (for deterministic choice) and a maximum token response limit of `32`. Once a response is successfully received, the class label is saved in the persistent JSONL cache file (`deepseek_classification_cache.jsonl`) to ensure future runs are free and deterministic.

##### 5. Validation and Normalization
The returned raw label string is normalized to verify it belongs to the 15-class taxonomy (falling back to "Other" if no match is identified).



---

## 5. PASSING CALL / Admin Sensitivity and Tier Denominators

A central concern in evaluating CAD workload composites is the potential for officer-initiated or administrative on-view records to inflate apparent workload. `PASSING CALL` records--officer-initiated on-view entries that do not originate from a citizen call for service--represent a distinct category of administrative activity that should be checked for influence on workload estimates.

To assess sensitivity, four denominator tiers were constructed:

**Table 2: Workload Denominator Tiers**

| Tier                      | Description                                                    | Rows    | Exclusions                             |
| ------------------------- | -------------------------------------------------------------- | ------- | -------------------------------------- |
| A                         | Full v0.3 baseline                                             | 155,341 | None                                   |
| B **(preferred main)**    | Exclude final-description PASSING CALL                         | 122,690 | 32,651 PASSING CALL records            |
| C                         | Exclude admin_passing_call subclass                            | 122,549 | 32,792 admin/passing call records      |
| D **(strict robustness)** | Exclude admin_passing_call + admin_meet_notification_transport | 116,518 | 38,823 admin/on-view/transport records |

**Tier B** is the preferred main workload specification. It removes the 32,651 `PASSING CALL` records--on-view officer activity that is not a citizen call for service--while preserving the full CAD taxonomy for all other call types.

**Tier D** is the stricter robustness check. It removes everything in Tier C plus `admin_meet_notification_transport` subclasses (MEET W/CITIZEN, MEET W/CITY EMPLOYEE, MEET W/OFFICER, PRISONER TRANSPORT, URGENT NOTIFICATION, CIT/COMM ENGAGEMENT, ARREST MADE, MUNI INSPECTION).

Under all four tiers, the composite workload index during the Orange Sky event window falls within the $\pm 0.5$ SD noise band, and the direction of the composite is consistent across tiers. The difference between Tier A (composite = 0.059) and Tier D (composite = 0.050) is only 0.009 SD units. This suggests that officer-initiated and administrative on-view records are **not** driving the v0.3 workload estimates--results are robust to their exclusion.

---

## 6. Main Workload Finding

The main descriptive finding from the Orange Sky micro-dynamics analysis is consistent across specifications.

> Across the Orange Sky full-CAD analysis and the historical wildfire-smoke AQI panel, the public-data evidence does not show a robust surge in composite police workload during the focal smoke event. Instead, severe smoke days are associated with lower reported CAD call volume, while administrative/on-view records and text-availability selection explain several earlier apparent workload shifts. The preferred interpretation is a reporting, mobility, and dispatch-measurement story rather than a direct incidence story.

Under the preferred Tier B specification (122,690 records), the event-window composite workload index v3 is **0.057 SD**, with a median of **-0.035**, a 20% trimmed mean of **-0.026**, and a winsorized (5th-95th percentile) mean of **-0.009**. All robust aggregators are within the noise band. The mean daily call volume during the event window (1,633.0 calls) is virtually identical to the seasonal control window (1,634.5 calls) and is lower than both the pre-event (1,714.1 calls) and post-event (1,720.8 calls) windows. This is not a surge--it is a small contraction.

The prior v0.2 text-only estimate of a +0.183 SD event workload index (v2 baseline spec) dropped to **-0.084 SD** in v0.3 (v2 baseline spec), a swing of -0.267 SD. The v0.2 apparent elevation was an artifact of text-availability selection bias. Once all records are included and PASSING CALL on-view entries are removed, the event window is indistinguishable from seasonal norms.

The five-subindex decomposition under Tier B confirms this picture:

- Volume subindex: -0.041 (slightly below seasonal baseline)
- Complexity subindex: +0.044 (modestly elevated, consistent with remaining dispatch-intensive calls)
- Delay subindex: +0.319 (elevated; dispatch queues were slower during the event for the remaining calls)
- Documentation subindex: -0.039 (slightly below baseline)
- Geographic subindex: +0.002 (neutral; no spatial shift)

The elevated delay subindex deserves careful interpretation. The median received-to-dispatch time in the full v0.3 panel (3.8 minutes) is far lower than the v0.2 estimate (21.3 minutes), because the v0.2 text-only filter selected for longer-duration, higher-complexity calls. Even after the full-CAD correction, however, dispatch delays within the event window show a positive subindex (+0.319), meaning that the calls present in the dataset took somewhat longer to dispatch during the smoke event. This is a dispatch-queue metric, not a call-volume metric, and the modest elevation does not translate into an overall workload surge when combined with the volume contraction.

The subindex shares and the composite workload index are useful denominator-sensitivity measures: they describe how administrative records are distributed across call-type, timing, and geographic dimensions within the observed CAD stream. They do not measure underlying incidence. Absolute daily call counts, reported as simple descriptive volumes, are not subject to the compositional assumptions embedded in ratio-based subindices. Both the share-based and count-based measures point in the same direction for this event.

### 6.1 Workload Index v3 Algebraic Derivation

For each district-hour cell $(d,h)$, the Workload Index is reconstructed as the equally-weighted mean of five standardized subindices:

1. **Volume ($V_{d,h}$)**: Raw call volume $Count_{d,h}$ normalized against baseline controls.
2. **Complexity ($C_{d,h}$)**: Share of high-discretion calls:
$$
Complexity_{d,h} = \frac{\sum_{k \in \text{HighDiscretion}} Count_{d,h,k}}{Count_{d,h}}
$$
3. **Delay ($D_{d,h}$)**: Median received-to-dispatch queue time.
4. **Documentation ($F_{d,h}$)**: Narrative text availability rate:
$$
Documentation_{d,h} = \frac{Count_{d,h,\text{has\_text}}}{Count_{d,h}}
$$
5. **Geographic Concentration ($G_{h}$)**: Shannon entropy of call volumes across districts:
$$
Geographic_{h} = -\sum_{d=1}^{D} p_{d,h} \ln(p_{d,h}) \quad \text{where } p_{d,h} = \frac{Count_{d,h}}{TotalCount_{h}}
$$

Each subindex is standardized to z-scores against seasonal non-event controls, and the composite is calculated as:
$$
CompositeIndex_{d,h} = \frac{Z(V_{d,h}) + Z(C_{d,h}) + Z(D_{d,h}) + Z(F_{d,h}) - Z(G_{h})}{5}
$$

*Note: The geographic concentration z-score is subtracted because higher entropy corresponds to lower concentration (more dispersed/easier workload).*

**Code Paths**: Reconstructed via `pilot_911_dv/src/build_workload_v3_fullcad_v03.py` and sensitivity-tested in `build_workload_v3_fullcad_v03_sensitivity.py`.

---

## 7. Historical Wildfire-Smoke AQI Panel (2017-2021)

The Orange Sky micro-dynamics analysis is triangulated with a historical wildfire-smoke AQI panel. This panel pools six major San Francisco wildfire-smoke events from 2017 through 2021, using a daily supervisor-district panel regression with event-by-supervisor-district, day-of-week, and month-year fixed effects. Standard errors are date-clustered. The exposure variables separate the AQI distribution into four bins: clean/moderate ($\text{AQI} \le 100$, the reference category), moderate smoke ($101 \le \text{AQI} \le 150$), severe smoke ($\text{AQI} \ge 151$), and extreme smoke ($\text{AQI} > 200$).

The regression is estimated on 4,587 supervisor-district/day observations across the 11 numbered San Francisco Supervisor Districts.

### 7.1 Call Volume Contraction

The central result is a clear and statistically significant drop in total reported CAD call volume on heavy smoke days:

- Severe smoke ($\text{AQI} \ge 151$): **-7.36** calls per district-day ($p = 0.0148$)
- Extreme smoke ($\text{AQI} > 200$): **-9.36** calls per district-day ($p = 0.0060$)

Because average daily calls per supervisor district hover around 70-90, this represents a roughly 10% to 13% contraction in overall reported emergency service demand under extreme conditions. The moderate smoke bin ($101 \le \text{AQI} \le 150$) shows no significant change (+1.73 calls, $p = 0.5168$), confirming that the volume contraction is specific to the severe-to-extreme tail of the smoke distribution.

### 7.2 Dispatch Delays Fall

The reduction in call demand is mirrored in faster dispatch and closure times:

- Median received-to-dispatch delays fall by **-1.24** minutes on severe days ($p = 0.0163$) and **-1.98** minutes on extreme days ($p = 0.0001$)
- Winsorized received-to-dispatch delays (5th-95th percentile trimmed) fall by **-7.85** minutes on extreme days ($p = 0.0195$), indicating that the extreme right tail of dispatcher wait times is heavily truncated
- Median received-to-close durations fall by **-3.82** minutes on extreme days ($p = 0.0096$)

These reductions reflect a straightforward queue congestion mechanism: with fewer calls entering the queue, dispatchers process and route the remaining calls faster. This is a measurement of system throughput under reduced demand, not a measure of improved operational efficiency.

### 7.3 Officer-Initiated On-View Rates Rise

As incoming citizen call demand drops, officer-initiated on-view activity represents a larger share of observed CAD records:

- On-view flag rate rises by **+2.60** percentage points on severe days ($p = 0.0327$) and **+4.16** percentage points on extreme days ($p = 0.0125$)

Importantly, the raw count of on-view calls shows no significant change (coefficient of +0.88 on extreme days, $p = 0.75$). The on-view rate increase is therefore a **compositional denominator effect**: public dispatch calls drop sharply, so officer-initiated proactive patrols constitute a larger proportion of the total active database. Officers are not necessarily performing more raw proactive work; their proactive work simply represents a larger share of a smaller denominator.

### 7.4 High-Discretion and Unclassifiable Call Patterns

High-discretion call volume shows a statistically non-significant decline (coefficients of -1.09 on severe days and -1.40 on extreme days). The share of high-discretion calls is essentially flat across all smoke bins. Unclassifiable calls--records that could not be mapped to a clear call category--decline significantly on extreme smoke days (-7.75, $p = 0.0021$), and the unclassifiable share falls by -1.60 percentage points ($p = 0.0027$). This pattern is consistent with the interpretation that the call mix does not shift toward more ambiguous or complex call types during extreme smoke; if anything, the remaining calls are more readily classifiable.

### 7.5 Robustness to Specification

A thorough robustness check compared the primary three-bin specification against the two-bin Beland et al. (2021) exposure definition (USG $101 \le \text{AQI} \le 150$, Unhealthy+ $\text{AQI} \ge 151$), with both date-clustered and supervisor-district-clustered standard errors. Switching to the two-bin definition produces an $\text{Unhealthy+}$ coefficient of **-7.73** calls per district-day ($p = 0.006$, date-clustered; $p = 0.030$, area-clustered), directionally identical to the three-bin results. The bin definition is not the driver of any divergence from prior literature. Under area-clustered standard errors (11 supervisor district clusters), the three-bin severe smoke coefficient remains significant ($p = 0.0321$), while extreme smoke becomes marginally significant ($p = 0.0521$), an expected consequence of only 44 extreme-smoke district-days in the panel.

The primary historical CAD specification omits weather controls by design, while Model C adds SFO Airport temperature, precipitation, and wind controls as a robustness check. Under Model C, the Unhealthy+ coefficient remains negative: $\beta = -5.94$, date-clustered $p = 0.0238$, and area-clustered $p = 0.0521$. Separate COVID-era sensitivity checks confirm that the September 2020 Orange Sky event sits squarely within the pandemic period, making it impossible to cleanly separate smoke-period patterns from pandemic-era baseline shifts in mobility, reporting, and dispatch behavior.

### 7.6 The DV Redaction Limitation

Every district-level DV outcome in the historical panel regression produces coefficients of exactly zero with undefined standard errors. This is not a substantive finding about DV incidence. The City of San Francisco suppresses all spatial identifiers--including supervisor district--for calls classified under domestic violence, sexual assault, and child abuse in the public CAD dataset. These records are mapped to `"UNKNOWN"` district and drop out of the 11-district panel. District-level CAD panels are therefore structurally unsuitable for spatial DV inference.

---

## 8. Additional Public-Safety Datasets

Three complementary public-safety datasets were analyzed using the same daily supervisor-district panel framework (Model C), adding weather controls (SFO Airport NOAA station) where available. The sample is restricted to 2018-2021 for PD Incidents and RIPA Stops (excluding 2017 events), while Use of Force retains the full 2017-2021 panel.

### 8.1 PD Incident Reports (2018-2021, 4 Events)

Total PD Incident Reports show a statistically significant decline of **-3.46** reports per district-day on extreme smoke days (SE = 1.06, $p = 0.0013$). Distinct incidents similarly decline by **-1.73** (SE = 0.66, $p = 0.0095$). Subcategory decompositions show declines in assault (-0.41 on extreme days, $p = 0.0062$) and burglary (-0.75 on extreme days, $p = 0.0002$). Larceny/theft shows no significant association. DV-related incident reports show no significant change at conventional levels, though the sample is sparse (only 384 non-zero district-days across 2,695 observations).

The PD Incidents panel confirms the directional pattern from the CAD analysis: extreme smoke days are associated with fewer reported incidents, not more. This extends the finding beyond the dispatch-operations layer into the formal incident-reporting layer.

### 8.2 RIPA Stops (2018-2021, 4 Events)

No statistically significant associations are detected for total RIPA stops, distinct stops, discretionary stops, citations, or arrests at the conventional $p < 0.05$ level under severe or extreme smoke exposure. Moderate smoke days show a decline in warning counts (-1.01, $p = 0.0072$), but the severe and extreme bins are non-significant. The RIPA stops panel does not provide evidence of a systematic shift in officer-initiated stop behavior during heavy smoke.

### 8.3 Police Use of Force (2017-2021, 6 Events)

No statistically significant associations are detected for total Use of Force rows or distinct Use of Force incidents at any smoke exposure level. The UOF panel is sparse (only 607 non-zero district-days across 3,806 observations), limiting statistical precision. The point estimates are small and directionally mixed.

---

## 9. Key Limitations

Several limitations must condition the interpretation of these findings:

**1. Reporting Behavior and Help-Seeking Thresholds.** The observed drop in reported CAD call volume may reflect changes in civilian reporting behavior rather than a true drop in underlying incidents. Under severe smoke, citizens may be less likely to call for minor disputes, property issues, or nuisances, raising the effective threshold for what gets reported. This is a fundamental confound in any study relying on public call-for-service data.

**2. COVID-Era Confounders.** The September 2020 Orange Sky event and the October 2020 Re-burn event occurred during the COVID-19 pandemic. Pandemic-era shifts in baseline mobility, work-from-home patterns, policing practices, and emergency response protocols are confounded with smoke exposure. The 2021 Dixie/Caldor event also falls within the extended pandemic period. The two 2017 events pre-date the pandemic but are not covered by the PD Incidents or RIPA Stops datasets.

**3. Weather Controls.** The primary historical CAD specification omits weather controls by design. Model C adds SFO Airport temperature, precipitation, and wind controls and was successfully estimated across the full 2017-2021 event span. Under Model C, the Unhealthy+ coefficient remains negative: $\beta = -5.94$, date-clustered $p = 0.0238$, and area-clustered $p = 0.0521$.

**4. County-Level AQI Coarseness.** Daily AQI is measured at the San Francisco county level and assumed uniform across all 11 supervisor districts. This ignores local micro-climatic variation in smoke density--for example, coastal fog suppressing smoke in western districts while eastern bay-facing districts experience more severe concentrations. This measurement error attenuates coefficient estimates toward zero and may obscure district-level heterogeneity.

**5. Spatial Redaction of Sensitive Calls.** The suppression of spatial identifiers for DV, sexual assault, and child-abuse calls in the public CAD dataset makes district-level DV panels non-interpretable. This is not a modeling artifact; it is a privacy-protection feature of the public data release. Future DV analysis requires either city-wide aggregates or secure, unredacted administrative data.

**6. Day-of-Week and Holiday Patterns.** The Orange Sky event (Wednesday-Tuesday) and several other smoke events partially overlap with weekends and holidays (e.g., Labor Day near the September 2017 event). Day-of-week fixed effects are included in all panel specifications, but residual holiday effects may persist.

**7. Redaction and Suppression Artifacts.** False positives from broad text-based keyword classification (e.g., CAD codes containing "ro" or similar short substrings) are possible and may introduce some misclassification in the deterministic dictionary fallback track. The v0.3 pipeline mitigates this through curated dictionary rules, but some miscategorization is inevitable in any large-scale administrative classification task.

**8. Limited Number of Events.** With only six wildfire-smoke events in the pooled panel and four events in the incidents/stops panels, statistical power is limited. Results should be interpreted as descriptive patterns rather than precisely estimated effects. Replication with additional cities or extended temporal panels would strengthen confidence.

**9. Denominator-Sensitivity of Share-Based Measures.** The workload subindices (volume, complexity, delay, documentation, geographic) and the composite index are constructed from share-based and ratio-based transformations of CAD administrative records. These measures describe the composition of the observed dispatch stream and are sensitive to changes in the denominator--the total volume and mix of calls entering the system. When total reported call volume contracts (as observed during the Orange Sky event), share-based measures can shift even if underlying administrative activity patterns remain unchanged. Absolute daily call counts are reported alongside share-based measures to allow readers to distinguish compositional shifts from absolute volume changes. This is a descriptive approach; the share-based measures should not be interpreted as causal indicators.

---

## 10. Next Research Direction

The findings point toward three productive next directions:

**Documentation Friction.** The v0.2-to-v0.3 correction revealed that text-availability selection is not a minor nuisance parameter--it is a first-order determinant of workload index estimates. Future work should directly model the determinants of narrative-text recording in CAD systems. Which call types, which districts, and which time periods are more likely to receive text narratives? How does documentation behavior shift during large-scale environmental events? A documentation-friction model would allow explicit correction for text-availability selection rather than relying on deterministic dictionary fallbacks alone.

**Unclassifiable Proxy Analysis.** The large share of records falling into the `unclassifiable` and `other_interpretable` categories--particularly in the CAD fallback track--warrants closer inspection. These records represent the residual of the classification pipeline and may contain systematic information about call types that are genuinely ambiguous or administrative in nature. Tracking the temporal and spatial distribution of unclassifiable records during smoke events may illuminate whether certain types of police-public contact are simply harder to categorize when the environment is disrupted.

**Matched-Control Replication.** The six-event panel provides a foundation, but replication across additional cities or metropolitan areas with comparable public CAD infrastructure would strengthen external validity. A matched-control design--pairing smoke-exposed supervisor districts in San Francisco with demographically and operationally similar districts in non-exposed comparison cities--would address the fundamental limitation that every San Francisco supervisor district shares the same county-level AQI value.

---

*This report uses public, redacted/suppressed 911/CAD call data and SFPD administrative records. All outcome variables are reported counts from administrative data systems. Call counts are treated as reporting measures, not direct incidence measures.*

---

## 11. Appendix: Cross-Stream Dispatch Contraction and Weather Context

This appendix integrates SFFD/EMS reconciliation diagnostics to provide a cross-stream view of the September 10-14, 2020 Orange Sky event window. All outcomes are administrative dispatch records or reported public calls for service, not incidence measures.

### 11.1 Cross-Stream Call Volume Contraction

Table A1 reports mean daily reported calls for the police CAD stream, the Fire/EMS unit-response stream, and the medical/respiratory EMS proxy across three windows: the 40-day pre-event window (August 1 - September 9), the 5-day event window (September 10-14), and the 31-day post-event window (September 15 - October 15).

**Table A1: Mean Daily Reported Calls by Stream and Window**

| Stream | Window | Mean Daily Reported Calls |
|---|---|---|
| Police reported calls | Pre-event (Aug 1 - Sep 9) | 1,675.4 |
| Police reported calls | Event (Sep 10-14) | 1,613.0 |
| Police reported calls | Post-event (Sep 15 - Oct 15) | 1,721.2 |
| EMS reported calls | Pre-event (Aug 1 - Sep 9) | 378.9 |
| EMS reported calls | Event (Sep 10-14) | 348.0 |
| EMS reported calls | Post-event (Sep 15 - Oct 15) | 384.2 |
| Medical/respiratory EMS proxy | Pre-event (Aug 1 - Sep 9) | 319.4 |
| Medical/respiratory EMS proxy | Event (Sep 10-14) | 299.4 |
| Medical/respiratory EMS proxy | Post-event (Sep 15 - Oct 15) | 327.3 |

All three streams show lower mean daily reported calls during the September 10-14 event window compared to both the pre-event and post-event windows. The police stream declines from 1,675.4 to 1,613.0 (a drop of roughly 62 calls per day), the EMS stream declines from 378.9 to 348.0, and the medical/respiratory proxy declines from 319.4 to 299.4. This cross-stream consistency is more consistent with a reporting- and mobility-based interpretation than with a dispatch-stream-specific measurement artifact.

### 11.2 Incident Bundling Diagnostic

Fire/EMS records in the CAD system are unit-response rows: a single dispatched incident can generate multiple response rows. If the event window produced substantially more response rows per unique `call_number`, that observation would be consistent with greater average unit bundling per logged incident--for example, if the smoke event prompted more multi-unit or tiered responses relative to the number of distinct dispatched calls.

Table A2 reports bundling metrics across the three windows.

**Table A2: Fire/EMS Unit Response Rows per Unique Call Number**

| Metric | Pre-event (40 days) | Event Window (5 days) | Post-event (31 days) |
|---|---|---|---|
| Mean rows per call | 2.033 | 2.037 | 2.029 |
| Mean p90 rows per call | 3.0 | 3.0 | 3.0 |
| Max rows per call | 26 | 35 | 20 |
| Mean unique units per call | 2.033 | 2.037 | 2.029 |
| Mean medical/respiratory rows per call | 1.916 | 1.934 | 1.922 |

The mean rows per unique call number are nearly flat across windows (2.033 pre-event, 2.037 event, 2.029 post-event). The medical/respiratory subset shows the same pattern (1.916, 1.934, 1.922). The event window's maximum of 35 rows for a single call number exceeds the pre-event maximum of 26, but this single outlier does not shift the mean bundling ratio. These data do not strongly support increased average incident bundling during the smoke event.

### 11.3 Hourly Saturation Shape

Combined hourly CAD-created records (police reported calls plus Fire/EMS unit-response rows) do not reveal a clean rigid ceiling during the event window. Table A3 summarizes the hourly distribution.

**Table A3: Combined Hourly Administrative Records by Window**

| Metric | Pre-event (960 hours) | Event Window (120 hours) | Post-event (744 hours) |
|---|---|---|---|
| Mean combined rows per hour | 102.0 | 96.7 | 104.2 |
| Standard deviation | 40.7 | 37.8 | 40.9 |
| Coefficient of variation | 0.399 | 0.391 | 0.392 |
| p90 | 152.0 | 142.1 | 155.0 |
| p95 | 165.0 | 152.1 | 166.9 |
| Maximum hourly rows | 237 | 177 | 201 |
| Share of hours at >=95% of window max | 0.10% | 0.83% | 0.94% |

The event-window mean (96.7 rows per hour) is lower than the pre-event mean (102.0) and post-event mean (104.2). The share of hours reaching 95% or more of the window's maximum is very small in all three windows (under 1%). While the event-window share (0.83%) is higher than the pre-event share (0.10%), this does not indicate a tight ceiling constraint--a saturated system would show a much larger proportion of hours clustered near the maximum. Critically, CAD records only capture calls that successfully entered the dispatch system; unanswered or dropped calls do not create CAD rows and cannot be observed in administrative data. Actual 911 switchboard saturation requires DEM trunk-line data and is not testable from CAD records alone.

### 11.4 Weather Context

SFO NOAA daily temperature data provide a local ground-weather reference for the Orange Sky event. Table A4 compares the September 5-9 heat-reference window with the September 10-14 event window.

**Table A4: SFO NOAA Daily Temperature Summary**

| Window | Days | Mean Tmax (F) | Max Tmax (F) | Mean Tmin (F) |
|---|---|---|---|---|
| Pre-event (Aug 1 - Sep 9) | 35 | 75.5 | 99.0 | 57.9 |
| Sep 5-9 heat reference | 5 | 87.4 | 102.0 | 60.9 |
| Event (Sep 10-14) | 5 | 70.6 | 75.9 | 55.6 |
| Post-event (Sep 15 - Oct 15) | 31 | 79.2 | 96.1 | 58.3 |

The September 5-9 heat-reference window shows a mean daily maximum of 87.4 F with a peak of 102.0 F. The September 10-14 event window drops sharply to a mean maximum of 70.6 F, with the highest single-day maximum at 75.9 F--well below both the heat-reference and broader pre-event temperature regimes. This drop of roughly 17 F in mean daily maximum temperature is consistent with ground-cooling effects that can accompany dense aloft smoke layers, which reduce surface solar radiation. The cooling pattern is consistent with the broader interpretation that the Orange Sky event coincided with temporary conditions that may have reduced outdoor activity and mobility, contributing to the observed contraction in reported call volume. This weather context supports a denominator-sensitivity interpretation rather than a causal incidence claim.

In this report, the "solar shield" idea should be treated as a descriptive shorthand for a plausible weather-context mechanism, not as an identified causal mechanism. The public data used here verify the timing of a sharp SFO ground-temperature drop and the simultaneous contraction in reported police and Fire/EMS administrative dispatch records. They do not directly observe the vertical smoke profile, surface radiation, private mobility, unanswered 911 calls, or underlying incident occurrence. For that reason, the appendix uses the more conservative phrase "ground-cooling context" and treats the aloft-smoke explanation as a plausible interpretation that would require external meteorological validation for stronger claims.

Taken together, the cross-stream contraction, the near-flat incident bundling, the absence of a clean hourly ceiling in CAD records, and the sharp ground-temperature drop between September 5-9 and September 10-14 provide convergent support for a denominator-sensitivity and weather-context interpretation of the Orange Sky event window. The direction and cross-stream consistency of the declines are descriptive patterns consistent with reduced reporting and mobility during an extreme environmental event, not causal incidence claims.
