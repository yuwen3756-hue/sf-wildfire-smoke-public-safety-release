# Methodology and Research Design Report

**Package:** `sf_wildfire_smoke_public_safety_aqi`
**Date:** 2026-05-28
**Corresponding Analysis:** [03_historical_aqi_panel_and_robustness.md](03_historical_aqi_panel_and_robustness.md)

**Interactive Reproduction Notebook:** [`notebooks/reviewer_reproduce_and_explore.ipynb`](../notebooks/reviewer_reproduce_and_explore.ipynb) — Section 8: Historical Panel Regression Demo | Section 9: Robustness Checks

> [!NOTE]
> **Current Interpretation After v0.3:** The v0.3 full-CAD classification scale-up (documented in the [Full CAD Report](01_full_cad_classification_and_workload_report.md), Sections 3-4) corrected the text-availability selection bias that affected earlier v0.2 estimates. The v0.2 text-only NLP subset systematically overrepresented complex, high-duration calls and undercounted the large volume of routine CAD activity. The v0.3 hybrid NLP/CAD dictionary pipeline expanded the panel from 43,222 text-only records to 155,341 full-CAD records, dropping the unclassifiable rate from 5.95% to 0.00%, reducing the median received-to-dispatch time from 21.3 to 3.8 minutes, and shifting the composite workload index from an apparent +0.183 SD elevation to a neutral estimate indistinguishable from seasonal norms. All regression results in the historical panel analysis use the full v0.3 CAD data, not the v0.2 text-only subset.

This document presents the econometric design, data construction logic, and structural identification constraints that underpin the supervisor-district/day panel regression analysis. It is written for a reader who wishes to evaluate the internal logic of the research design—the theoretical framing, the trade-offs embedded in the panel structure, the algebraic specification, and the robustness tests that probe its reliability. For the full table of estimated coefficients, diagnostic plots, and substantive interpretation, consult [03_historical_aqi_panel_and_robustness.md](03_historical_aqi_panel_and_robustness.md).

---

## 1. Theoretical Framework and Research Design

### 1.1 From Individual Behavior to System-Level Production

The prevailing framing in the air-pollution and policing literature asks whether ambient pollution raises police workload or officer intensity—conceptualized at the level of individual behavior: does pollution exposure cause an officer to make more stops, or a civilian to commit more offenses? This framing treats each CAD record as a direct manifestation of an underlying incident and seeks to recover a pollution–incidence elasticity.

This study takes a different approach. Rather than modelling smoke exposure as a direct cause of individual incident rates, we treat severe wildfire smoke as an **environmental constraint** that restructures the entire public-safety production function. Three system-level channels are affected simultaneously:

- **Civilian mobility and reporting.** Severe smoke suppresses outdoor foot traffic, retail activity, and vehicular movement, which in turn limits the opportunity structure for street-level disputes, property incidents, and noise nuisances that generate citizen-initiated calls for service. Moreover, the *threshold* at which citizens choose to call 911 may shift: under hazardous air quality, a minor dispute or nuisance that would normally trigger a call may go unreported because the potential reporter stays indoors.

- **Dispatcher queue dynamics.** Reduced incoming call volume directly eases dispatcher congestion. When fewer calls compete for dispatcher attention, the median and right-tail of received-to-dispatch delays contract—not because dispatchers become more efficient, but because the queue pressure falls.

- **Officer proactive capacity.** As the denominator of citizen-dispatched calls shrinks, officer-initiated (on-view) patrols constitute a larger *share* of the remaining CAD records, even if the absolute count of proactive patrols is unchanged. This is a compositional, denominator-driven effect, not evidence that officers increase patrol intensity.

These three channels are not independent—they are jointly determined by the same smoke exposure shock. The analysis therefore frames its estimates as **descriptive patterns in reported public-safety production**, not as causal estimates of smoke's effect on true incident rates.

### 1.2 Reported Measures vs. Incidence Measures

A critical conceptual distinction runs through every aspect of this design. The outcome variables in the public SF CAD panel are **reported calls and dispatch-derived operational metrics**—not direct observations of true incident incidence. The mapping from true incidence to reported calls is mediated by:

1. **Reporting thresholds.** Citizens must decide that an incident warrants a 911 call, a decision influenced by perceived severity, alternative resolution channels, and the physical cost of reporting (e.g., going outside in heavy smoke).
2. **Dispatch classification.** Call-takers assign incident categories and priority levels; ambiguous situations may be classified differently across time or dispatchers.
3. **Administrative completeness.** Some CAD records lack complete timestamp, location, or classification fields and are routed to "unclassifiable" or "unknown" categories.

Throughout this report, the terms "associated with," "descriptive pattern," "consistent with," and "reporting measure" are used deliberately. The language avoids causal claims—"caused by," "treatment effect," "impact estimate"—because the design cannot separately identify changes in true incidence from changes in reporting behavior or administrative recording practice.

---

## 2. Panel Structure and Unit of Observation

The overall data flow and aggregation pipeline is illustrated below:

![Pipeline Diagram](../plots/pipeline_diagram.png)

### 2.1 The Supervisor-District/Day Panel

The unit of observation is a **supervisor-district/day**: one of 11 numbered San Francisco Supervisor Districts on a specific calendar date, pooled across 6 historical wildfire-smoke events covering 2017 through 2021. The full panel contains **4,587 supervisor-district/day observations**.

Choosing the supervisor district as the spatial unit is a deliberate design decision. San Francisco's public Socrata CAD database contains two spatial hierarchies relevant to policing: the 11 numbered Supervisor Districts (political/administrative boundaries) and the 10 named Police Districts (operational command areas: Mission, Tenderloin, Central, etc.). We selected supervisor districts because they are consistently populated across all historical smoke events from 2017 to 2021 in the public CAD feed, whereas police-district identifiers exhibit inconsistent coverage in the pre-2020 data extracts. The 10 named police districts are used in a separate, finer-grained analysis—the Orange Sky micro-dynamics hourly panel—which is restricted to a single 2020 event window where police-district coverage is complete.

The temporal structure pools six discrete event windows, each composed of a pre-event period, the core smoke-event dates, and a post-event period (typically 30 days on either side of the event). The six events are:

| Event | Core Dates | Characteristic |
|:------|:-----------|:---------------|
| Sept 2017 Wine Country Smoke | Sept–Oct 2017 | Pre-COVID baseline |
| Aug 2018 Mendocino Complex | Aug–Sept 2018 | Pre-COVID baseline |
| Nov 2018 Camp Fire | Nov–Dec 2018 | Longest event window (15 core days) |
| Sept 2020 Orange Sky | Sept 2020 | Highest extreme-AQI density |
| Oct 2020 Re-burn Smoke | Oct–Nov 2020 | Moderate smoke, COVID-era |
| Aug–Sept 2021 Dixie/Caldor | Aug–Oct 2021 | Late-COVID period |

By pooling these six event-specific windows rather than estimating a single continuous panel over 2017–2021, the design confines identification to **within-event time variation**. Each event window acts as its own temporal case study; the event-by-district fixed effects (described in Section 3) ensure that comparisons are always made within the same event-district combination, eliminating contamination from secular trends that span across events.

### 2.2 Temporal Aggregation Trade-offs

Aggregating CAD records to the **daily supervisor-district level** involves a deliberate trade-off. The daily panel provides stable count-based outcome measures—total calls per district-day typically range from 70 to 90, providing sufficient variation for regression estimation. Daily timing metrics (median received-to-dispatch and received-to-close durations) benefit from aggregation because outlier calls with extreme durations (e.g., a single 4-hour dispatch delay from a low-priority noise complaint) are smoothed by the within-district median.

The cost of this aggregation is the loss of **hourly micro-dynamics**. Smoke concentrations can vary substantially within a single day—morning marine layers can trap particulates while afternoon sea breezes clear the air. An hourly panel could, in principle, exploit this intra-day variation for sharper exposure identification. However, constructing reliable hourly AQI bins for San Francisco County from publicly available EPA data is infeasible for the full 2017–2021 span (the EPA's daily AQI product reports only 24-hour aggregated values). The daily panel thus represents a practical compromise between data availability and temporal resolution.

Additionally, daily aggregation washes out call-level heterogeneity: each observation collapses multiple CAD records with different classification codes, dispatch priorities, and resolution pathways into aggregate counts and medians. The benefit is analytical tractability and statistical stability; the cost is that call-type substitution effects (e.g., officers reallocating from traffic stops to domestic calls within a shift) are invisible at the district-day level.

### 2.3 Outcome Construction

CAD incident categories from the Socrata API are mapped to first-order operational classes: total calls, high-discretion calls (categories where officer judgment plays a large role in response), unclassifiable calls (records with ambiguous or missing classification), and call-type subclasses (theft, assault, traffic, noise nuisance, and others). Timing metrics (`recv_to_dispatch_min` and `recv_to_close_min`) are reported at the median and at the 5%-trimmed winsorized level to reduce the influence of extreme outlier calls.

The **on-view flag rate** (share of calls flagged as officer-initiated rather than citizen-dispatched) is constructed as a ratio: on-view calls divided by total calls per district-day. This is explicitly a compositional metric—changes in the on-view rate reflect changes in the denominator (citizen-dispatched call volume) at least as much as they reflect changes in the numerator (officer-initiated activity). This interpretation is confirmed by the regression results: the raw on-view *count* shows no statistically significant change under smoke exposure, while the on-view *rate* rises due to the sharp contraction in total calls.

AQI exposure bins are assigned at the **county-day level** using EPA daily PM2.5 AQI readings for San Francisco County (FIPS code 075). The daily AQI value is assumed uniform across all 11 supervisor districts—a limitation discussed in the main report ([03_historical_aqi_panel_and_robustness.md](03_historical_aqi_panel_and_robustness.md), Section 7).

---

## 3. Econometric Specification and Identification

### 3.1 The Estimating Equation

For each outcome variable $Y$, the following fixed-effects specification is estimated by ordinary least squares:

$$
Y_{e,i,t} = \beta_{1} \cdot \text{ModerateSmoke}_{e,t} + \beta_{2} \cdot \text{SevereSmoke}_{e,t} + \beta_{3} \cdot \text{ExtremeSmoke}_{e,t} + \alpha_{e,i} + \lambda_{\text{dow}(t)} + \theta_{\text{my}(t)} + \varepsilon_{e,i,t}
$$

where:

| Symbol | Definition |
|:-------|:-----------|
| $Y_{e,i,t}$ | Outcome for event $e$, supervisor district $i$ ($i \in \{1,\dots,11\}$), date $t$ |
| $\text{ModerateSmoke}_{e,t}$ | Indicator: $101 \le \text{AQI} \le 150$ (Unhealthy for Sensitive Groups) |
| $\text{SevereSmoke}_{e,t}$ | Indicator: $151 \le \text{AQI} \le 200$ (Unhealthy) |
| $\text{ExtremeSmoke}_{e,t}$ | Indicator: $\text{AQI} > 200$ (Very Unhealthy / Hazardous) |
| $\alpha_{e,i}$ | Event-by-Supervisor-District fixed effects |
| $\lambda_{\text{dow}(t)}$ | Day-of-week fixed effects (Monday–Sunday) |
| $\theta_{\text{my}(t)}$ | Month-year fixed effects (e.g., `my_2018-09`) |
| $\varepsilon_{e,i,t}$ | Error term, with standard errors clustered at the date level |

The reference category is clean air days ($\text{AQI} \le 100$). The coefficients $\beta_1$, $\beta_2$, and $\beta_3$ are interpreted as the difference in the expected outcome on moderate, severe, and extreme smoke days, respectively, relative to clean days, after absorbing event-district, day-of-week, and month-year fixed effects.

### 3.2 How Identification Works Within Event Windows

The identifying variation comes from **within-event, across-day changes in AQI bin assignment**. Each of the six event windows includes days with varying smoke intensity (clean, moderate, severe, extreme) interleaved within the pre-event, event, and post-event periods. Because the event-by-district fixed effects $\alpha_{e,i}$ absorb all time-invariant characteristics of a given district within a given event window, the smoke-bin coefficients are identified from the *temporal* variation in AQI bin assignment within each event-district combination.

To make this concrete: consider Supervisor District 3 (which covers the northeastern waterfront and downtown core) during the September 2020 Orange Sky event. Within this event window, District 3 experiences clean days (pre- and post-event), moderate smoke days, severe smoke days, and extreme smoke days. The coefficient $\beta_3$ (extreme smoke) is identified from the difference between District 3's outcomes on extreme-smoke days and District 3's outcomes on clean days *within the same event window*, after adjusting for day-of-week and month-year patterns. The event-by-district fixed effect absorbs any persistent baseline difference between District 3's average call volume during the Orange Sky window and other districts or other event windows.

This within-event identification strategy has an important implication: it does not require that all districts experience the same smoke exposure profile, nor does it assume that the "control" (clean-day) periods are drawn from a continuous time series. Each event window provides its own pre- and post-event clean-day observations that serve as the within-event reference.

### 3.3 The Role of Each Fixed Effect

**Event-by-Supervisor-District fixed effects ($\alpha_{e,i}$).** These are the most economically important controls in the specification. By interacting event indicators with district indicators, $\alpha_{e,i}$ absorbs any time-invariant characteristic of a particular district during a particular event window. This includes: persistent differences in baseline call volume across districts (e.g., the Tenderloin-adjacent District 6 always has higher call volume than the residential western districts), event-specific shifts in policing policy or deployment, and any other unobserved factors that are constant within a district-event combination. The cost is that these fixed effects consume a substantial number of degrees of freedom—with 6 events and 11 districts, there are 66 event-by-district dummies (one dropped as reference).

**Day-of-week fixed effects ($\lambda_{\text{dow}(t)}$).** CAD call volume exhibits strong weekly cyclical patterns: weekend days systematically differ from weekdays in total volume, call-type composition, and dispatch delays. The seven day-of-week dummies absorb this recurring weekly variation so that smoke-bin coefficients are not confounded by whether a smoke day happens to fall on a Saturday versus a Tuesday.

**Month-year fixed effects ($\theta_{\text{my}(t)}$).** These dummies absorb broader seasonal and macroeconomic trends that could otherwise be mistaken for smoke effects. For instance, call volumes in San Francisco exhibit seasonal patterns (tourism-driven summer increases, holiday-period declines) and trend changes across the 2017–2021 study period (COVID-era baseline shifts). Month-year dummies ensure that the smoke-bin coefficients are identified from deviations *within* a given calendar month, not from comparing, say, a September 2020 smoke day to a January 2018 clean day.

### 3.4 Rank Deficiency: Dropped Month-Year Dummies

The month-year fixed effects contain a subtle but important rank deficiency. Three month-year dummy variables are perfectly collinear with the event-by-district fixed effects and are automatically dropped by the OLS estimator:

| Dropped Dummy | Mechanism |
|:--------------|:----------|
| `my_2018-12` | December 2018 appears only in the Camp Fire (Event 3) post-window. Because no other event window contains December 2018 dates, the December 2018 dummy is a linear combination of the Event 3 district dummies. |
| `my_2020-11` | November 2020 appears only in the Re-burn Smoke (Event 5) post-window. |
| `my_2021-10` | October 2021 appears only in the Dixie/Caldor (Event 6) post-window. |

This collinearity is a **structural consequence of the event-window design**, not a coding error or data defect. Wildfire-smoke events are brief, time-localized phenomena; when a specific month-year combination appears within only a single event window, its effect cannot be separated from that event's district-level fixed effects. The OLS estimator handles this rank deficiency gracefully—statsmodels drops the perfectly collinear columns and estimates the remaining 13 month-year parameters without bias in the coefficients of interest ($\beta_1$, $\beta_2$, $\beta_3$). The dropped dummies affect only the intercept-parameterized month-year effects; the smoke-bin coefficients are unaffected because the rank deficiency is confined to columns that are orthogonal to the smoke-bin regressors.

### 3.5 Standard Error Clustering

Standard errors are clustered at the **date level**. This clustering choice reflects the structure of the error term: on any given date, the outcomes across the 11 supervisor districts are likely correlated because all districts share the same daily AQI exposure assignment (county-level) and are subject to city-wide shocks (weather, major events, city-wide policy changes). Date-level clustering allows an arbitrary within-date correlation structure across districts while treating different dates as independent. With 347 unique dates in the panel, the number of clusters is sufficient for reliable cluster-robust variance estimation in the full-sample specification.

Some specifications in the robustness suite (Section 4) use area-level clustering at the supervisor-district level (11 clusters). This is included as a sensitivity check because the prior air-pollution literature uses area-clustered standard errors. With only 11 clusters, area-clustered standard errors are wider (more conservative) for rare exposure bins, and inference should be interpreted with appropriate caution.

---

## 4. Data Redaction and Spatial Identification Limits

### 4.1 The DV Spatial Redaction as an Identifying Boundary

One of the original motivations for this panel design was to evaluate whether daily district-level regressions can detect changes in reported domestic violence (DV) calls under wildfire smoke exposure. The regression results for all DV-related outcomes—structured DV call counts, structured DV share, and broad domestic conflict counts—return coefficients of exactly $0.0$ with undefined (NaN) standard errors. This is not a null finding; it is an **identification boundary imposed by the data-generating process**.

The spatial redaction pipeline that causes this drop is diagrammed below:

![Domestic Violence Call Redaction Flow](../plots/dv_redaction_diagram.png)

San Francisco's public Socrata CAD database applies a municipal privacy filter that suppresses all spatial identifiers—supervisor district, police district, neighborhood label, and street coordinates—for calls classified under domestic violence, sexual assault, and child abuse. This suppression is a deliberate privacy protection: releasing the district or neighborhood of a DV call could, in combination with other publicly available information, allow the identification of individual victims.

The panel construction pipeline mapped each CAD record to a supervisor district using the spatial field present in the record. For DV calls, this field is empty or explicitly coded as `"UNKNOWN"`. Records mapped to `"UNKNOWN"` are excluded from the 1–11 supervisor-district panel because they lack the spatial identifier needed to assign a district-level observation. The consequence is that, for every district-day observation in the panel, the count of DV calls is exactly zero—not because no DV calls occurred, but because all DV calls were routed to the `"UNKNOWN"` category and excluded from the district-level aggregation.

This produces a data structure with zero within-panel variance on the DV outcomes. An OLS regression of a constant-zero outcome on any set of regressors will yield coefficient estimates of exactly zero with undefined standard errors (the residual variance is zero, so the variance-covariance matrix is singular). The DV coefficients are therefore **not substantively interpretable** as evidence for or against any relationship between smoke and DV reporting.

### 4.2 Implications for Future Work

This spatial redaction constraint is a structural feature of public-facing CAD data, not a limitation unique to San Francisco. Any spatial panel analysis using public CAD data will encounter this boundary for sensitive call types. Two paths forward exist: (1) city-wide aggregate time-series analysis, which preserves redacted calls because no spatial disaggregation is required, or (2) access to unredacted administrative datasets through formal data-sharing agreements with the originating agency.

---

## 5. Econometric Robustness and Specification Testing

### 5.1 Comparison with Two-Bin Literature Specifications

The prior air-pollution and policing literature uses a two-bin AQI specification: an indicator for Unhealthy for Sensitive Groups (USG, AQI 101–150) and an indicator for Unhealthy or Higher (AQI $\ge$ 151). Our primary specification uses three bins (moderate 101–150, severe 151–200, extreme $>$200) to test whether pooling all AQI $\ge$ 151 days into a single bin obscures heterogeneity between severe and extreme smoke conditions.

To isolate whether the bin definition, the clustering strategy, the missing-AQI treatment, or the addition of weather controls drives any divergence from prior findings, eight model variants were estimated:

| Model | Bins | SE Clustering | Missing AQI | Observations |
|:------|:-----|:--------------|:------------|:-------------|
| Model A date | Three-bin | Date | Zero-filled | 4,587 |
| Model A area | Three-bin | Supervisor district | Zero-filled | 4,587 |
| Model B date | Two-bin | Date | Excluded | 3,641 |
| Model B area | Two-bin | Supervisor district | Excluded | 3,641 |
| Model B2 date | Two-bin | Date | Zero-filled | 4,587 |
| Model B2 area | Two-bin | Supervisor district | Zero-filled | 4,587 |
| Model C date | Two-bin + weather | Date | Excluded | 3,641 |
| Model C area | Two-bin + weather | Supervisor district | Excluded | 3,641 |

All models use the same fixed-effects structure ($\alpha_{e,i}$, $\lambda_{\text{dow}(t)}$, $\theta_{\text{my}(t)}$).

The robustness comparison matrix across these specifications and sensitivity models is visualised below:

![Robustness Matrix Total Calls](../plots/robustness_matrix_total_calls.png)

### 5.2 Sandwich Covariance Estimator Instability in Model B

Model B—which uses the two-bin threshold definition with strict missing-AQI exclusion—produces cluster-robust standard errors on the order of $10^4$ to $10^6$, rendering p-values and confidence intervals numerically unusable. This instability has a specific econometric cause rooted in the structure of the cluster-robust sandwich estimator.

The cluster-robust variance estimator takes the form:

$$
\hat{V}_{\text{cluster}} = (X'X)^{-1} \left( \sum_{c=1}^{C} X_c' \hat{u}_c \hat{u}_c' X_c \right) (X'X)^{-1}
$$

where $c$ indexes clusters (dates), $X_c$ is the regressor matrix for cluster $c$, and $\hat{u}_c$ is the vector of residuals for cluster $c$. For this estimator to be well-behaved, each cluster must contribute sufficient within-cluster variation to identify the covariance contribution $X_c' \hat{u}_c \hat{u}_c' X_c$. When a cluster contains only a small number of observations relative to the number of parameters, this matrix approaches singularity, and the sandwich estimator produces inflated or undefined standard errors.

Model B excludes 946 pre/post-window rows (~21% of the panel) by dropping any date with missing AQI data. Missing AQI days cluster heavily in the pre- and post-window edges of events—precisely the periods that provide clean-day reference observations within each event-district combination. By removing these date-clusters, Model B reduces the effective within-cluster degrees of freedom below the threshold needed for the sandwich estimator to produce stable standard errors. The event-by-district fixed effects, which already consume 65 degrees of freedom, leave little residual within-cluster variation on the remaining dates.

**Model B2 resolves this instability** by retaining the two-bin threshold definition while keeping the full 4,587-observation sample (zero-filling missing AQI, identical to Model A's treatment). Model B2 produces well-behaved cluster-robust standard errors and isolates the effect of changing the bin definition (three-bin → two-bin) from the effect of changing the sample composition. The point estimate for Unhealthy+ in Model B2 is $\beta = -7.73$ (SE = 2.79, $p = 0.006$, date-clustered), which is directionally and statistically consistent with the three-bin severe ($-7.36$) and extreme ($-9.36$) estimates. This confirms that the bin definition is not the driver of the SF-specific findings.

Model B's point estimates (USG: $+1.99$, Unhealthy+: $-9.76$) remain directionally informative—the sign and approximate magnitude are consistent with Model B2 and Model A—but Model B's standard errors should not be used for hypothesis testing.

### 5.3 Sensitivity to Clustering Strategy

Switching from date-level to area-level (supervisor district) clustering in Model A produces the expected pattern: standard errors for the moderate and severe bins change modestly (moderate SE: 2.67 → 2.80; severe SE: 3.01 → 2.96), while the extreme-bin standard error rises more substantially (3.38 → 4.25, p-value: 0.006 → 0.052). This is consistent with the statistical properties of area clustering with a small number of clusters: with only 11 supervisor districts, between-district variation receives heavier weight, and the rarest exposure bin (only 44 extreme-smoke district-days across the full panel) becomes marginally significant.

In Model B2 (two-bin, full sample), Unhealthy+ remains statistically significant at the 5% level under both clustering strategies: date-clustered $p = 0.006$, area-clustered $p = 0.030$. The wider area-clustered standard errors reflect the reduced effective sample size with only 11 clusters, but the qualitative conclusion—that AQI $\ge$ 151 days are associated with lower reported call volume—is preserved.

### 5.4 COVID-Era Sensitivity and Leave-One-Out Analysis

Three of the six events (September 2020, October 2020, August–September 2021) occurred during the COVID-19 pandemic, raising the concern that pandemic-era mobility shifts and policing changes confound the smoke coefficients. A suite of sensitivity checks—excluding all 2020 observations, excluding only September–October 2020 events, restricting to pre-COVID 2017–2018 events, and leave-one-out (LOO) exclusion of each event individually—confirms that the negative association between extreme smoke and total calls is not driven solely by any single event or by the COVID-era observations. The extreme-smoke coefficient remains negative and statistically distinguishable from zero in the non-2020 ($\beta = -12.10$, $p = 0.011$) and pre-COVID ($\beta = -11.92$, $p = 0.009$) specifications. The full set of sensitivity results is reported in [03_historical_aqi_panel_and_robustness.md](03_historical_aqi_panel_and_robustness.md), Section 12.

### 5.5 Weather Controls

Model C (two-bin specification with weather controls—temperature, precipitation, and wind speed) was successfully estimated. The NOAA daily summaries for the SFO Airport station (USW00023234) were parsed and merged into the panel across the entire 2017–2021 event span. In Model C, the Unhealthy+ coefficient remains negative and statistically significant at the 5% level under date clustering ($\beta = −5.94$, SE = 2.61, $p = 0.0238$) and marginally significant under area clustering ($\beta = −5.94$, SE = 2.69, $p = 0.0521$). This indicates that the negative CAD call volume pattern remains visible after controlling for daily meteorological factors. Details are documented in the specification manifest (`smoke_aqi_robustness_spec_manifest.json`).

---

## 6. Reproducibility

The full analysis is reproducible through two pathways, described in detail in the [data README](../data/README.md):

1. **Processed-panel reproduction (recommended).** The packaged `data/processed/district_day_exposure_panel.csv` contains all 4,587 observations with pre-computed AQI bins, outcome counts, timing metrics, and fixed-effect identifiers. Running `src/run_smoke_aqi_panel_regression.py` reproduces every coefficient table, model summary, and diagnostic plot in [03_historical_aqi_panel_and_robustness.md](03_historical_aqi_panel_and_robustness.md). The companion Jupyter notebook (`notebooks/reviewer_reproduce_and_explore.ipynb`) provides an interactive walk-through of panel inspection, regression estimation, robustness comparison, visualization, and a full reconstructed Workload Index v3 derivation and sensitivity analysis.

2. **Raw-cache rebuild.** Running `src/download_raw_data.py` downloads and caches the source DataSF Socrata CAD JSON and EPA daily AQI archives locally. Then running `src/build_historical_exposure_bins.py` rebuilds the panel from scratch, after which the regression script regenerates all outputs.

---

*This report uses only Obsidian-safe math delimiters (`$...$` and `$$...$$`). It contains no raw CAD call notes, no API keys, and no spatial identifiers for sensitive calls. All language is descriptive and non-causal, consistent with the project's methodological guardrails.*
