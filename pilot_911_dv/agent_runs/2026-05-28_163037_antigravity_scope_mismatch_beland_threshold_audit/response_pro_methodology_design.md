# Methodology Critique and Exposure-Bin Design for Wildfire Smoke and Police Operational Workload

**Document Purpose**  
Critique the current event definition (AQI > 100) in light of the Beland (2021) threshold, propose a Beland-aligned daily exposure-bin panel regression, and outline a robustness plan to test the **threshold dilution hypothesis**: that pooling mild and severe smoke days masks the operational stress signal that Beland’s work identifies at higher PM₂.₅ levels. The design leverages the SF 911/CAD recurrence panel (2017‑2024) and the recently developed workload index framework.

---

## 1. Critique of Pooling AQI > 100 Days

Beland’s working paper links police workload, deployment, and responsiveness to 24‑hour PM₂.₅ concentrations, with the strongest effects emerging at **PM₂.₅ ≥ 55.5 µg m⁻³** (approximately AQI ≥ 151 under the U.S. AQI breakpoints). The current Orange Sky event definition aggregates all days with AQI > 100—a range that includes both mild smoke (AQI 101‑150) and the hazardous conditions (AQI ≥ 151) that Beland shows drive officer withdrawal, slower response times, and reduced geographic coverage.

### 1.1 Dilution of the Operational-Signal Gradient

- **Non‑linearity**  
  The relationship between air pollution and police safety production is likely convex: mild smoke may generate little or no workload disruption, whereas unhealthful‑to‑hazardous concentrations trigger protective responses (reduced proactive stops, longer call‑handling, greater documentation friction). When all AQI > 100 days are treated as a single “event,” the regression coefficient on the event indicator averages across a flat region and a steep region, systematically shrinking the estimated effect of severe smoke toward zero.

- **Heterogeneous channel activation**  
  At AQI 101‑150, the primary recorded‑call changes might be modest and driven by civilian behavioral adjustments (e.g., staying indoors). At AQI ≥ 151, second‑order operational effects—officer rotation, shift‑duration policy, triage decisions—may dominate. Pooling obscures the threshold at which these mechanisms switch on.

- **Statistical power loss**  
  If the true workload shock is concentrated in the top AQI bin (≥ 151), but that bin represents a minority of “> 100” days, the average effect estimated over the pooled window will be attenuated. In the Orange Sky event, only 2‑3 days exceeded AQI 151; the other 3‑4 “> 100” days pull the average toward the null, risking a false‑negative interpretation when testing for a Beland‑type operational surge.

### 1.2 Temporal Averaging Across Event Windows

The current event‑window contrast (event vs. a matched non‑smoke window) further compounds the dilution. If a 6‑day event window mixes mild and severe days, the mean over the window averages away the internal structure. Even a sharp, two‑day spike in operational stress will be reduced by the four milder days, making it harder to detect a Beland‑consistent pattern.

**Consequence for the Orange Sky project:**  
Failing to separate exposure bins invites the conclusion that “no workload surge occurred” when, in fact, a surge may have been present but confined to the handful of days that reached Beland’s threshold. The result is a misleading interpretation that the SF police response system was resilient to smoke, when the data are simply insufficiently resolved.

---

## 2. Beland‑Aligned Daily Exposure‑Bin Panel Regression

To test the threshold dilution hypothesis, we propose a **district‑day panel regression** with categorical AQI indicators that respect Beland’s breakpoint.

### 2.1 Unit of Observation and Sample

- **Unit**: police district × date. SF has 10 police districts; with 8 years (2017‑2024) × 365 days, the full panel provides ≈ 29 200 observations, though only a minority will experience smoke.
- **Time frame**: all days in 2017‑2024 with non‑missing AQI and CAD outcomes. Restrict to dates where the SF `fire_smoke_hazard` ambient is not contaminated by non‑wildfire events (e.g., local fires with different dynamics), or include event‑specific fixed effects to absorb such shocks.

### 2.2 Regression Specification

$$
\begin{aligned}
Y_{i,t} &= \underbrace{\beta_{1}\, \text{AQI}_{\text{mild},t}}_{\text{(100–150)}} + \underbrace{\beta_{2}\, \text{AQI}_{\text{sev},t}}_{\text{(151–200)}} + \underbrace{\beta_{3}\, \text{AQI}_{\text{ext},t}}_{\text{(>200)}} \\
&\quad + \boldsymbol{\gamma}\,\mathbf{W}_{t} \\
&\quad + \alpha_{i} \\
&\quad + \lambda_{\text{dow}(t)} \\
&\quad + \theta_{\text{my}(t)} \\
&\quad + \varepsilon_{i,t},
\end{aligned}
$$

**Variable definitions:**

| Symbol | Description |
|--------|-------------|
| $Y_{i,t}$ | Operational-outcome count or continuous measure in district $i$ on date $t$ |
| $\text{AQI}_{\text{mild},t}$ | Indicator: 1 if daily AQI (mean of the 24‑hour AQI) is 100–150, 0 otherwise |
| $\text{AQI}_{\text{sev},t}$  | Indicator: 1 if daily AQI is 151–200, 0 otherwise |
| $\text{AQI}_{\text{ext},t}$  | Indicator: 1 if daily AQI > 200, 0 otherwise |
| $\mathbf{W}_{t}$ | Vector of weather controls at city‑day level: daily max temperature (°F), total precipitation (in), mean wind speed, indicators for federal holidays |
| $\alpha_{i}$ | Police‑district fixed effects, absorbing time‑invariant district characteristics |
| $\lambda_{\text{dow}(t)}$ | Day‑of‑week fixed effects (7 categories) |
| $\theta_{\text{my}(t)}$ | Month‑by‑year fixed effects (96 categories) to capture seasonality and COVID‑era shifts |
| $\varepsilon_{i,t}$ | Error term |

**Reference category:** AQI < 100 (i.e., “good” and “moderate” air quality). The coefficients $\beta_2$ and $\beta_3$ directly estimate the additional effect of reaching Beland’s “unhealthful for sensitive groups” and higher levels relative to clean air, net of mild smoke.

**Alternative specification (cross‑event pooled):** When pooling multiple smoke events, include **event‑by‑district fixed effects** $\alpha_{e,i}$ to isolate within‑event exposure variation and prevent confounding by event‑specific baseline differences:

$$
Y_{e,i,t} = \sum_{k} \beta_k \,\text{bin}_{k,e,t} + \boldsymbol{\gamma}\,\mathbf{W}_{t} + \alpha_{e,i} + \lambda_{\text{dow}(t)} + \theta_{\text{my}(t)} + \varepsilon_{e,i,t}.
$$

### 2.3 Inference

- **Standard‑error clustering**: Cluster at the **date** level to account for city‑wide spatial correlation driven by a common air‑quality shock. As a sensitivity check, also cluster at the **district** level or use two‑way clustering (Cameron, Gelbach & Miller).
- **Multiple‑hypothesis correction**: When examining many outcome classes, apply the Benjamini‑Hochberg procedure to control the false‑discovery rate.

---

## 3. Outcomes: Operational Workload Measures

We map each outcome to a dimension of the Beland‑style production‑of‑safety framework. All outcomes are derived from the cleaned `micro_record_panel`.

### 3.1 Aggregate Call Volume and First‑Order Operational Classes

1. **Total CAD calls** – number of distinct `record_id_hash` entries per district‑day.  
   (Captures overall demand pressure on dispatch.)

2. **Counts by first‑order class** (from `first_order_class` field):  
   - `traffic_vehicle`  
   - `assault_threat_fight`  
   - `suspicious_trespass_security`  
   - `noise_disturbance`  
   - `welfare_mental_health`  
   - `property_theft_burglary`  
   - `alarm_admin_service`  
   - `weapons_violence_public_safety`  
   - `medical_ems`  
   - `fire_smoke_hazard`  
   (Allows testing whether certain call types shift, e.g., traffic stops decline while welfare checks rise.)

### 3.2 High‑Discretion and Officer‑Initiated Proxies

- **High‑discretion call classes**: define as calls where officer discretion is likely to influence recording, dispatch, or response:  
  - `suspicious_trespass_security`  
  - `noise_disturbance`  
  - `welfare_mental_health`  
  - `traffic_vehicle` (many are officer‑initiated stops or vehicle checks, though in CAD they are citizen‑reported; still, as a proxy for proactive policing, they are high‑discretion).  
  For each class, count by district‑day and compute the share of total calls.

- **On‑view flag rate** (`onview_flag`) – proportion of calls flagged as on‑view (officer‑initiated), reflecting proactive presence. This is the closest SF analog to Beland’s “police stops” and “units/officers.”

### 3.3 Documentation Friction and Data Quality

Beland’s mechanism implies that under extreme smoke, officers may write shorter or less informative reports, and dispatchers may assign generic codes. We operationalize this with:

- **Unclassifiable rate**: proportion of calls where `first_order_classifiable == 0` (i.e., reallocation to `unclassifiable_code_context` or NLP label `not_classifiable`).
- **Note‑length proxy**: average of `note_text_length_proxy` (when `text_available == 1`) per district‑day.
- **Redaction/suppression rate**: proportion of calls with `note_text_length_proxy == 0` or an explicit suppression flag (if available), though the current panel lacks a direct suppression indicator beyond zero‑length notes; we can use the `sensitive_call` flag from the raw data if loaded.
- **DV‑NLP not‑classifiable rate**: proportion of calls where `dv_nlp_label == 'not_classifiable'`.

### 3.4 Timing and Delay

- **Median received‑to‑dispatch minutes** (`received_to_dispatch_minutes`) – dispatch delay.
- **Median dispatch‑to‑onscene minutes** (`dispatch_to_onscene_minutes`) – response travel time.
- **Median received‑to‑close minutes** (`received_to_close_minutes`) – total incident handling.
- **Extreme delay flags**: proportion of calls with dispatch > 30 min or onscene > 60 min, as a proxy for system congestion.

### 3.5 Workload Subindices (District‑Day)

Using the v3 workload index framework but recomputed as daily district aggregates from the hour‑level data:

- **Volume subindex**: z‑score of total call count.
- **Task‑complexity subindex**: z‑score of the proportion of high‑priority (`priority_original` = A/B) or complex call types.
- **Processing‑delay subindex**: average of standardized timing measures.
- **Documentation‑friction subindex**: average of standardized unclassifiable rate and (negative) note‑length proxy.
- **Geographic‑concentration subindex**: Herfindahl‑based measure of call concentration across neighborhoods within a district.
- **Overall composite**: equal‑weight mean of available subindices.

---

## 4. Robustness Plan

### 4.1 Alternative Exposure Thresholds and Splines

- **Three thresholds** as in the main specification (100, 151, 200). Test whether $\beta_2$ and $\beta_3$ are significant while $\beta_1$ is not.
- **Continuous PM₂.₅ response**: replace bin indicators with a restricted cubic spline of daily PM₂.₅ (when underlying concentration data are available) to visually inspect non‑linearity.
- **Binary Beland‑threshold indicator**: `1[AQI ≥ 151]` alone, to simplify the test.

### 4.2 Matched Calendar Controls

For each District‑Day with AQI ≥ 151, construct a matched comparison set: the same district, same day of the week, in the same month, in non‑smoke years or in pre‑/post‑event weeks. Compare outcomes using paired t‑tests or conditional logit models to avoid confounding by day‑of‑week and season.

### 4.3 Leave‑One‑Day‑Out Analysis

Remove each individual severe‑smoke day (AQI ≥ 151) from the sample and re‑estimate $\beta_2$. If the coefficient is driven by a single extreme day, it will be fragile; if it remains stable, the signal is robust.

### 4.4 Block Permutation and Placebo Windows

- **Block permutation**: Randomly shift the entire time series of AQI bins by multiples of 7‑day blocks (to preserve day‑of‑week structure) and re‑estimate the regression 1 000 times. The empirical p‑value is the share of placebo coefficients that exceed the actual $\beta_2$ in absolute value.
- **Placebo event windows**: Define artificial “smoke” windows on dates with no actual smoke but similar weather, and check that the operational outcomes do not show spurious effects.

### 4.5 Sensitivity to Spatial Aggregation

Estimate models at the **date** level (city‑wide) to check if district‑specific patterns aggregate to the same conclusion; also at the **neighborhood** level (analysis_neighborhood) to test within‑district heterogeneity.

---

## 5. Sample‑Size Concerns and the Necessity of Cross‑Event Pooling

### 5.1 Orange Sky in Isolation

The Orange Sky event (2020‑09‑10 to 2020‑09‑15) contains only **2‑3 days** with AQI ≥ 151 (depending on the exact daily AQI values from the source). With 10 districts, that yields roughly 20–30 observations in the $\text{AQI}_{\text{sev}}$ bin. This narrow exposure makes it impossible to separately estimate $\beta_2$ and $\beta_3$ with any precision; standard errors will be large, and the test will have low power. Even a true Beland‑sized effect might go undetected purely because of insufficient *severe*‑smoke days.

### 5.2 The Recurrence Panel Solution

The SF smoke recurrence registry (2017‑2024) includes events such as the **2018 Camp Fire** (15 days, many with AQI > 150) and the **2017 North Bay Fires**, providing additional extreme‑AQI days. Pooling all events:

- Increases the number of severe‑smoke district‑days, allowing precise estimation of the $\beta_2$ and $\beta_3$ coefficients.
- Allows inclusion of **event‑by‑district fixed effects** that absorb event‑specific baseline differences, so the identifying variation comes from *within‑event* daily fluctuations in AQI bins.
- Permits a formal interaction test: $\text{AQI}_{\text{sev}}\times \mathbf{1}[\text{OrangeSky}]$ to assess whether the Orange Sky response differs from other events.

**Threshold dilution hypothesis test**: Compare the coefficient on a simple `AQI > 100` indicator with the coefficients on the decomposed bins. If the simple indicator is small and non‑significant while $\beta_2$ or $\beta_3$ is large and significant, we have direct evidence of dilution.

### 5.3 Recommended Pooled Specification

```math
\begin{aligned}
Y_{e,i,t} &= \beta_1\,\text{mild}_{e,t} + \beta_2\,\text{sev}_{e,t} + \beta_3\,\text{ext}_{e,t} \\
&\quad + \gamma\,\mathbf{W}_{t} + \alpha_{e,i} + \lambda_{\text{dow}(t)} + \theta_{\text{my}(t)} + \varepsilon_{e,i,t},
\end{aligned}
```

where $e$ indexes event. The fixed effects $\alpha_{e,i}$ absorb the fact that a district may have different baseline call volumes in 2018 than in 2020; the month‑year effects control for common seasonal patterns across years.

**Estimation**: OLS with clustered standard errors at the date level. Weighted by district population (if desired) to improve precision.

---

## 6. Conclusion and Next Steps

The current project’s reliance on an AQI > 100 event definition risks missing the operational workload signal that Beland’s threshold predicts. By shifting to a **daily district‑day exposure‑bin panel** and pooling all SF smoke events from the recurrence registry, we can:

1. **Directly test the dilution hypothesis**—showing that a simple > 100 indicator yields attenuated estimates compared to the Beland‑bin indicators.
2. **Produce the first granular evidence** of how wildfire smoke alters the production of public safety at a level of spatial and temporal detail that matches Beland’s original design.
3. **Provide robust, replicable results** through the proposed suite of alternative specifications, placebo tests, and leave‑one‑out analyses.

**Immediate implementation tasks:**
- Assemble the daily AQI series for 2017‑2024 (already partially available in `source_data`).
- Merge the AQI bins to the `micro_record_panel` district‑day aggregates.
- Implement the pooled regression in a modular script under `pilot_911_dv/src/`.
- Generate a validation report comparing simple event‑indicator versus binned‑exposure models for all outcomes listed in Section 3.

This design transforms the Orange Sky pilot into a generalizable test of Beland’s operational‑stress hypothesis, directly addressing the measurement and dilution concerns that currently limit the interpretation of the NLP‑based workload findings.