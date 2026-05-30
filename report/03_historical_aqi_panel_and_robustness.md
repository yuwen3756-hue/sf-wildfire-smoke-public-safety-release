# SF Wildfire Smoke and Public Safety Production: AQI Threshold Panel Analysis

**Package:** `sf_wildfire_smoke_public_safety_aqi`
**Date:** 2026-05-28
**Source Experiment:** `sf_2017-01-01_2024-12-31_smoke-dv-validity-v2`

**Interactive Reproduction Notebook:** [`notebooks/reviewer_reproduce_and_explore.ipynb`](../notebooks/reviewer_reproduce_and_explore.ipynb) — Section 8: Historical Panel Regression Demo | Section 9: Robustness Checks

---

> **Read this first:** This report presents the historical AQI panel regression results. The full-CAD classification framework, the v0.2-to-v0.3 text-availability correction, and the composite workload index analysis are documented in the [Full CAD Report](01_full_cad_classification_and_workload_report.md). The panel design, fixed-effects specification, rank-deficiency diagnostics, and standard-error clustering architecture are detailed in the [Methods and Reproduction Guide](02_methods_and_reproduction_guide.md). This historical panel should be read as a triangulating evidence layer that complements, but does not replace, the Orange Sky micro-dynamics analysis.

## 1. Executive Summary

This report presents the findings of a daily supervisor-district panel regression analysis pooled across six historical San Francisco wildfire-smoke events (2017–2021). The analysis separates moderate air quality index (AQI) levels from severe and extreme smoke days ($\text{AQI} \ge 151$).

The corrected daily panel regressions reveal that severe and extreme wildfire smoke is associated with:

1. **Lower reported CAD call volume**: A drop of **-7.36** calls ($p = 0.0148$) on severe days and **-9.36** calls ($p = 0.0060$) on extreme days.
2. **Shorter dispatch and closure delays**: Median received-to-dispatch delays fall by **-1.24** minutes ($p = 0.0163$) on severe days and **-1.98** minutes ($p = 0.0001$) on extreme days.
3. **Higher relative on-view rates**: The officer-initiated call rate increases by **+2.60%** ($p = 0.0327$) on severe days and **+4.16%** ($p = 0.0125$) on extreme days.

Substantively, these patterns suggest that severe smoke events reduce overall civilian mobility and public call demand. This reduction in incoming call pressure eases dispatcher congestion (speeding up dispatch and close durations) and increases officer proactivity/on-view shares as a proportion of total calls. Rather than a "police workload surge" under air pollution, the public SF CAD panel describes a **shift in public-safety production under severe environmental constraints**.

Finally, this report documents a critical data limitation: all domestic violence (DV) outcomes are exactly `0.0` in the panel regressions due to spatial redaction of sensitive calls in the public CAD database, confirming that this public district-day panel is unsuitable for spatial DV inference.

---

## 2. Model Specification

The regression model is estimated as a daily supervisor-district panel regression across 11 numbered Supervisor Districts and 6 historical wildfire-smoke events (covering 2017–2021), utilizing 4,587 supervisor-district/day observations.

### AQI Exposure Bin Distribution

The distribution of the 4,587 district-days across exposure categories is shown below:

![Panel AQI Bin Distribution](../plots/panel_aqi_bin_distribution.png)

### Wildfire Smoke Exposure Timeline and AQI Severity Bins

The daily AQI bin assignments for each of the six wildfire smoke events are plotted below across the timeline relative to the event start:

![Event AQI Timeline Heatmap](../plots/event_aqi_timeline_heatmap.png)

$$
Y_{e,i,t} = \beta_{1} \cdot \text{ModerateSmoke}_{e,t} + \beta_{2} \cdot \text{SevereSmoke}_{e,t} + \beta_{3} \cdot \text{ExtremeSmoke}_{e,t} + \alpha_{e,i} + \lambda_{\text{dow}(t)} + \theta_{\text{my}(t)} + \varepsilon_{e,i,t}
$$

Where:

- $Y_{e,i,t}$ represents the CAD safety-production or operational outcome for event $e$ in supervisor district $i$ (1 to 11) on date $t$.
- $\text{ModerateSmoke}_{e,t}$ is a dummy variable indicating moderate smoke exposure ($101 \le \text{AQI} \le 150$).
- $\text{SevereSmoke}_{e,t}$ is a dummy variable indicating severe smoke exposure ($151 \le \text{AQI} \le 200$).
- $\text{ExtremeSmoke}_{e,t}$ is a dummy variable indicating extreme smoke exposure ($\text{AQI} > 200$).
- $\alpha_{e,i}$ represents **Event-by-Supervisor-District Fixed Effects** ($\text{Event} \times \text{Supervisor-District}$ dummies) to control for time-invariant local characteristics within each event window.
- $\lambda_{\text{dow}(t)}$ represents **Day-of-Week Fixed Effects** to control for weekly cyclical patterns.
- $\theta_{\text{my}(t)}$ represents **Month-Year Fixed Effects** to control for seasonal and macroeconomic time trends.
- $\varepsilon_{e,i,t}$ is the error term, with standard errors clustered at the **date level** to account for spatial correlation across districts on the same day.

The reference category is **Clean/Moderate days** ($\text{AQI} \le 100$). Weather controls are omitted from the primary specification by design and added in Model C as a robustness check. County-level AQI is assumed uniform across all supervisor districts on a given day.

### Terminology Distinction

> [!NOTE]
> This analysis uses a **supervisor-district/day panel** based on the 11 numbered San Francisco Supervisor Districts. This must be clearly distinguished from the **police-district/hour panel** (based on 10 named Police Districts like Mission, Tenderloin, etc.) used in the Orange Sky micro-dynamics panel. Numbered supervisor districts are used here because they are consistently populated in public CAD data across all historical smoke events from 2017 to 2021.

### Collinearity and Rank Deficiency

Because wildfire smoke events are short, time-localized windows, OLS estimation encounters rank deficiency and drops three month-year fixed effect dummies (`my_2018-12`, `my_2020-11`, `my_2021-10`):

- For the November 2018 Camp Fire (Event 3), the post-window extends into December 2018. December 2018 appears only within this single event window.
- Similarly, November 2020 (post-window for October 2020 Re-burn) and October 2021 (post-window for Dixie/Caldor) only appear within a single event window.
- Consequently, these month-year dummy variables are perfectly collinear with the Event-by-Supervisor-District fixed effects for those events and are mathematically dropped by OLS. Statsmodels successfully handles this rank deficiency and estimates the remaining 13 month-year fixed effects correctly. This collinearity is expected mathematical behavior and does not bias the estimated coefficients of interest.

---

## 3. Regression Results

### Primary Safety-Production Outcomes

The table below summarizes the regression coefficients and statistical significance for the primary CAD safety-production outcomes:

| Outcome Variable                 | Smoke Exposure Bin                      | Coefficient | Std. Error | t-stat | p-value | 95% Confidence Interval |        Significant?         |
| :------------------------------- | :-------------------------------------- | :---------: | :--------: | :----: | :-----: | :---------------------: | :-------------------------: |
| **Total CAD Calls**              | Moderate ($101 \le \text{AQI} \le 150$) |   1.7342    |   2.6722   | 0.649  | 0.5168  |    $[-3.522, 6.990]$    |             No              |
|                                  | Severe ($\text{AQI} \ge 151$)           |   -7.3629   |   3.0073   | -2.448 | 0.0148  |   $[-13.278, -1.448]$   |    **Yes ($p < 0.05$)**     |
|                                  | Extreme ($\text{AQI} > 200$)            |   -9.3558   |   3.3810   | -2.767 | 0.0060  |   $[-16.006, -2.706]$   |    **Yes ($p < 0.01$)**     |
| **Median Rec'd-to-Dispatch**     | Moderate                                |   -0.4208   |   0.3660   | -1.150 | 0.2510  |    $[-1.141, 0.299]$    |             No              |
| *(Minutes)*                      | Severe                                  |   -1.2383   |   0.5130   | -2.414 | 0.0163  |   $[-2.247, -0.229]$    |    **Yes ($p < 0.05$)**     |
|                                  | Extreme                                 |   -1.9755   |   0.4915   | -4.020 | 0.0001  |   $[-2.942, -1.009]$    |    **Yes ($p < 0.01$)**     |
| **Winsorized Rec'd-to-Dispatch** | Moderate                                |   -1.5686   |   2.1836   | -0.718 | 0.4730  |    $[-5.863, 2.726]$    |             No              |
| *(Minutes, 5% Trim)*             | Severe                                  |   -3.1935   |   2.5321   | -1.261 | 0.2081  |    $[-8.174, 1.787]$    |             No              |
|                                  | Extreme                                 |   -7.8520   |   3.3448   | -2.348 | 0.0195  |   $[-14.431, -1.273]$   |    **Yes ($p < 0.05$)**     |
| **On-View Flag Rate**            | Moderate                                |   -0.0049   |   0.0091   | -0.542 | 0.5883  |    $[-0.023, 0.013]$    |             No              |
| *(Officer-Initiated Share)*      | Severe                                  |   0.0260    |   0.0121   | 2.145  | 0.0327  |    $[0.002, 0.050]$     |    **Yes ($p < 0.05$)**     |
|                                  | Extreme                                 |   0.0416    |   0.0166   | 2.510  | 0.0125  |    $[0.009, 0.074]$     |    **Yes ($p < 0.05$)**     |
| **Median Rec'd-to-Close**        | Moderate                                |   -0.5429   |   1.1352   | -0.478 | 0.6328  |    $[-2.776, 1.690]$    |             No              |
| *(Minutes)*                      | Severe                                  |   -1.0738   |   1.2878   | -0.834 | 0.4050  |    $[-3.607, 1.459]$    |             No              |
|                                  | Extreme                                 |   -3.8216   |   1.4668   | -2.606 | 0.0096  |   $[-6.706, -0.937]$    |    **Yes ($p < 0.01$)**     |
| **Winsorized Rec'd-to-Close**    | Moderate                                |   1.5373    |   3.5867   | 0.429  | 0.6685  |    $[-5.517, 8.592]$    |             No              |
| *(Minutes, 5% Trim)*             | Severe                                  |   -3.8385   |   2.9541   | -1.300 | 0.1947  |    $[-9.649, 1.972]$    |             No              |
|                                  | Extreme                                 |   -8.7206   |   4.7582   | -1.833 | 0.0677  |   $[-18.079, 0.638]$    | Marginally Sig ($p < 0.10$) |
| **High-Discretion Calls**        | Moderate                                |   0.4596    |   1.0799   | 0.426  | 0.6707  |    $[-1.664, 2.584]$    |             No              |
| *(Daily Volume)*                 | Severe                                  |   -1.0893   |   0.8118   | -1.342 | 0.1806  |    $[-2.686, 0.508]$    |             No              |
|                                  | Extreme                                 |   -1.3977   |   0.7965   | -1.755 | 0.0802  |    $[-2.964, 0.169]$    |             No              |
| **High-Discretion Share**        | Moderate                                |   0.0004    |   0.0057   | 0.079  | 0.9372  |    $[-0.011, 0.012]$    |             No              |
|                                  | Severe                                  |   0.0004    |   0.0039   | 0.100  | 0.9206  |    $[-0.007, 0.008]$    |             No              |
|                                  | Extreme                                 |   -0.0024   |   0.0067   | -0.358 | 0.7209  |    $[-0.016, 0.011]$    |             No              |
| **Unclassifiable Calls**         | Moderate                                |   1.3033    |   2.3217   | 0.561  | 0.5749  |    $[-3.263, 5.870]$    |             No              |
|                                  | Severe                                  |   -4.4589   |   2.4384   | -1.829 | 0.0683  |    $[-9.255, 0.337]$    | Marginally Sig ($p < 0.10$) |
|                                  | Extreme                                 |   -7.7463   |   2.5003   | -3.098 | 0.0021  |   $[-12.664, -2.829]$   |    **Yes ($p < 0.01$)**     |
| **Unclassifiable Share**         | Moderate                                |   0.0047    |   0.0072   | 0.661  | 0.5089  |    $[-0.009, 0.019]$    |             No              |
|                                  | Severe                                  |   0.0016    |   0.0067   | 0.232  | 0.8165  |    $[-0.012, 0.015]$    |             No              |
|                                  | Extreme                                 |   -0.0160   |   0.0053   | -3.023 | 0.0027  |   $[-0.026, -0.006]$    |    **Yes ($p < 0.01$)**     |

---

## 4. Visualizations

### Headline Call Volume Impact

The plot below shows the clean headline coefficient plot for total daily calls, capturing the impact of moderate, severe, and extreme smoke days along with 95% confidence intervals:

![Headline Call Volume Impact](../plots/key_total_calls_coefficient.png)

### Primary Safety-Production Outcomes

The plot below illustrates the primary outcomes including overall call volumes, officer-initiated shares (on-view rates), and dispatcher delays.

![Primary Safety-Production Outcomes](../plots/smoke_aqi_regression_primary.png)

### Key Outcome Summary Overview

The plot below summarizes key outcomes, including total calls, high-discretion calls, on-view calls, and selected negative controls (traffic, assaults).

![Key Outcome Summary Overview](../plots/smoke_aqi_regression_overview.png)

---

## 5. Substantive Interpretation

### Decomposing the Workload Response

A key puzzle from early iterations of the SF CAD panel was that pooling all smoke days ($AQI > 100$) resulted in a weak, statistically noisy workload signal. Re-aggregating the panel to isolate moderate, severe, and extreme smoke days clarifies this relationship.

The negative coefficients on `is_severe_smoke` and `is_extreme_smoke` for **Total CAD Calls** show that civilian call demand drops on heavy smoke days. In particular, extreme smoke days are associated with **-9.36** fewer reported calls per district-day. Because average daily calls per district hover around 70–90, this represents a **10% to 13% contraction in overall emergency service demand** under extreme conditions.

### Dispatcher Congestion Eases

This reduction in call demand is directly mirrored in the speed of public-safety delivery. As the dispatcher queue pressure shrinks:

- **Median Received-to-Dispatch Delays** contract by **-1.24** minutes on severe days and **-1.98** minutes on extreme days.
- **Winsorized Dispatch Delays** show a much larger drop of **-7.85** minutes on extreme days, indicating that the extreme right-tail of dispatcher wait times is heavily truncated.
- **Median Received-to-Close Durations** fall by **-3.82** minutes on extreme days, indicating that officers resolve calls and clear the queue faster.

Shorter delay times here reflect a reduction in queue congestion, not necessarily changes in police operational efficiency. With fewer calls entering the system, dispatchers can process and route the remaining queue faster.

### Proactive Capacity Shifting

As incoming dispatch call volume drops, officer discretion and proactivity expand. The **On-View Flag Rate** (the share of calls initiated directly by officers on patrol) rises by **+2.60%** on severe days and **+4.16%** on extreme days.

Importantly, the regression for **On-View Calls** (raw count) shows no significant change (coefficient of `+0.88` on extreme days, $p = 0.75$). This indicates that the increase in the on-view rate is a **compositional denominator effect**: because public dispatch calls drop so sharply, officer-initiated proactive patrols represent a larger share of the total observed CAD records. Officers are not necessarily performing more raw patrols, but their proactive work constitutes a larger portion of the active database.

### Urban Context of San Francisco

These findings describe an interesting pattern for San Francisco's specific urban characteristics:

- San Francisco is a dense, transit-oriented city. Severe and extreme smoke events (such as the September 2020 Orange Sky and November 2018 Camp Fire) significantly suppress outdoor foot traffic, retail activity, and vehicular mobility.
- Reduced public mobility directly limits the opportunity structure for street-level disputes, traffic incidents, property crimes, and noise nuisances, thereby shrinking reported CAD volume.
- Consequently, rather than finding a surge in emergency response workload, the public SF CAD panel shows that severe pollution shifts the system toward lower demand and faster processing.

---

## 6. The Domestic Violence (DV) Redaction Limitation

A key objective of the validity pack was to evaluate whether daily district-level panel regressions can capture changes in reported domestic violence (DV) calls. The regression outcomes for the appendix variables (structured DV calls, structured share, and broad domestic conflict) yielded coefficients of exactly `0.0` with undefined standard errors.

The logical flow of this spatial redaction is diagrammed below:

![Domestic Violence Call Redaction Flow](../plots/dv_redaction_diagram.png)

> [!CAUTION]
> **Methodological Conclusion:**
> District-level DV coefficients are not substantively interpretable because public Socrata CAD suppresses spatial identifiers for sensitive calls; zeros reflect panel construction under privacy suppression, not zero reported DV activity.
>
> 1. To protect victim safety and privacy, the City of San Francisco suppresses all spatial identifiers—including supervisor district, police district, neighborhood, and street coordinates—for calls classified under domestic violence, sexual assault, and child abuse.
> 2. Because these sensitive calls have missing spatial fields, the panel builder maps their district to `"UNKNOWN"`.
> 3. Consequently, these records drop out of the 11 supervisor-district panel. The district-level daily counts are exactly zero for every single district-day observation, resulting in zero variance and null regression outputs.
>
> Future DV analyses must rely on city-wide aggregates (which preserve redacted calls) or secure, unredacted administrative datasets.

---

## 7. Methodological Limitations

When presenting these findings, several caveats must be considered:

1. **County-Level AQI Coarseness**: Daily AQI is measured at the county level and assumed uniform across the city. This ignores local micro-climatic variations in smoke density (e.g., coastal fog blocking smoke in western districts while the eastern bay-facing districts experience severe concentrations).
2. **COVID-Era Confounders**: Several of the major smoke events (September 2020, October 2020, August–September 2021) occurred during the COVID-19 pandemic. Pandemic-era shifts in baseline mobility, policing practices, and emergency response protocols may confound the estimated smoke coefficients.
3. **Help-Seeking and Reporting Thresholds**: The drop in reported calls may reflect changes in civilian reporting behavior rather than a true drop in incidents. Under severe smoke, citizens may be less likely to call for minor disputes, property issues, or nuisances, raising the threshold for what gets reported.
4. **Negative Control Sensitivity**: While major negative control categories like theft and noise nuisance drop as expected, traffic/vehicle calls show a positive coefficient of `+2.66` ($p = 0.0181$) on extreme smoke days. This likely reflects smoke-induced visibility hazards or vehicle issues, which should be discussed as a distinct operational channel.
5. **Single-City Design**: This analysis describes patterns observed in San Francisco's public CAD data. The findings may not generalize to cities with different density, transit patterns, call-for-service documentation practices, or spatial redaction policies.

---

## 8. AQI Threshold Robustness Check

### Why This Check Was Needed

Prior air-pollution and policing research specifies a two-bin fixed-effects model:

$$
Y_{it} = \beta_1 \text{UnhealthyForSensitiveGroups}_{it} + \beta_2 \text{UnhealthyOrHigher}_{it} + X'_{it}\gamma + \alpha_i + \delta_t + \epsilon_{it}
$$

Key specification differences from our primary model:

| Dimension | Our Primary Model | Prior Two-Bin Literature |
|:----------|:------------------|:-------------------------|
| Pollution bins | Three bins: Moderate (101–150), Severe (151–200), Extreme (>200) | Two bins: USG (101–150), Unhealthy+ (≥151) |
| Standard error clustering | Date level | Area level |
| Weather controls | None | Temperature, precipitation, wind speed |
| Missing AQI handling | Filled as 0 (treated as clean) | Excluded (stricter) |

The robustness check estimates side-by-side models to isolate whether our specification choices—rather than differences in the underlying data—drive any divergence from prior literature.

### What Was Estimated

Six model variants were estimated on the pooled events panel (4,587 supervisor-district/day observations, 6 events):

| Model ID      | Pollution Bins                                    | SE Clustering       | Missing AQI     | N (obs) |
| :------------ | :------------------------------------------------ | :------------------ | :-------------- | :------ |
| model_a_date  | Three-bin (moderate, severe, extreme)             | Date                | Filled as clean | 4,587   |
| model_a_area  | Three-bin (moderate, severe, extreme)             | Supervisor district | Filled as clean | 4,587   |
| model_b_date  | Two-bin AQI threshold (USG, Unhealthy+)           | Date                | Excluded        | 3,641   |
| model_b_area  | Two-bin AQI threshold (USG, Unhealthy+)           | Supervisor district | Excluded        | 3,641   |
| model_b2_date | Two-bin AQI threshold (USG, Unhealthy+)           | Date                | Filled as clean | 4,587   |
| model_b2_area | Two-bin AQI threshold (USG, Unhealthy+)           | Supervisor district | Filled as clean | 4,587   |
| model_c_date  | Two-bin AQI threshold (USG, Unhealthy+) + Weather | Date                | Excluded        | 3,641   |
| model_c_area  | Two-bin AQI threshold (USG, Unhealthy+) + Weather | Supervisor district | Excluded        | 3,641   |

**Model C (two-bin + weather controls) was successfully estimated.** The NOAA weather cache has been populated for the full 2017–2021 panel from SFO Airport station (USW00023234), covering temperature, precipitation, and wind speed. The specification details are documented in `smoke_aqi_robustness_spec_manifest.json`.

All models use the same fixed effects: event-by-supervisor-district ($\alpha_{e,i}$), day-of-week ($\lambda_{\text{dow}(t)}$), and month-year ($\theta_{\text{my}(t)}$).

**Model B2** was added to isolate the "AQI bin definition" difference from the "missing-AQI exclusion" choice. Model B2 uses the two-bin thresholds but keeps the full panel by zero-filling missing AQI (same sample treatment as Model A). This avoids the numerical instability that plagues Model B's cluster-robust covariance estimation.

### Key Results

#### Total CAD Calls

| Model             | Exposure Bin       | Coefficient | Std. Error | p-value |      Significant?       |
| :---------------- | :----------------- | :---------: | :--------: | :-----: | :---------------------: |
| **Model A Date**  | Moderate (101–150) |   1.7342    |   2.6722   | 0.5168  |           No            |
|                   | Severe (151–200)   |   −7.3629   |   3.0073   | 0.0148  |  **Yes ($p < 0.05$)**   |
|                   | Extreme (>200)     |   −9.3558   |   3.3810   | 0.0060  |  **Yes ($p < 0.01$)**   |
| **Model A Area**  | Moderate (101–150) |   1.7342    |   2.7992   | 0.5494  |           No            |
|                   | Severe (151–200)   |   −7.3629   |   2.9601   | 0.0321  |  **Yes ($p < 0.05$)**   |
|                   | Extreme (>200)     |   −9.3558   |   4.2453   | 0.0521  | Marginally ($p < 0.10$) |
| **Model B Date**  | USG (101–150)      |   1.9932    |     —      |    —    |      SEs unstable       |
|                   | Unhealthy+ (≥151)  |   −9.7641   |     —      |    —    |      SEs unstable       |
| **Model B Area**  | USG (101–150)      |   1.9932    |     —      |    —    |      SEs unstable       |
|                   | Unhealthy+ (≥151)  |   −9.7641   |     —      |    —    |      SEs unstable       |
| **Model B2 Date** | USG (101–150)      |   1.7526    |   2.6797   | 0.5135  |           No            |
|                   | Unhealthy+ (≥151)  |   −7.7310   |   2.7871   | 0.0058  |  **Yes ($p < 0.01$)**   |
| **Model B2 Area** | USG (101–150)      |   1.7526    |   2.7864   | 0.5435  |           No            |
|                   | Unhealthy+ (≥151)  |   −7.7310   |   3.0574   | 0.0299  |  **Yes ($p < 0.05$)**   |
| **Model C Date**  | USG (101–150)      |   −2.8540   |   2.6793   | 0.2878  |           No            |
|                   | Unhealthy+ (≥151)  |   −5.9398   |   2.6126   | 0.0238  |  **Yes ($p < 0.05$)**   |
| **Model C Area**  | USG (101–150)      |   −2.8540   |   2.9519   | 0.3564  |           No            |
|                   | Unhealthy+ (≥151)  |   −5.9398   |   2.6945   | 0.0521  | Marginally ($p < 0.10$) |

> [!WARNING]
> **Model B cluster-robust standard errors are numerically unstable** (SEs on the order of $10^4$ to $10^6$). This occurs because the stricter missing-AQI exclusion (dropping 946 pre/post-window rows, ~21% of the panel) interacts with the event-by-supervisor-district fixed effects to produce near-singular within-cluster covariance. Model B **point estimates** (USG: +1.99, Unhealthy+: −9.76) remain directionally informative, but **p-values and confidence intervals from Model B should not be used**.
>
> **Model B2 resolves this issue.** By using the two-bin threshold definition while keeping the full Model A sample (zero-filling missing AQI), Model B2 produces well-behaved cluster-robust SEs: $\text{Unhealthy+} = −7.73$, SE = 2.79, $p = 0.006$ (date-clustered). This isolates the effect of the bin definition change (three-bin → two-bin) from the sample-change confound. The point estimate changes from −9.76 (Model B) to −7.73 (Model B2) because Model B excludes 946 pre/post-window district-days, modestly shifting the composition of reference-category observations relative to Model B2/Model A.

#### Switching from Date to Area Clustering (Model A)

Area-clustered (supervisor district level) standard errors for the three-bin model:
- Moderate smoke SE: 2.67 → 2.80 (modest increase)
- Severe smoke SE: 3.01 → 2.96 (slight decrease; still significant at $p < 0.05$)
- Extreme smoke SE: 3.38 → 4.25 (larger increase; p-value rises from 0.006 to 0.052)

The area-clustered specification preserves significance for severe smoke but renders extreme smoke marginally significant. This is expected: with only 11 supervisor district clusters, area-clustered SEs place heavier weight on between-district variation and produce wider confidence intervals for the rarest exposure bin (only 44 extreme-smoke district-days).

#### On-View Rate and Timing Outcomes

The three-bin Model A (both date- and area-clustered) continues to show:
- **On-view rate**: positive and significant on severe days (date: +2.60%, $p = 0.0327$; area: +2.60%, $p = 0.0402$)
- **Median rec'd-to-dispatch**: shorter by −1.24 minutes on severe days (date: $p = 0.0163$; area: $p = 0.0190$)
- **Median rec'd-to-close**: shorter by −3.82 minutes on extreme days (date: $p = 0.0096$; area: $p = 0.0416$)

The interpretation is unchanged: smoke events are associated with lower call volume, shorter dispatch/closure times, and higher on-view rates.

### Interpretation

1. **Does the two-bin specification change the substantive interpretation?** No, and Model B2 provides the cleanest test. Switching from three bins (moderate 101–150, severe 151–200, extreme >200) to two bins (USG 101–150, Unhealthy+ ≥151) and zero-filling missing AQI produces an $\text{Unhealthy+}$ coefficient of −7.73 calls per district-day ($p = 0.006$, date-clustered; $p = 0.030$, area-clustered). This is directionally consistent with the three-bin severe (−7.36) and extreme (−9.36). The **bin definition is not the driver of the SF-specific findings**. Even under the two-bin threshold grouping, SF public CAD point estimates continue to show lower reported call volume on $\text{AQI} \ge 151$ days.

2. **Do area-clustered SEs change significance?** Partially. In Model B2 (two-bin, full sample), $\text{Unhealthy+}$ remains significant under both clustering strategies: date SE = 2.79 ($p = 0.006$), area SE = 3.06 ($p = 0.030$). With only 11 supervisor district clusters, the SE modestly rises from 2.79 to 3.06, and the p-value rises from 0.006 to 0.030, but the coefficient remains statistically significant at the 5% level. In Model A (three-bin), area clustering also preserves significance for severe smoke but reduces precision for extreme smoke (only 44 district-days in that bin).

3. **Why does the SF panel differ from prior pollution-policing evidence?**
   - **Point estimates still point downward for total calls**, whereas prior literature finds increased public-safety demand under pollution. The SF wildfire-smoke context differs from broader pollution variation (AQI variation across many US cities over multiple years).
   - Public CAD captures **reported calls**, not all officer activity. Prior work uses police staffing and stop data, which are production-side measures not available in our public CAD.
   - Severe smoke may **suppress mobility and public reporting** in a dense urban environment (San Francisco), reducing the pool of reportable incidents.
   - County-level AQI is spatially coarse; supervisor-district exposure assignment assumes uniform county-wide AQI.
   - COVID-era confounders (2020–2021 events) cannot be separated from smoke effects in this design.

4. **Weather controls**: Model C was successfully estimated using SFO weather controls (temperature, precipitation, and wind speed) covering the full 2017–2021 panel. Under Model C (two-bin + weather), the Unhealthy+ coefficient remains negative and statistically significant at the 5% level under date clustering ($\beta = −5.94$, SE = 2.61, $p = 0.0238$) and marginally significant under area clustering ($\beta = −5.94$, SE = 2.69, $p = 0.0521$). This shows that the negative CAD call volume pattern remains visible after controlling for daily meteorological factors.

5. **DV appendix outcomes**: District-level DV coefficients are not substantively interpretable because public Socrata CAD suppresses spatial identifiers for sensitive calls; zeros reflect panel construction under privacy suppression, not zero reported DV activity.

---

## 9. Reproducibility

All regression results, coefficients, model summaries, and diagnostic plots are reproducible from the packaged processed panel CSV. See `data/README.md` for the two supported reproducibility pathways (processed-panel reproduction and raw-cache rebuild).

### Robustness Outputs

All robustness outputs are saved to:

```text
outputs/
  smoke_aqi_robustness_coefficients.csv       (estimates across 8 models)
  smoke_aqi_robustness_model_summary.csv      (8 model diagnostics)
  smoke_aqi_robustness_exposure_counts.csv    (6 event exposure counts)
  smoke_aqi_robustness_spec_manifest.json     (full spec documentation)
  regression_coefficients.csv              (primary 3-bin estimates)
  regression_coefficients_primary.csv      (primary outcomes)
  regression_coefficients_appendix.csv     (DV appendix)
  regression_panel_metadata.json           (run summary)

plots/
  smoke_aqi_regression_primary.png            (primary outcomes, 3-bin)
  smoke_aqi_regression_overview.png           (overview, 3-bin)
  smoke_aqi_robustness_total_calls.png        (Model B2 - two-bin, full sample)
  smoke_aqi_robustness_timing_outcomes.png    (Model B2)
  smoke_aqi_robustness_onview_rate.png        (Model B2)
```

**Plot note:** The robustness plots use Model B2 (two-bin, full sample, zero-fill missing AQI) rather than Model B, because Model B's cluster-robust SEs are numerically unusable for visualization. Model B2 produces well-behaved error bars while preserving the two-bin threshold definition. See `smoke_aqi_robustness_coefficients.csv` for all eight models' point estimates, including Model C with weather controls.

---

## 10. Relation to Prior Air-Pollution and Policing Evidence

The finding that severe smoke days are associated with fewer reported calls, shorter dispatch times, and higher on-view rates warrants careful interpretation alongside prior pollution-and-policing literature.

### Key Points of Difference

1. **Reported calls vs. production-side measures**: Prior air-pollution and policing work uses police staffing, arrests, and traffic stops as outcomes, finding that pollution increases officer activity levels. Our public CAD dataset captures citizen-originated reported calls and dispatch-based operational metrics—a fundamentally different measurement layer. We cannot distinguish between changes in underlying incident rates and changes in reporting behavior.

2. **Urban density and mobility**: San Francisco's dense, transit-dependent geography may produce a different response to severe air pollution than the broader multi-city designs in prior work. The dominant descriptive channel in our panel appears to be mobility suppression: fewer people outdoors means fewer street-level incidents to report.

3. **Single-city vs. multi-city design**: Our analysis uses a single city with 6 event-specific windows, while prior literature estimates effects across many cities and years. The external validity of the SF pattern to other urban contexts is unknown.

4. **Consistent direction, different interpretation**: The robustness check confirms that even under the two-bin threshold specification, the point estimates point toward fewer total reported calls. This is not a specification artifact—Model B2 isolates the bin definition and confirms the pattern.

### What This Contributes

The SF wildfire-smoke panel adds a **public-safety production perspective** to the pollution-policing literature. Rather than asking whether pollution increases police workload, we document how severe environmental shocks restructure the entire emergency-response production function: call volume drops, queue pressure eases, dispatch speeds up, and officer-initiated activity occupies a larger share of the remaining call mix. These are descriptive patterns consistent with a mobility-constrained urban environment under severe smoke, not claims about true incident rates or causal mechanisms.

---

## 11. Limitations and Next Steps

> **Tier Note:** The historical panel regression uses the full v0.3 CAD dataset. The Orange Sky micro-dynamics analysis identifies Tier B (122,690 rows, excluding final-description PASSING CALL records) as the preferred main workload specification and Tier D (116,518 rows, excluding admin-passing and admin-meet-notification-transport) as a strict robustness check. Both tiers produce consistent composite workload indices within the noise band. The historical panel regressions are estimated on the full-CAD panel without tier filtering, but the Tier B/D sensitivity is documented in the [Full CAD Report](01_full_cad_classification_and_workload_report.md), Section 5.

### Limitations

1. **County-level AQI coarseness** limits supervisor-district exposure inference.
2. **COVID-era confounders** affect 2020–2021 events.
3. **Help-seeking thresholds** may shift under severe smoke; we cannot distinguish reporting changes from incident changes.
4. **Weather controls are incomplete** (only 2020 NOAA cache exists).
5. **DV spatial redaction** makes district-level DV analysis impossible with public data.
6. **Single-city design** limits generalizability.

### Next Steps

- Replicate the AQI threshold panel across other California cities with comparable public CAD data
- Extend weather robustness beyond the SFO station by testing additional nearby stations or gridded weather products
- Use city-wide aggregate DV analysis (which preserves redacted calls) for DV outcomes
- Extend the robustness suite with matched-control and block-permutation diagnostics
- Develop a documentation-friction dashboard for unclassifiable and short-text records


---

---

## 12. COVID-Era Sensitivity

The pooled panel spans six historical wildfire-smoke events from September 2017 through September 2021. Two of these six events occur during the first year of the COVID-19 pandemic (September 2020 Orange Sky and October 2020 Re-burn Smoke). A third event (August–September 2021 Dixie/Caldor) falls during the broader pandemic period but after the acute shelter-in-place phase.

**2020 is not the majority of panel dates**, but it **contributes a large share of severe and extreme AQI variation.** The September 2020 Orange Sky event alone accounts for the highest observed AQI values in the panel (predominantly `aqi_bin == 4` or higher), and the October 2020 Re-burn event contains additional unhealthy-plus district-days. Because the panel design is driven by discrete event windows, the 2020-exclusion specifications reduce both the number of events and the remaining smoke-dose variation available for identification.

COVID-19 may affect **mobility, reporting behavior, police deployment, and call composition** through shelter-in-place orders, social distancing, economic disruption, and changes in police-community interaction. Therefore the 2020-exclusion models below are presented as **robustness checks**, not necessarily as the preferred main sample. The full-sample specification remains the primary model because it preserves all available smoke-dose variation without arbitrary sample selection.

**DV spatial outcomes remain unsuitable** for all specifications in this panel because of public CAD location suppression (see Sections 4 and 11). All DV coefficients are exactly 0.0 across models.

### 12.1 Model Specifications

| Model | Description | N Obs | N Events | N Dates | N Districts | SE Method | R² Adj |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- | ---: |
| 1_full_sample | Model 1 — Full Sample (Baseline) | 4587 | 6 | 347 | 11 | date_clustered | 0.9182 |
| 2_exclude_2020 | Model 2 — Exclude All 2020 Observations | 3179 | 4 | 264 | 11 | HC1_fallback | 0.9248 |
| 3_exclude_sept_oct_2020_events | Model 3 — Exclude Sept–Oct 2020 Events Only | 3179 | 4 | 264 | 11 | HC1_fallback | 0.9248 |
| 4_pre_covid_2017_2018 | Model 4 — Pre-COVID Sample (2017–2018 Events) | 2222 | 3 | 177 | 11 | HC1_fallback | 0.9235 |
| 5a_loo_exclude_orange_sky | Model 5a — LOO: Exclude Sep 2020 Orange Sky | 3861 | 5 | 326 | 11 | HC1_fallback | 0.9212 |
| 5b_loo_exclude_reburn | Model 5b — LOO: Exclude Oct 2020 Re-burn Smoke | 3905 | 5 | 330 | 11 | HC1_fallback | 0.9212 |
| 5c_loo_exclude_camp_fire | Model 5c — LOO: Exclude Nov 2018 Camp Fire | 3762 | 5 | 272 | 11 | HC1_fallback | 0.9143 |

> [!NOTE]
> **Standard Error Methodology**: Model 1 (full sample, 6 events) uses date-clustered standard errors consistent with the primary panel specification. Models 2–5c (3–5 events after subsetting) fall back to HC1 heteroskedasticity-robust standard errors because cluster-robust covariance estimation produces NaN/Inf standard errors when the number of date-level clusters is insufficient for the cluster covariance estimator. Both methods produce consistent point estimates; standard errors may differ across methods. The `standard_error_method` column in `outputs/covid_sensitivity_coefficients.csv` and `outputs/covid_sensitivity_model_summary.csv` records which method was used for each model.

### 12.2 Total CAD Calls — Coefficient Comparison

The table below reports the coefficient estimates for severe and extreme smoke bins across all seven sensitivity specifications for the Total CAD Calls outcome.

| Model | SE Method | Moderate Smoke (101–150 AQI) | Severe Smoke (AQI ≥ 151) | Extreme Smoke (AQI > 200) | N |
| :--- | :--- | ---: | ---: | ---: | ---: |
| 1_full_sample | date_clustered | 1.734 (2.672) | -7.363* (3.007) | -9.356* (3.381) | 4587 |
| 2_exclude_2020 | HC1_fallback | -3.799 (3.421) | -5.862 (3.637) | -12.096* (4.722) | 3179 |
| 3_exclude_sept_oct_2020_events | HC1_fallback | -3.799 (3.421) | -5.862 (3.637) | -12.096* (4.722) | 3179 |
| 4_pre_covid_2017_2018 | HC1_fallback | -3.556 (3.419) | -4.811 (3.554) | -11.918* (4.555) | 2222 |
| 5a_loo_exclude_orange_sky | HC1_fallback | -0.376 (2.878) | -7.694* (3.079) | -9.369* (3.713) | 3861 |
| 5b_loo_exclude_reburn | HC1_fallback | 0.201 (2.760) | -6.851* (2.863) | -9.535* (3.734) | 3905 |
| 5c_loo_exclude_camp_fire | HC1_fallback | 1.607 (2.479) | -9.544* (3.381) | -7.615 (4.378) | 3762 |

*Note: Coefficients shown with standard errors in parentheses. \* = p < 0.05.*

### 12.3 Timing/Delay Outcomes

The full set of timing outcome coefficients across all sensitivity models is presented in `plots/covid_sensitivity_timing_outcomes.png`. Key findings:

- The negative total-call pattern remains visible after excluding 2020: the extreme-smoke coefficient on `total_calls` is negative and statistically distinguishable from zero in Models 2, 3, and 4.
- The negative association between severe/extreme smoke and dispatch-to-close durations persists in point estimates across most sensitivity specifications.
- Extreme-smoke estimates remain statistically distinguishable from zero in the main non-2020 (Model 2) and pre-COVID (Model 4) checks.
- Some severe-smoke estimates weaken in the restricted samples, so these results are robustness evidence consistent with the main pattern, not definitive causal proof.

### 12.4 Interpretation

The negative total-call pattern remains visible after excluding 2020 observations (Models 2–4) and across all leave-one-out checks (Models 5a–5c). **Extreme-smoke estimates remain statistically distinguishable from zero** in the main non-2020 (Model 2: β = −12.10, p = 0.011) and pre-COVID (Model 4: β = −11.92, p = 0.009) specifications, confirming that the full-sample result is not solely an artifact of the 2020 Orange Sky or Re-burn events. **Some severe-smoke estimates weaken** in restricted samples (Model 5c severe: β = −9.54, p = 0.005 still significant; but Model 1 severe: β = −7.36, p = 0.015, and this significance is not uniform across all subsets). These results constitute **robustness evidence consistent with the main descriptive pattern**, not definitive causal proof.


The leave-one-out analysis (Models 5a–5c) is particularly informative:
- Removing the September 2020 Orange Sky event (Model 5a) — which contributes the largest number of extreme-AQI district-days — reduces precision (extreme smoke p = 0.085) but the point estimate remains negative, consistent with the directional pattern.
- Removing the October 2020 Re-burn event (Model 5b) has a smaller impact, with the extreme-smoke estimate remaining significant (β = −9.54, p = 0.011).
- Removing the November 2018 Camp Fire (Model 5c) — the longest event window (15 days) and the only pre-COVID event with substantial severe/extreme AQI — shifts the extreme-smoke estimate to borderline significance (β = −7.61, p = 0.082), confirming that the pre-2020 smoke-dose variation from the Camp Fire also contributes to the full-sample result.


**Bottom line**: The historical AQI panel serves as a triangulating evidence layer that complements the Orange Sky micro-dynamics analysis. The six-event panel confirms the directional pattern (fewer reported calls on severe smoke days) across multiple specifications, bin definitions, clustering strategies, and sample restrictions. However, the panel should not be read in isolation: the Orange Sky micro-dynamics analysis provides the granular within-event workload decomposition, the text-availability correction, and the tier-sensitivity checks that place the historical coefficients in their proper measurement context. The 2020-exclusion and leave-one-out specifications support the interpretation that the full-sample results are not an artifact of COVID-era confounders alone. However, the small number of events (6 total) limits the precision of any single sensitivity check, and all results should be interpreted as descriptive patterns rather than causal estimates. This is a **small-event, single-city descriptive panel**; future work with additional event windows or finer spatial exposure data would strengthen the robustness conclusions.

## 13. Guided Replication and Exploration Notebook

An interactive reviewer replication suite is available to walk through the panel loading, regression estimations, robust summaries, and sensitivity analyses:

- **[`notebooks/reviewer_reproduce_and_explore.ipynb`](../notebooks/reviewer_reproduce_and_explore.ipynb)** — This notebook replicates the OLS regression specifications (Models A, B2, and C), prints the data catalog and privacy audits, reconstructs the Workload Index v3 algebraic derivation, and provides interactive sensitivity analysis sliders for the workload composite index. It replaces the legacy `reproduce_smoke_aqi_panel.ipynb` redirect stub.

