**MEMORANDUM**

**TO:** Principal Investigator

**FROM:** RA_2026

**DATE:** May 30, 2026

**SUBJECT:** Technical Research Report: Law Enforcement Workload Contraction, Centralized Intake Bottlenecks, and the SFFD/EMS Empirical Reconciliation Framework

### I. EXECUTIVE SUMMARY

This report details recent empirical findings from the `pilot_911_dv` research project, focusing on public safety operational dynamics in San Francisco during extreme wildfire smoke shocks (specifically the September 2020 "Orange Sky" episode).

Prior literature (e.g., Burkhardt et al., 2019; Kircheis, 2026) evaluates wildfire smoke primarily as a supply-side shock to police productivity or an outdoor environmental catalyst for physical aggression. Using absolute 911 call counts, these studies conclude that domestic violence does not respond to air pollution.

Our full-CAD law enforcement panel registry reveals a distinct operational reality. We uncover an econometric paradox: during peak smoke windows, absolute police dispatch volume does not surge—it undergoes a small contraction. However, remaining calls suffer a massive delay in dispatch queues. This report reconciles this pattern by detailing how compound environmental crises bottleneck centralized municipal 911 pipelines, creating a downward reporting bias for private domestic harm. It provides the empirical foundation and structural specifications for a complementary data trial to validate these mechanisms.

### II. MAIN WORKLOAD FINDINGS: THE DISPATCH PARADOX

Descriptive and fixed-effects evaluations across our full-CAD analysis (122,690 records under preferred Tier B specifications) demonstrate that severe smoke days are associated with a slight drop in absolute incident counts rather than an overall workload surge:

1. **Call Volume Contraction:** The daily mean call volume during the primary event window (**1,633.0 calls**) represents a contraction relative to both the pre-event window (**1,714.1 calls**) and the post-event window (**1,720.8 calls**). It remains statistically indistinguishable from seasonal baselines (1,634.5 calls).
    
2. **Subindex Decomposition:** Setting our multi-dimensional operational indices to a standardized baseline reveals a stark internal divergence across call attributes:
    
    - **Volume Subindex (-0.041 SD):** Slightly below seasonal baseline, confirming a physical retreat in ambient civic activity.
        
    - **Complexity Subindex (+0.044 SD):** Modestly elevated, showing that remaining calls were dispatch-intensive.
        
    - **Documentation Subindex (-0.039 SD):** Slightly depressed, indicating less frontline clerical activity.
        
    - **Geographic Subindex (+0.002 SD):** Perfectly neutral, ruling out spatial displacement across police sectors.
        
    - **Delay Subindex (+0.319 SD):** Highly elevated and statistically robust.
        

#### Interpreting the Queue Congestion Signal

While absolute counts shrank, the received-to-dispatch queue duration for remaining calls slowed significantly (+0.319 SD). Correcting for text-availability selection bias dropped our median panel delay from an uncorrected 21.3 minutes down to a true baseline of 3.8 minutes. However, the event-window elevation remained prominent. Because absolute street incidents dropped, this delay cannot be attributed to an undersupply of physical police units on the street. Instead, it points to a front-end processing constraint within the centralized communications infrastructure.

### III. EMPIRICAL RECONCILIATION: SILOED DATA PIPELINES

Our finding of a police volume contraction sits in apparent contradiction with public health literature. Regional analyses by the California Office of Environmental Health Hazard Assessment (OEHHA) establish that the concurrent smoke ($\text{AQI} > 150$) and extreme heatwave ($100^\circ\text{F}$) of September 2020 provoked an immediate, severe health shock. This combination drove up pediatric respiratory emergency department presentations and worsened cardiovascular hospitalizations across the San Francisco Bay Area.

This divergence is explained by the institutional segmentation of municipal 911 emergency streams:

```
                  [ Shared Centralized DEM Intake Queue ]
                       (Shared Human Gatekeepers)
                                   |
            +----------------------+----------------------+
            |                                             |
[ SFPD Law Enforcement CAD ]                  [ SFFD / EMS CAD Pipeline ]
     (Socrata ID: 2zdj-bwza)                     (Socrata ID: nuek-vuh3)
            |                                             |
• Absolute Volume Drops (-0.041 SD)          • Acute Respiratory Distress Surges
• Minor Street Disturbances Freeze           • Ambulance Requests Flood System
• Dispatch Delays Spike (+0.319 SD)          • System-Wide Triage Bottleneck
```

All emergency calls in San Francisco are received by a single, centralized public safety answering point managed by the Department of Emergency Management (DEM). Incoming requests are triaged by a shared pool of human call-takers before being split into isolated software pipelines.

Acute respiratory distress, heat exhaustion, and ambulance requests are routed to the **SFFD/EMS CAD Pipeline**, while law enforcement matters go to the **SFPD CAD Pipeline**. When an environmental crisis hits, a massive surge in medical emergency requests floods the shared front-end telecommunications intake.

As a result, call-takers become gridlocked by medical triage, and incoming police calls languish in the queue. This infrastructure bottleneck accounts for why our SFPD data captures a **+0.319 SD spike in dispatch delays** despite a drop in absolute law enforcement call counts.

### IV. METHODOLOGICAL INTERVENTION: SHARE VS. ABSOLUTE COUNTS

This structural bottleneck introduces a severe downward reporting bias for hidden, high-friction offenses like domestic violence. Kircheis (2026) treats absolute 911 volumes as a perfect mirror for real-world conflict, concluding that because absolute domestic violence call numbers did not rise during Seattle smoke days, pollution-induced aggression is strictly an outdoor phenomenon.

Our framework reveals the flaw in this assumption. When a toxic smoke plume forces a city into a mobility freeze, absolute call pipelines contract across the board, and the 911 system prioritizes life-saving medical dispatches. Looking only at absolute counts mismeasures private domestic harm.

By switching our primary dependent variable to **DV Share of Total CAD Activity**, we scale away these systemic infrastructure distortions. This approach enables us to detect shifts in interpersonal conflict hidden within a constrained public safety apparatus.

### V. TASK SPECIFICATION FOR AUTOMATED CODING AGENTS

To validate this mechanism and complete our project's measurement validity protocol, we will execute a complementary data trial incorporating the parallel SFFD/EMS dataset. The technical prompt below is formatted for deployment to automated coding agents.

#### START OF AGENT TASK PROMPT

Plaintext

```
CONTEXT & OBJECTIVE:
You are an automated data engineering and econometrics agent working on the pilot_911_dv research project. Your task is to ingest a parallel municipal open-data pipeline to construct a positive infrastructure control and a technical placebo check for our wildfire-smoke event panel. 

DATASETS TO MERGE & ANALYZE:
1. Primary Law Enforcement Dataset (Already Processed): SF Law Enforcement Dispatched Calls for Service (Closed), Socrata ID: 2zdj-bwza.
2. Target Complementary Dataset (To Download): SF Fire Department and EMS Dispatched Calls, Socrata ID: nuek-vuh3.

TEMPORAL ENVELOPE:
* Focal Analysis Window: August 1, 2020, through October 15, 2020 (76 continuous days).
* Focal Smoke Shock Event: September 10–14, 2020 (San Francisco Orange Sky Episode).

TECHNICAL INSTRUCTIONS:

Step 1: Data Ingestion & Schema Mapping
* Programmatically download the SFFD/EMS records for the designated 2020 temporal envelope via the DataSF Socrata API (`nuek-vuh3`).
* Map and verify the core architectural fields: In San Francisco, both SFPD and SFFD datasets inherit an identical unique 9-digit ID generated by the centralized DEM intake software. Isolate this identifier (labeled as `call_number` or `incident_number`).

Step 2: Descriptive Triage & Variable Construction
* Parse the categorical field `Call Type` within the SFFD/EMS dataset.
* Construct two daily time-series metrics aggregated at the city-date level:
    a) `total_daily_ems_calls`: Sum of all rows dispatched to Fire/EMS units.
    b) `medical_respiratory_calls`: Subsampled sum of rows where `Call Type` matches "Medical Incident", "Respiratory Distress", or "Alarms".

Step 3: Econometric Falsification & Placebo Testing
* Run an ordinary least squares (OLS) regression matching our baseline event-study specifications:
    Y_t = Alpha + Beta_1(Pre_Event_t) + Beta_2(Event_Window_t) + Beta_3(Post_Event_t) + DayOfWeek_Fixed_Effects + epsilon_t
* Execute this regression separately across three dependent variables (Y_t):
    1. Total Daily Law Enforcement Calls (from 2zdj-bwza)
    2. Total Daily EMS Calls (from nuek-vuh3)
    3. Medical Respiratory Calls (from nuek-vuh3)

Step 4: Output Requirements & Cross-Elastic Scissors Visualization
* Save the full regression coefficients table, including robust standard errors and R-squared metrics, to `output/tables/ems_reconciliation_regressions.csv`.
* Construct a dual-axis time-series line plot (the "Cross-Elastic Scissors Graph") covering August 15 to September 30, 2020:
    - Primary Y-Axis (Left): Total Daily Police CAD Call Volume.
    - Secondary Y-Axis (Right): Total Daily Medical Respiratory EMS Call Volume.
    - X-Axis: Calendar Date.
    - Overlay a vertical shaded bounding box highlighting the September 10–14 Event Window.
* Save the high-resolution visualization to `output/plots/scissors_infrastructure_control.png`.

CRITICAL INTERPRETATION GUARDRAIL:
All generated files, data dictionaries, and plot labels must adhere strictly to project vocabulary boundaries. Characterize dependent variables explicitly as "reported public calls for service" or "administrative dispatch records." Do not use causal terminology or phrase outcomes as "true medical or criminal incidence."
```

#### END OF AGENT TASK PROMPT