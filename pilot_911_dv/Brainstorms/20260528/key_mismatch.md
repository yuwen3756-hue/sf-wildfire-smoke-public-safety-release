My question:
in this screenshot, we see that Beland's method, only the significant effects can be observed by AQI > 151, so is that possible due to our scope is too loose?

![[Pasted image 20260528162334.png]]

Yes — this is a very plausible concern. The screenshot suggests Beland’s meaningful police-stop effects appear mainly in the **“Unhealthy or higher”** bin, not in the weaker **“Unhealthy for sensitive groups”** bin. So our current smoke-event scope may be too loose if it pools moderate smoke days with truly severe pollution days.

## 1. The key mismatch

Beland’s slide separates PM2.5 into at least three bins:

|Pollution bin|PM2.5 concentration|Rough AQI category|
|---|--:|---|
|Below threshold|PM2.5 < 35.5|AQI ≤ 100|
|Unhealthy for sensitive groups|35.5 ≤ PM2.5 < 55.5|AQI 101–150|
|Unhealthy or higher|PM2.5 ≥ 55.5|AQI ≥ 151|

Your current `report.md` event registry defines wildfire-smoke events using **EPA daily PM2.5 AQI > 100 for at least 2 consecutive days, allowing a 1-day gap**.

So your current threshold is:

> **AQI > 100 = “Unhealthy for sensitive groups or worse.”**

But Beland’s significant results appear mainly at:

> **AQI ≥ 151 / PM2.5 ≥ 55.5 = “Unhealthy or higher.”**

That means your current event definition likely includes many lower-intensity smoke days that Beland would treat as a weaker exposure category.

## 2. Why this can dilute the signal

If the police-production mechanism is nonlinear, then pooling all AQI > 100 days can dilute the estimate.

The structure would be:

|Day type|Expected police-production signal|
|---|---|
|AQI ≤ 100|baseline|
|AQI 101–150|weak or no effect|
|AQI ≥ 151|stronger effect|

If we define the event as **AQI > 100**, then we estimate:

[  
\text{Average smoke effect} =  
\text{mix of weak-moderate days + severe days}  
]

If only severe days matter, the average will look small or null.

This could help explain why Orange Sky looks like a null or weak result, especially if the 6-day event window includes both peak severe smoke and lower-intensity surrounding days.

## 3. But threshold looseness is not the only issue

There are actually four mismatches with Beland.

|Dimension|Beland-style design|Our current design|Consequence|
|---|---|---|---|
|Pollution intensity|Separate bins; significant effects mainly PM2.5 ≥ 55.5 / AQI ≥ 151|Event registry uses AQI > 100|Possible dilution|
|Geography|Pollution assigned to police districts from monitoring stations|Current report uses county-level EPA daily PM2.5 AQI|Spatial exposure is coarser|
|Outcome|Police stops / proactive enforcement|911/CAD reported calls and timing|Different side of police production|
|Timing|Day-level or district-day exposure bins|Event-window comparisons|Event window may hide peak-day dynamics|

The biggest conceptual difference remains outcome type: Beland observes police activity more directly, while we observe public reported-call demand and CAD processing. But yes, the exposure threshold is also likely too broad.

## 4. What we should change next

Do not define exposure only as “inside smoke event vs outside smoke event.” Instead, define **daily or district-hour pollution bins**.

Use three exposure categories:

1. `clean_or_moderate`: AQI ≤ 100, or PM2.5 < 35.5
    
2. `usg`: 100 < AQI < 151, or 35.5 ≤ PM2.5 < 55.5
    
3. `unhealthy_plus`: AQI ≥ 151, or PM2.5 ≥ 55.5
    

Then estimate/report each mechanism separately by bin.

The key comparison becomes:

> Do workload/timing/composition patterns appear only on `unhealthy_plus` days?

That is directly aligned with the screenshot.

## 5. Recommended regression / descriptive design

Use district-hour or district-day panel:

[  
Y_{dt} =  
\alpha_d  
+  
\lambda_{\text{hour-of-week}}  
+  
\beta_1 USG_t  
+  
\beta_2 UnhealthyPlus_t  
+  
\epsilon_{dt}  
]

Where (Y_{dt}) can be:

- total reported calls;
    
- traffic calls;
    
- suspicious/trespass/security calls;
    
- assault/threat/fight calls;
    
- welfare/mental-health calls;
    
- received-to-dispatch time;
    
- received-to-close time;
    
- not-classifiable rate;
    
- note-length proxy;
    
- workload subindices.
    

Interpretation:

- (\beta_1): descriptive difference on moderate smoke days;
    
- (\beta_2): descriptive difference on severe smoke days.
    

The Beland-aligned hypothesis is:

[  
|\beta_2| > |\beta_1|  
]

or more specifically:

> severe pollution days show stronger changes in police-production proxies than moderate smoke days.

## 6. Apply this across all events, not only Orange Sky

This is especially important because Orange Sky alone has only 6 event days. Once you split it into AQI bins, the severe-day sample may be very small.

The `report.md` registry already identifies six smoke events from 2017–2021. Use the full cross-event dataset and classify **each day** by AQI bin. Then pool across events, while still reporting event-specific summaries.

This would answer:

> Is the null result because Orange Sky is special, or because moderate AQI > 100 days generally do not move public CAD workload measures?

## 7. What this could reveal

### If only `unhealthy_plus` days matter

Then your earlier null result was partly a threshold problem. You could say:

> “Using the broader AQI > 100 event definition masks heterogeneity. Beland-style workload/timing signals, if present, are concentrated on severe pollution days.”

### If neither `USG` nor `unhealthy_plus` matters

Then the issue is not threshold looseness. The likely conclusion is:

> “Beland-style police-production effects are not clearly visible in public SF CAD reported-call data, even on severe smoke days.”

### If total calls fall but severe days show longer timing

Then the best story is:

> “Severe smoke days reduce public reported-call demand but may still create processing/timing irregularities conditional on calls received.”

That would be a nuanced supply-demand result.

## 8. Concrete next implementation instruction

For the next pass, I would tell Cline:

> Rebuild the smoke-event analysis using pollution-intensity bins rather than only event-window indicators. Use daily PM2.5 concentration if available; otherwise use AQI bins. Define `usg` as AQI 101–150 and `unhealthy_plus` as AQI ≥ 151. For all six smoke events, compute district-hour and district-day workload components separately by exposure bin. Report total calls, class composition, timing, documentation friction, and DV appendix outcomes for clean/moderate, USG, and unhealthy-plus days. Include robustness thresholds at AQI ≥ 100, ≥151, and ≥200. Do not use raw CAD notes.

This is the right correction. Your current event scope is probably too broad if the goal is to align with Beland’s threshold logic.