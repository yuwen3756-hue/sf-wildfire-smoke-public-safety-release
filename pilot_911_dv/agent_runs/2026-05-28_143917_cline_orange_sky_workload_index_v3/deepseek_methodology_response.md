# DeepSeek V4 Pro Methodology Response

**Model:** deepseek/deepseek-v4-pro-20260423
**Provider:** DeepSeek
**Tokens used:** {'prompt_tokens': 1954, 'completion_tokens': 8000, 'total_tokens': 9954, 'cost': 0.00780999, 'is_byok': False, 'prompt_tokens_details': {'cached_tokens': 0, 'cache_write_tokens': 0, 'audio_tokens': 0, 'video_tokens': 0}, 'cost_details': {'upstream_inference_cost': 0.00780999, 'upstream_inference_prompt_cost': 0.00084999, 'upstream_inference_completions_cost': 0.00696}, 'completion_tokens_details': {'reasoning_tokens': 6005, 'image_tokens': 0, 'audio_tokens': 0}}

---

## Quantitative Methods Advisor: Workload Index v3 Specification

This document provides a complete algebraic framework for constructing and comparing workload indices from San Francisco CAD data during the September 10–15, 2020 wildfire smoke event. All normalisation baselines are derived **exclusively** from the seasonal non-event control window.

---

### 1. Unit of Observation

**Primary unit:** police district × hour cell, formed by cross‑classifying `police_district` and `hour_of_day` (0–23) for a given `date`.  
*Secondary (robustness) unit:* police district × day cell.

**Zero‑call cells:**  
- A cell with zero calls has `volume = 0` but no call‑level metadata (complexity, delay, documentation).  
- The volume subindex is defined for all cells.  
- Complexity, delay, and documentation subindices are defined only for cells with **≥1 call**.  
- The geographic concentration subindex is defined for all cells belonging to a **date‑hour** that has ≥1 call citywide; otherwise it is missing.  
- Window‑level summaries use all available cell‑level values for each subindex; missing cells are excluded listwise per subindex. Coverage (number of contributing cells) is reported for each subindex.

---

### 2. Component Subindices

Every subindex is expressed as a z‑score relative to a baseline distribution estimated only from the **seasonal non‑event control** window.  
Denote a cell by the triple \((d, p, h)\): date \(d\), police district \(p\), hour \(h\), with matching day‑of‑week \(w = \text{dow}(d)\).

---

#### 2a. Volume Subindex

Let \(C_{d,p,h}\) be the raw call count.

\[
\mu_{V}(p,h,w) = \frac{1}{|\mathcal{C}_{p,h,w}|} \sum_{d' \in \mathcal{C}_{p,h,w}} C_{d',p,h}
\]

\[
\sigma_{V}(p,h,w) = \sqrt{ \frac{1}{|\mathcal{C}_{p,h,w}|-1} \sum_{d' \in \mathcal{C}_{p,h,w}} (C_{d',p,h} - \mu_V)^2 }
\quad\text{if }|\mathcal{C}| \ge 2
\]

where \(\mathcal{C}_{p,h,w}\) is the set of control dates that match the same district, hour, and day‑of‑week.  
If \(\sigma_V = 0\) (no variation in the control distribution), set \(z_{\text{vol}} = 0\).  
Otherwise

\[
z_{\text{vol}}(d,p,h) = \frac{C_{d,p,h} - \mu_V}{\sigma_V}
\]

**Edge case:** If the baseline cell is missing (fallback to coarser stratum, see §3), use the fallback \(\mu,\sigma\).

---

#### 2b. Complexity Subindex

Calls are classified as **high‑complexity** if `first_order_class` is one of:
`assault_threat_fight`, `weapons_violence_public_safety`, `welfare_mental_health`,
`domestic_family_conflict`, `medical_ems`, `missing_person_child_custody`, `fire_smoke_hazard`.

**Low‑complexity:** `traffic_vehicle`, `alarm_admin_service`, `unclassifiable_code_context`, `other_interpretable`.

For a cell with \(N = H + L > 0\), define  
\(H\) = number of high‑complexity calls,  
\(p_{\text{cplx}} = H / N\).

From control cells with \(N>0\) in the matched stratum, compute  
\(\mu_H, \sigma_H\) (absolute high‑complexity count) and \(\mu_p, \sigma_p\) (proportion).

\[
z_H = \frac{H - \mu_H}{\sigma_H}, \qquad
z_p = \frac{p_{\text{cplx}} - \mu_p}{\sigma_p}
\]

If a standard deviation is zero, set the corresponding z‑score to 0.  
**Cell‑level complexity subindex:**

\[
z_{\text{cplx}}(d,p,h) = \frac{z_H + z_p}{2}
\]

Defined only when \(N>0\).

---

#### 2c. Delay Subindex

Three timing measures:  
- `received_to_dispatch_minutes` (RD)  
- `dispatch_to_onscene_minutes` (DO)  
- `received_to_close_minutes` (RC)

For a cell with \(N>0\), compute the arithmetic means \(\overline{RD}, \overline{DO}, \overline{RC}\) using only non‑missing values. If a measure is entirely missing for the cell, its mean is `NA`.

From control cells with \(N>0\) in the matched stratum, compute  
\(\mu_{RD}, \sigma_{RD}, \mu_{DO}, \sigma_{DO}, \mu_{RC}, \sigma_{RC}\).

Standardise each available mean:

\[
z_{RD} = \frac{\overline{RD} - \mu_{RD}}{\sigma_{RD}}, \quad
z_{DO} = \frac{\overline{DO} - \mu_{DO}}{\sigma_{DO}}, \quad
z_{RC} = \frac{\overline{RC} - \mu_{RC}}{\sigma_{RC}}
\]

(if \(\sigma = 0\), set z = 0).  
**Cell‑level delay subindex:**

\[
z_{\text{delay}}(d,p,h) = \frac{ \sum_{k \in \{RD,DO,RC\}} \mathbf{1}(\text{available})_k \cdot z_k }{ \sum_{k} \mathbf{1}(\text{available})_k }
\]

If no timing measure is available, the subindex is `NA` for that cell.

---

#### 2d. Documentation Friction Subindex

**Components:**  
- \(f\) = share of calls in the cell where `dv_nlp_label == "not_classifiable"`.  
- \(\overline{L}\) = mean of `note_text_length_proxy` (character length).

From control cells with \(N>0\) in the matched stratum, compute  
\(\mu_f, \sigma_f\) and \(\mu_L, \sigma_L\).

Standardise:

\[
z_f = \frac{f - \mu_f}{\sigma_f}, \qquad
z_L = \frac{\overline{L} - \mu_L}{\sigma_L}
\]

Both higher \(f\) (more unclassifiable) and lower \(\overline{L}\) (shorter notes) indicate greater friction. Combine by inverting the length component:

\[
z_{\text{doc}}(d,p,h) = \frac{z_f + (-z_L)}{2}
\]

If only one component is available, use that single z‑score. If neither is available (e.g., no calls or all notes missing), the subindex is `NA`.

---

#### 2e. Geographic Concentration Subindex

For each date‑hour \((d,h)\) with total citywide calls \(T_{d,h} = \sum_p C_{d,p,h} > 0\), compute the share of calls in the busiest district:

\[
\text{max\_share}_{d,h} = \max_{p} \frac{C_{d,p,h}}{T_{d,h}}
\]

From control hours matched by day‑of‑week \(w\) and hour \(h\) (citywide), compute \(\mu_{\text{ms}}(h,w), \sigma_{\text{ms}}(h,w)\) using only hours with \(T>0\).

\[
z_{\text{geo}}(d,p,h) = \frac{\text{max\_share}_{d,h} - \mu_{\text{ms}}}{\sigma_{\text{ms}}}
\]

This value is identical for all districts in the same date‑hour.  
If \(T_{d,h}=0\), the subindex is `NA` for all cells of that hour.

*Note:* Higher z‑scores indicate **more concentrated** call geography (less dispersion).

---

### 3. Baseline Construction

Baseline parameters (\(\mu,\sigma\)) for each subindex are estimated exclusively from the **seasonal non‑event control** window (August 1 – September 9 and October 16 – October 31, 2020, excluding the event and post‑event recovery periods).

**Primary matching strata:**  
`police_district` × `hour_of_day` × `day_of_week`.

If the number of contributing control dates in a primary stratum is **< 5**, fall back hierarchically:

| Level | Stratum description               |
|-------|-----------------------------------|
| 1     | district × hour × day‑of‑week    |
| 2     | district × hour (pool all days)  |
| 3     | hour × day‑of‑week (pool districts)|
| 4     | hour only (pool all)              |
| 5     | global (all control data)         |

Use the **first level** that contains ≥5 control observations for the relevant cell type (volume: cells with any call count; complexity/delay/doc: cells with ≥1 call; geographic: hours with ≥1 citywide call).  
If even the global level has <5 observations,