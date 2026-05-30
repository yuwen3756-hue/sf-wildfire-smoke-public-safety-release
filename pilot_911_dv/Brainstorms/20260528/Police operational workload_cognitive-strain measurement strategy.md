# Police operational workload / cognitive-strain measurement strategy

The Beland-style contribution should be framed as **public-safety production under an environmental shock**, not as a DV-only design. Your project knowledge graph already defines the Beland anchor around “air pollution and police activity, resource deployment, geographic coverage, response time, and public-safety production,” which is broader than reported DV-related calls alone. The Orange Sky dataset is suitable for this because it already has first-order operational classes, with DV as a secondary layer rather than the main taxonomy.

The measurement goal should be:

> Did Orange Sky coincide with a different emergency-response environment, as observed through public CAD call volume, call composition, response timing, geographic distribution, and documentation/classification coverage?

Not:

> Did smoke cause DV or prove officer strain?

---

## 1. Conceptual model

Define **police operational workload** as the observable burden placed on the public-safety response system by reported calls. Define **cognitive strain** more narrowly and cautiously as a **proxy construct**: public CAD patterns consistent with harder prioritization, longer response/closure timing, more complex call mix, and reduced public observability. Cognitive strain cannot be directly measured from public CAD.

Separate the construct into six layers.

|Layer|CAD proxy|Interpretation|Caution|
|---|---|---|---|
|Demand volume|Total reported calls per hour/day/district|Raw emergency demand entering the system|Total calls can fall while task burden rises|
|Task complexity|Share/count of complex classes: welfare/mental health, assault/threat/fight, weapons/public safety, domestic/family conflict, medical/EMS, missing/child custody, fire/smoke/hazard|More cognitively or operationally demanding call mix|Class labels are still public-data approximations|
|Time/resource burden|Received-to-dispatch, dispatch-to-onscene, received-to-close|Work queue, travel/dispatch delay, total incident handling duration|Long times may reflect call type, not strain|
|Documentation / observability friction|Note length proxy, `not_classifiable`, classification coverage|Public data contains less semantically useful information|Do not equate sparse notes with officer exhaustion|
|Geographic dispersion|Active districts, entropy of call distribution across districts|Whether workload is spatially concentrated or dispersed|Dispersion is not inherently “more strain” unless paired with timing/resource burden|
|DV-related secondary layer|DV positive/uncertain labels, domestic/family class|Reported DV-related measurement within the broader workload system|Do not make DV the main index component|

The key move: **DV is not a workload index component.** It is an overlay or subgroup. The main story is whether the emergency-response environment changed in ways that affect the measurement of reported DV-related calls.

---

## 2. Algebraic derivation

Use **hourly normalized units**, not raw window totals. The flawed 6-day-vs-30-day comparison should be retired completely.

Let:

- (d) index district.
    
- (t) index hour.
    
- (w(t)) be the source window: `pre_30`, `event`, `post_30`, `seasonal_non_event_control`.
    
- (h(t)) be hour of day.
    
- (q(t)) be day of week.
    
- (c_{dt}) be total reported calls in district (d), hour (t).
    
- (c_{kdt}) be calls in first-order class (k).
    
- (N_{dt}) be number of calls with valid timing values.
    
- (M_{dt}) be median timing value in district-hour.
    
- (U_{dt}) be number of `not_classifiable` calls.
    
- (L_{dt}) be median note length proxy.
    
- (R_{dt}) be classification/text coverage share.
    

Use baseline standardization within comparable time cells:

[  
z(x_{dt}) = \frac{x_{dt} - \mu_{d,h,q}^{base}}{\sigma_{d,h,q}^{base}}  
]

where the preferred baseline is `seasonal_non_event_control`; then repeat as sensitivity using `pre_30`, `post_30`, and pooled non-event windows. If cell-specific (\sigma) is too small or missing, use pooled district-level or citywide hour-of-week standard deviation.

### A. Demand subindex

Unit: **district-hour**.

Variables:

[  
D_{dt}^{calls} = \log(1+c_{dt})  
]

Formula:

[  
I^{Demand}_{dt} = z(D_{dt}^{calls})  
]

Interpretation: positive values mean higher-than-baseline reported-call demand for that district-hour.

This is the cleanest measure, but it is incomplete. If total calls do not rise, workload may still change through complexity or timing.

---

### B. Complexity subindex

Define complex classes:

[  
K_C = {  
\text{welfare_mental_health},  
\text{assault_threat_fight},  
\text{weapons_violence_public_safety},  
\text{domestic_family_conflict},  
\text{medical_ems},  
\text{missing_person_child_custody},  
\text{fire_smoke_hazard}  
}  
]

Then:

[  
C^{count}_{dt} = \log(1+\sum_{k \in K_C} c_{kdt})  
]

[  
C^{share}_{dt} = \frac{\sum_{k \in K_C} c_{kdt}}{c_{dt}}  
]

when (c_{dt}>0).

Formula:

# [  
I^{Complexity}_{dt}

\frac{1}{2}z(C^{count}_{dt})  
+  
\frac{1}{2}z(C^{share}_{dt})  
]

Interpretation: positive values mean the district-hour contains more complex reported calls than comparable baseline hours.

Important: include `fire_smoke_hazard` in one version and exclude it in a sensitivity version. Including it captures direct smoke-related workload; excluding it checks whether non-smoke categories also changed.

---

### C. Timing/resource-burden subindex

Use medians first; p90 as sensitivity. Timing distributions will be skewed.

Variables:

[  
T^{rd}_{dt} = \log(1+\text{median received-to-dispatch}_{dt})  
]

[  
T^{do}_{dt} = \log(1+\text{median dispatch-to-onscene}_{dt})  
]

[  
T^{rc}_{dt} = \log(1+\text{median received-to-close}_{dt})  
]

Formula:

# [  
I^{Timing}_{dt}

\frac{1}{3}  
\left[  
z(T^{rd}_{dt})+  
z(T^{do}_{dt})+  
z(T^{rc}_{dt})  
\right]  
]

Interpretation: positive values mean longer dispatch, arrival, or closure timing than comparable baseline district-hours.

This is your strongest workload-strain proxy if total calls are flat. A stable call count with longer received-to-dispatch or received-to-close time is consistent with response-system burden.

---

### D. Documentation / observability-friction subindex

Variables:

[  
F^{unclass}_{dt} = \frac{U_{dt}}{c_{dt}}  
]

[  
F^{nocover}_{dt} = 1 - R_{dt}  
]

[  
F^{shortnote}_{dt} = -\log(1+L_{dt})  
]

Formula:

# [  
I^{Friction}_{dt}

\frac{1}{3}  
\left[  
z(F^{unclass}_{dt})+  
z(F^{nocover}_{dt})+  
z(F^{shortnote}_{dt})  
\right]  
]

Interpretation: positive values mean lower public semantic observability than comparable baseline hours.

Caution: this is **measurement friction**, not officer cognitive exhaustion. The audit showed classifier text was technically present but very short: mean 11.70 characters, median 11.0, maximum 43. That supports an observability-friction interpretation, but not a direct psychological-strain claim.

---

### E. Geographic dispersion subindex

This is better at the **city-hour** level.

Let:

[  
p_{dt} = \frac{c_{dt}}{\sum_d c_{dt}}  
]

Normalized entropy:

[  
H_t = - \frac{\sum_d p_{dt}\log(p_{dt})}{\log(D)}  
]

Active districts:

[  
A_t = \sum_d 1(c_{dt}>0)  
]

Formula:

# [  
I^{Geo}_{t}

\frac{1}{2}z(H_t)  
+  
\frac{1}{2}z(A_t)  
]

Interpretation: positive values mean calls are more geographically dispersed than comparable baseline hours.

Use this as a separate diagnostic. Do not fold it automatically into a “strain” score unless timing burden also rises.

---

### F. Optional overall workload index

Only after reporting all components separately:

# [  
I^{Workload}_{dt}

\frac{1}{4}  
\left[  
I^{Demand}_{dt}  
+  
I^{Complexity}_{dt}  
+  
I^{Timing}_{dt}  
+  
I^{Friction}_{dt}  
\right]  
]

Do **not** include DV labels in this index. Do **not** include geographic dispersion in the district-hour index; show it separately at city-hour level.

Interpretation:

> A positive workload index means the district-hour had higher reported-call demand, complexity, response-time burden, and/or public-data observability friction relative to comparable non-event baseline hours.

This is a descriptive construct, not a causal estimate.

---

## 3. Recommended index variants

|Variant|Strength|Weakness|Recommendation|
|---|---|---|---|
|Equal-weight standardized index|Transparent, easy to explain, reproducible|Arbitrary equal weights; can hide conflicting components|Good as secondary summary|
|Domain-weighted index|Allows theory-driven weighting|Subjective; easy to look decorative|Avoid unless pre-registered and justified|
|PCA/factor-score index|Data-driven; may reveal common latent factor|Hard to explain; unstable with small event; loadings may be sample-specific|Not ideal for pilot|
|Dashboard-only component approach|Most transparent; avoids false precision|Less compact|Best professor-facing approach|
|Separate subindices|Balances clarity and structure|Still requires choices|Best implementation approach|

For a small research pilot, use:

> **Dashboard-first + four subindices + optional equal-weight overall index in appendix.**

The main deliverable should not be “the workload index rose by X.” It should be a component-level diagnosis:

- demand changed / did not change;
    
- composition changed / did not change;
    
- timing burden changed / did not change;
    
- documentation friction changed / did not change;
    
- geographic dispersion changed / did not change.
    

---

## 4. Honest Beland comparison if total calls do not increase

If total calls do not rise during Orange Sky, the Beland-style framework is still relevant, but the interpretation changes.

### Support for higher workload

This requires at least one of the following:

- Higher per-hour total calls after hour-of-day/day-of-week adjustment.
    
- Higher complex-call counts or shares.
    
- Longer received-to-dispatch, dispatch-to-onscene, or received-to-close times.
    
- More geographically dispersed calls paired with timing burden.
    
- More simultaneous district-level call pressure.
    

A flat total call count alone is not evidence against workload stress if timing and complexity rise.

### Support for altered workload composition

This is the most likely useful finding if total calls are flat.

Evidence would include:

- Traffic/vehicle calls fall while fire/smoke/hazard, welfare/mental health, medical, or public-safety calls rise.
    
- Domestic/family conflict remains small but its share changes conditional on classifiable calls.
    
- Event hours show different operational class shares than matched seasonal control hours.
    

This supports:

> “The event-window comparison is consistent with altered emergency-response composition, not necessarily higher total demand.”

### Support for documentation friction

Evidence would include:

- Higher `not_classifiable` share during event hours.
    
- Lower classification coverage.
    
- Shorter note length proxy.
    
- Increased code-only/no-semantic-text subtype share.
    
- These changes concentrated in high-volume or high-complexity hours.
    

But language must remain cautious:

> “Consistent with reduced public semantic observability.”

Not:

> “Officers documented less because they were exhausted.”

### No clear workload-stress pattern

This is the correct conclusion if:

- Total calls are flat or lower;
    
- complexity shares are unchanged;
    
- timing measures are unchanged;
    
- documentation friction is stable;
    
- placebo windows produce similar or larger deviations.
    

Then the Beland comparison becomes a negative or mixed validity result:

> “Orange Sky was environmentally salient, but the public CAD workload proxies do not show a clear operational-stress pattern in this pilot window.”

That is still a useful finding.

---

## 5. Statistical design

Use descriptive comparisons first. Avoid pretending the 6-day event gives a clean causal estimate.

### Primary unit

Use **district-hour** as the primary analysis unit.

Why:

- avoids raw 6-day vs 30-day totals;
    
- provides enough observations;
    
- supports district fixed effects;
    
- allows hour-of-day and day-of-week adjustment;
    
- aligns with operational workload logic.
    

Also produce **city-hour** summaries for professor-facing plots and **city-day** summaries for simple interpretation.

### Core adjusted comparison

For each outcome (Y_{dt}):

[  
Y_{dt} =  
\alpha_d  
+  
\gamma_{h(t)}  
+  
\delta_{q(t)}  
+  
\beta Event_t  
+  
\epsilon_{dt}  
]

Better version:

[  
Y_{dt} =  
\alpha_d  
+  
\lambda_{h(t)\times q(t)}  
+  
\beta Event_t  
+  
\epsilon_{dt}  
]

Where:

- (\alpha_d): district fixed effects.
    
- (\lambda_{h \times q}): hour-of-week fixed effects.
    
- (Event_t): indicator for Sept 10–15, 2020.
    

This is still descriptive. Call it an **adjusted event-window comparison**, not a treatment effect.

### Matched seasonal control design

For each event hour, match non-event control hours on:

- same hour of day;
    
- same day of week;
    
- same district;
    
- same season window if possible.
    

Then compare event-hour outcomes against matched control-hour means.

### Permutation/placebo

Use 6-day contiguous placebo windows from the available August–October period, excluding the true event and possibly immediate post-event days.

For each placebo window:

1. Compute the same event-minus-control statistic.
    
2. Build the placebo distribution.
    
3. Report the true Orange Sky statistic’s percentile.
    

This is more credible than classical p-values with only 6 event days.

### Bootstrap confidence intervals

Use block bootstrap by date, not naive district-hour resampling.

- Resample days or matched day blocks.
    
- Preserve within-day district/hour correlation.
    
- Report uncertainty bands for descriptive differences.
    

### Visualization-first diagnostics

Before any composite index, inspect:

- hourly total calls;
    
- class shares;
    
- timing distributions;
    
- documentation friction;
    
- district heatmaps;
    
- placebo distribution.
    

If the visuals do not show a coherent pattern, do not force an index story.

---

## 6. Professor-facing dashboard design

DV should appear late, as an overlay.

### Chart 1: Event timeline

Show AQI/PM2.5 if available, with Sept 10–15 highlighted. Under it, show total reported calls per hour or day.

Purpose: establish timing and scale.

### Chart 2: Total reported-call demand

Event vs matched seasonal control hours.

Show:

- hourly mean event line;
    
- matched-control mean line;
    
- bootstrap band or control interquartile range.
    

Purpose: answer whether total demand rose.

### Chart 3: First-order operational composition

Stacked shares by day or hour:

- traffic/vehicle;
    
- fire/smoke/hazard;
    
- welfare/mental health;
    
- assault/threat/fight;
    
- suspicious/trespass/security;
    
- property/theft/burglary;
    
- alarm/admin/service;
    
- domestic/family conflict;
    
- unclassifiable/code context.
    

Purpose: show whether workload composition changed.

### Chart 4: Timing burden

Three panels:

- received-to-dispatch;
    
- dispatch-to-onscene;
    
- received-to-close.
    

Use medians and p90.

Purpose: show resource/time burden.

### Chart 5: Documentation / observability friction

Show:

- `not_classifiable` share;
    
- classification coverage;
    
- note length proxy;
    
- reason-code subtypes if available.
    

Purpose: connect to measurement friction.

### Chart 6: Geographic workload map / heatmap

District × day or district × hour heatmap for total calls and selected subindices.

Purpose: show whether workload was concentrated or dispersed.

### Chart 7: Subindex summary

Four subindices:

- demand;
    
- complexity;
    
- timing burden;
    
- documentation friction.
    

Show event mean vs comparison-window means.

Purpose: compact summary without hiding components.

### Appendix: DV overlay

Show:

- domestic/family operational class;
    
- secondary DV positive/uncertain labels;
    
- denominator sensitivity: all rows, classifiable rows, DV-classifiable rows.
    

Purpose: keep DV connected but not dominant.

---

## 7. Failure modes to avoid

1. **Never compare 6-day event totals to 30-day window totals.** Use per-hour or per-day rates.
    
2. **Do not force the Beland story.** If total demand, timing, complexity, and friction do not move coherently, say the pattern is mixed.
    
3. **Do not mix documentation friction with true workload.** Friction is public-data observability, not direct officer effort.
    
4. **Do not interpret short notes as officer exhaustion.** Short public text can reflect export design, redaction, coding conventions, or structured-field dependence.
    
5. **Do not over-weight rare DV counts.** DV-related positive labels are small relative to the full dataset. The dataset memo reports 198 positive DV NLP labels out of 43,222 processed records. Treat them as secondary.
    
6. **Do not make `not_classifiable` negative DV.** It is an observability category.
    
7. **Do not use PCA as the main result.** It may look sophisticated but will be hard to defend in a small pilot.
    
8. **Do not let fire/smoke/hazard mechanically define the workload story.** Report complexity with and without direct smoke/hazard calls.
    
9. **Do not ignore timing missingness.** Response-time variables may be missing or undefined for some call types.
    
10. **Do not hide component disagreement behind a composite index.** Mixed components are substantively important.
    

---

## 8. Final recommended next implementation pass

### Exact unit of observation

Primary: **district-hour**.

Secondary:

- city-hour for dashboard;
    
- city-day for simple professor-facing summary;
    
- district-day for robustness.
    

### Exact variables

For each district-hour:

- `total_calls`
    
- `classifiable_calls`
    
- `not_classifiable_calls`
    
- `not_classifiable_share`
    
- `classification_coverage_share`
    
- `median_note_length_proxy`
    
- `calls_by_first_order_class`
    
- `complex_call_count`
    
- `complex_call_share`
    
- `received_to_dispatch_median`
    
- `dispatch_to_onscene_median`
    
- `received_to_close_median`
    
- same timing variables at p90
    
- `dv_positive_count`
    
- `dv_uncertain_count`
    
- `dv_classifiable_count`
    
- `domestic_family_conflict_count`
    
- `source_window`
    
- `event_indicator`
    
- `district`
    
- `hour_of_day`
    
- `day_of_week`
    
- `date`
    

For city-hour:

- active districts;
    
- entropy of district call distribution;
    
- Herfindahl concentration as sensitivity.
    

### Exact formulas

Use these five primary outputs:

[  
I^{Demand}_{dt}=z(\log(1+total_calls_{dt}))  
]

# [  
I^{Complexity}_{dt}

0.5z(\log(1+complex_call_count_{dt}))  
+  
0.5z(complex_call_share_{dt})  
]

# [  
I^{Timing}_{dt}

\frac{1}{3}  
[  
z(\log(1+RTD_{dt}))  
+  
z(\log(1+DTO_{dt}))  
+  
z(\log(1+RTC_{dt}))  
]  
]

# [  
I^{Friction}_{dt}

\frac{1}{3}  
[  
z(not_classifiable_share_{dt})  
+  
z(1-classification_coverage_{dt})  
+  
z(-\log(1+median_note_length_{dt}))  
]  
]

# [  
I^{Workload}_{dt}

\frac{1}{4}  
[  
I^{Demand}_{dt}  
+  
I^{Complexity}_{dt}  
+  
I^{Timing}_{dt}  
+  
I^{Friction}_{dt}  
]  
]

Report (I^{Workload}) only after showing all four components.

### Exact tables

1. **Table 1: Window-normalized means**
    
    - event, pre_30, post_30, seasonal control;
        
    - per-hour means, not raw totals;
        
    - total calls, complex share, timing medians, friction metrics.
        
2. **Table 2: Adjusted event-window differences**
    
    - district-hour regressions with district and hour-of-week fixed effects;
        
    - one row per component.
        
3. **Table 3: Matched seasonal comparison**
    
    - event hours vs same district × same hour × same day-of-week controls.
        
4. **Table 4: Placebo/permutation results**
    
    - true event statistic;
        
    - placebo median;
        
    - placebo 5th/95th percentiles;
        
    - percentile rank of true event.
        
5. **Table 5: Component correlation and missingness**
    
    - especially timing-variable missingness.
        
6. **Appendix Table: DV denominator sensitivity**
    
    - all rows;
        
    - first-order classifiable rows;
        
    - DV-classifiable rows.
        

### Exact plots

1. Event timeline: AQI/PM2.5 + total calls.
    
2. Hourly total calls: event vs matched controls.
    
3. Operational class composition: stacked shares.
    
4. Timing burden: median and p90 response/closure times.
    
5. Documentation friction: `not_classifiable`, coverage, note length.
    
6. District-hour heatmap: total calls and timing burden.
    
7. Subindex panel: demand, complexity, timing, friction.
    
8. Placebo distribution plot.
    
9. DV appendix overlay.
    

### Exact interpretation language

Use this language for mixed results:

> “The Orange Sky event-window comparison does not show a simple increase in total reported-call demand. The more informative pattern is whether reported-call composition, response timing, geographic distribution, or public-data observability changed during event hours relative to matched non-event hours. We interpret these as public-safety-system and measurement-friction proxies, not as direct measures of true crime incidence, true DV incidence, or officer cognitive exhaustion.”

If total calls are flat but complexity/timing/friction rise:

> “The evidence is consistent with altered operational workload despite stable total demand.”

If only composition changes:

> “The evidence supports an altered workload-composition interpretation, not a higher-volume workload interpretation.”

If only `not_classifiable` changes:

> “The evidence is consistent with changed public-data observability or documentation friction, but it does not establish officer strain.”

If nothing moves:

> “The pilot does not show a clear workload-stress pattern for Orange Sky in public CAD measures, though reported-call measurement remains constrained by baseline observability limitations.”

My strict recommendation: **do not lead with a single composite score.** Lead with the dashboard and four subindices. Use the overall equal-weight workload index only as a compact appendix summary after the components have been inspected.