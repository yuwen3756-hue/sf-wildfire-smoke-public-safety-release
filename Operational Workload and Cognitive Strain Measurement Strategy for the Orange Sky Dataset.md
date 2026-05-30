# Methodological Review Memorandum

**To:** `pilot_911_dv` Research Project Team

**From:** External Research-Methods Advisor

**Date:** May 28, 2026

**Subject:** Operational Workload and Cognitive Strain Measurement Strategy for the Orange Sky Dataset

### 1. Conceptual Model

To construct a credible measurement framework from public Computer-Aided Dispatch (CAD) records, we must decouple human behavioral changes from institutional processing features. "Police operational workload" and "cognitive strain" should not be treated as a singular, unadjusted volume metric. Instead, we define the operational ecosystem through five distinct, measurable dimensions, layering reported domestic violence (DV) as a conditional outcome:

- **Demand Volume**: The raw transactional count of incoming service requests logged by the CAD system per unit of time. This measures the total traffic entering the municipal communication network before any triage occurs.
    
- **Task Complexity**: The compositional mix of active call categories. High-complexity environments feature an elevated proportion of high-priority behavioral crises (e.g., `assault_threat_fight`, `weapons_violence_public_safety`) relative to low-complexity, administrative operations (e.g., `traffic_vehicle`, `alarm_admin_service`).
    
- **Time and Resource Burden**: The discrete time intervals consumed to process an emergency. This tracks systemic backlog (received-to-dispatch delay), physical response constraints (dispatch-to-onscene travel duration), and total case processing footprint (received-to-close time).
    
- **Documentation or Observability Friction**: The degradation of administrative logging quality. Under high cognitive strain, operators shorten narratives, increase reliance on generic codes, or log records that fall into the **44.2%** `not_classifiable` baseline bucket due to text sparsity. This is captured by changes in the text fill rate and character length proxies.
    
- **Geographic Dispersion**: The spatial concentration of service demands across police districts. High dispersion strains sector-patrol boundaries, whereas geographic clustering allows concentrated unit deployments.
    
- **Domestic/DV-Related Calls (Secondary Layer)**: A secondary behavioral outcome layer that is structurally conditional on the primary operational environment and public text availability. This is isolated using both structured codes and text-expander NLP classifications to identify hidden context within broad call types.
    

### 2. Algebraic Derivation

We propose a mathematically transparent, sub-component framework calculated at the **district-day** level to preserve spatial variation while matching the daily temporal distribution of air quality exposure.

Let $d$ denote the law enforcement district, and $t$ denote the unique calendar date. All baseline parameters (means $\mu$ and standard deviations $\sigma$) are calculated strictly using the **seasonal non-event control window** to prevent the acute event period from contaminating the standardized counterfactual.

#### Component 1: Volume Demand Subindex ($V_{dt}$)

Captures raw service influx, using the total count of CAD records:

$$V_{dt} = \frac{C_{dt} - \mu_{C,d}}{\sigma_{C,d}}$$

Where $C_{dt}$ is the absolute count of CAD rows in district $d$ on day $t$.

#### Component 2: Complexity Mix Subindex ($C_{dt}$)

Measures the ratio of volatile behavioral incidents to administrative field tasks. Let $B_{dt}$ equal the sum of calls classified as violent, interpersonal, or weapon-involved, and $A_{dt}$ equal the sum of administrative, traffic, or code-only calls:

$$C_{dt} = \frac{R_{dt} - \mu_{R,d}}{\sigma_{R,d}} \quad \text{where} \quad R_{dt} = \frac{B_{dt}}{A_{dt} + 1}$$

#### Component 3: Systemic Delay Subindex ($D_{dt}$)

Measures backlog and operational strain. We isolate the mean received-to-dispatch delay ($RD_{dt}$) and dispatch-to-onscene transit time ($DO_{dt}$) across all calls in that district-day:

$$D_{dt} = \frac{1}{2} \left[ \frac{RD_{dt} - \mu_{RD,d}}{\sigma_{RD,d}} + \frac{DO_{dt} - \mu_{DO,d}}{\sigma_{DO,d}} \right]$$

#### Component 4: Documentation Friction Subindex ($F_{dt}$)

Tracks text field degradation. Let $P_{dt}$ equal the proportion of records that return as text-sparse, code-only, or `not_classifiable`:

$$F_{dt} = \frac{P_{dt} - \mu_{P,d}}{\sigma_{P,d}}$$

#### Composite Operational Workload Index ($OWI_{dt}$)

To maintain clear transparency for external reviewers, we specify the aggregate index as a linear, unweighted summation of the domain subindices:

$$OWI_{dt} = V_{dt} + C_{dt} + D_{dt} + F_{dt}$$

#### Interpretation

An $OWI_{dt}$ value of **0** represents a standard, baseline operational day for that specific district. A positive value indicates elevated operational stress. For example, a score of **+4.0** signifies that the district-day experienced a combined multi-standard-deviation surge across volume, response delays, complexity, and documentation degradation.

### 3. Recommended Index Variants

Before full deployment, we evaluated five index variations for suitability in a small research pilot:

|**Index Variant**|**Methodological Pros**|**Methodological Cons**|**Pilot Suitability**|
|---|---|---|---|
|**Simple Equal-Weight Standardized Index**|Extremely transparent; prevents arbitrary manipulation of weights; simple to explain.|Assumes a **1:1** structural trade-off between raw call volume and processing delays.|**Highly Recommended** as the primary composite baseline.|
|**Domain-Weighted Index**|Allows explicit prioritization of processing delays over raw volume.|Introducing subjective weights invites p-hacking and undermines transparency.|Reject for the primary model; reserve for robustness checks.|
|**PCA / Factor-Score Index**|Maximizes variance extraction; collapses dimensions based on empirical data covariance.|Weights change dynamically if data filters change; uninterpretable for non-statistical audiences.|Reject. Unsuitable for an exploratory measurement pilot.|
|**Dashboard Component-Only**|Maximizes transparency; introduces zero assumptions about cross-variable aggregation.|Lacks a summary measure; suffers from multiple-testing issues across individual categories.|Use as a mandatory visual tracking appendix.|
|**Separate Subindices Framework**|**Isolates distinct operational channels**; separates supply-side friction from demand-side volume.|Requires tracing multiple distinct outcome equations.|**Optimal Specification**. Keeps structural mechanisms isolated.|

**Advisement**: For a small research pilot, the team should implement a **Separate Subindices Framework** alongside a **Simple Equal-Weight Composite Index**. This dual approach provides a single, easily interpretable baseline metric while preventing data degradation artifacts from masking true shifts in call volumes.

### 4. Beland Comparison

A common analytical trap is assuming that system strain must manifest as an increase in total call counts. In the San Francisco September 2020 dataset, total CAD calls actually fell from a pre-event daily mean of **1,675.38** to **1,613.00** during the smoke window. This pattern remains entirely consistent with a Beland-style framework if evaluated through micro-operational shifts rather than raw totals.

We establish explicit empirical signatures to interpret these dynamics honestly:

- **Support for Higher Workload**: If total calls drop but processing times ($RD_{dt}$ and $DO_{dt}$) lengthen significantly, this pattern supports a higher operational workload per incident. This outcome indicates that environmental conditions (such as low visibility or staff drawing down) increased the resource cost per call, creating system strain despite lower overall demand.
    
- **Support for Altered Workload Composition**: If absolute call volume decreases but the proportion of highly complex or violent calls ($C_{dt}$) rises significantly, the system faces higher operational stress. Officers spend more time managing volatile crises, which crowds out proactive field work.
    
- **Support for Documentation Friction**: If total counts drop while the share of text-sparse or unclassifiable records ($F_{dt}$) significantly increases, it supports an administrative friction narrative. This proves that dispatchers dropped detailed documentation routines to preserve raw processing speed during the crisis.
    
- **Support for a Null / No-Stress Pattern**: If total calls, processing delays, and unclassifiable rates all remain within one standard deviation of the seasonal historical baseline, the data supports a null operational pattern.
    

### 5. Statistical Design

To rigorously isolate the September 10–15, 2020 event window without relying on crude aggregate summaries, the statistical pipeline must execute five sequential checks:

```
[Raw CAD Records] 
       │
       ▼
[Step 1: OLS Fixed-Effects De-trending] ➔ Adjusts for Hour-of-Day, Day-of-Week, & District Baselines
       │
       ▼
[Step 2: Daily Mean Comparisons] ➔ Checks Residuals: Event vs. Pre/Post Windows
       │
       ▼
[Step 3: Matched Seasonal Controls] ➔ Measures Event Days against Non-Event Control Calendars
       │
       ▼
[Step 4: Block-Permutation Placebos] ➔ Runs 1,000 Random Pseudo-Events to Map Tail Probabilities
       │
       ▼
[Step 5: Wild Cluster Bootstrap] ➔ Computes Robust Confidence Intervals across District Clusters
```

1. **High-Frequency Fixed Effects De-trending**: Run a preparatory ordinary least squares (OLS) regression on the historical baseline panel to extract clean residuals:
    
    $$Y_{idt} = \alpha_i + \delta_{dow} + \gamma_{hod} + \epsilon_{idt}$$
    
    Where $\alpha_i$ represents district fixed effects, $\delta_{dow}$ tracks day-of-week composition, and $\gamma_{hod}$ accounts for hour-of-day rhythms. The resulting residual, $\epsilon_{idt}$, isolates changes from typical operational patterns.
    
2. **Daily Mean Comparisons**: Compare the mean of these de-trended residuals across the acute 6-day event window against the 30-day pre- and 30-day post-windows to look for immediate deviations.
    
3. **Matched Seasonal Counterfactuals**: Compare the 6 event days directly against the matching days of the week in the **seasonal non-event control window** to eliminate remaining seasonal confounding.
    
4. **Block-Permutation Distribution (Placebo Tests)**: Randomly select 1,000 non-overlapping pseudo-event windows of 6 continuous days from the seasonal control panel. Compute the pseudo-treatment effect for each draw to map an empirical distribution. The true event effect is considered significant only if it falls in the extreme outer tails (e.g., $<2.5\text{th}$ or $>97.5\text{th}$ percentile).
    
5. **Wild Cluster Bootstrapping**: Because the data relies on a single municipal system containing a small number of geographic police districts, calculate all standard errors using a wild cluster bootstrap grouped at the district level to avoid overstating precision.
    

### 6. Dashboard Design

The professor-facing dashboard must prioritize systemic operational data before displaying secondary behavioral outcomes, enforcing a strict measurement-first perspective:

#### View 1: Systemic Processing Lifecycles (Primary View)

- **Chart 1 (Dual-Axis Time Series)**: Track daily mean Received-to-Dispatch and Dispatch-to-Onscene intervals across the continuous August 1–October 15 timeline, highlighting the September 10–15 event window in red.
    
- **Table 1 (Operational Summary Matrix)**: Display means and standard deviations for volume, processing delays, and closing durations across the four primary source windows (`pre_30`, `event`, `post_30`, `seasonal_non_event_control`).
    

#### View 2: Administrative Record Degradation

- **Chart 2 (Bar Chart)**: Track the daily Text Fill Rate alongside the character length proxy for public notes.
    
- **Table 2 (Unclassifiable Breakdown)**: Display a breakdown of the **19,098** unclassifiable rows across the revised categories (`administrative_status`, `ambiguous_public_safety`, etc.) to track data degradation.
    

#### View 3: Structural Call Composition

- **Chart 3 (Stacked Share Breakdown)**: Plot the daily percentage share of the 15 first-order operational classes to visually check for call-type substitution.
    

#### View 4: Appendix – Conditional Domestic Violence Overlay

- **Chart 4 (Relative Intensity Plot)**: Display the absolute count of reported DV calls mapped against the normalized **DV Share of Total CAD Calls** to illustrate how macro system behavior affects specific reporting measures.
    

### 7. Failure Modes to Avoid

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                              CRITICAL RESEARCH PITFALLS                                │
├────────────────────────────────────────────────────────────────────────────────────────┤
│ ❌ Window Mismatch Bias     │ Comparing raw 6-day event counts directly against        │
│                             │ 30-day baselines, creating a downward mathematical tilt. │
├─────────────────────────────┼──────────────────────────────────────────────────────────┤
│ ❌ Confirmation Bias        │ Distorting a drop in total calls to fit a pre-conceived │
│                             │ workload narrative without checking processing delays.   │
├─────────────────────────────┼──────────────────────────────────────────────────────────┤
│ ❌ Conflating Friction       │ Treating a drop in text logs as an automatic decline     │
│    with Incident Reductions │ in violence, ignoring dispatcher processing stress.      │
├─────────────────────────────┼──────────────────────────────────────────────────────────┤
│ ❌ Over-Weighting Rare Chaos│ Building a model around small shifts in positive DV logs │
│                             │ while ignoring wide swings in common call categories.    │
├─────────────────────────────┼──────────────────────────────────────────────────────────┤
│ ❌ Exhaustion Overclaims     │ Interpreting thin notes as proof of physical exhaustion  │
│                             │ without linking them to explicit time-delay metrics.     │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

### 8. Final Recommendation

We recommend the following specification for immediate code implementation by Antigravity and Cline:

- **Unit of Observation**: The **district-hour** cell ($i, h, d, t$), providing fine-grained temporal resolution to capture shift-level changes during the smoke event.
    
- **Core Variables Included**: `total_cad_count`, `mean_received_to_dispatch_delay`, `mean_dispatch_to_onscene_duration`, `unclassifiable_record_share`, `first_order_dv_count`, `first_order_assault_count`.
    

#### Exact Execution Formulas

1. Normalize every district-hour cell against its matching hour-of-day/day-of-week baseline calculated from the seasonal control pool:
    
    $$z(X_{ihdt}) = \frac{X_{ihdt} - \mu_{X,ih\_dow}}{\sigma_{X,ih\_dow}}$$
    
2. Combine these values into the final operational metric:
    
    $$OWI_{ihdt} = z(Volume_{ihdt}) + z(Delay_{ihdt}) + z(Friction_{ihdt})$$
    

#### Core Output Tables to Generate

- **Table 1**: A comparison matrix displaying the mean $OWI$, processing delays, and unclassifiable rates across the event window versus the matched seasonal counterfactual window.
    
- **Table 2**: A cross-tabulation matrix tracking call counts for broad versus specific categories (`FIGHT NO WEAPON` versus structured assault codes) to check for call-type substitution.
    

#### Required Visualization Plots

- **Plot 1**: An event-study coefficient plot tracking de-trended daily processing delays for 5 days before through 10 days after the event onset, including **95%** wild bootstrap confidence intervals.
    
- **Plot 2**: A permutation histogram mapping the 1,000 placebo window effects, explicitly marking where the true September 2020 window falls within the distribution.
    

#### Strict Interpretation Guardrails

When summarizing results, the pipeline output scripts must utilize cautious, descriptive language:

> "The observed pattern shows a temporary reduction in absolute reported call volumes that is highly consistent with a generalized drop in public civic mobility. Because internal processing intervals and unclassifiable documentation rates rose significantly, these descriptive patterns indicate elevated measurement friction and operational workload stress during the acute smoke exposure period. These data reflect public safety system processing dynamics and reported call measures, and they do not support definitive claims regarding true underlying domestic violence incidence or direct environmental causation."

_End of Memorandum. No further questions are appended to this specification pass._