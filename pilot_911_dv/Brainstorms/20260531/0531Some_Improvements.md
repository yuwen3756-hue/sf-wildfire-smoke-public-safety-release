## Section 10: Reviewer Verification Checklist

  

### Before Running

  

- [ ] Verify Conda environment or pip packages are installed (`environment.yml` / `requirements.txt`).

- [ ] Confirm the release package is at the expected path.

- [ ] Run `python src/check_release_outputs.py` to verify file integrity.

- [ ] Run `C:\\Users\\zhuyw\\anaconda3\\python.exe pilot_911_dv/src/check_project_harness.py` for project-level checks.

- [ ] Run `C:\\Users\\zhuyw\\anaconda3\\python.exe -m pytest pilot_911_dv/tests/` to verify test suite.

%% My manual check: this section has two paths are my local path, which can't be replicated to others %%

## Section 5: Aggregation and Denominator Tiers

### Daily District-Day Aggregation Logic

The historical panel is built at the **supervisor-district × day** level:

1. CAD records are assigned to supervisor districts 1–11.
2. Call counts, classification flags, and timing metrics are aggregated per district-day.
3. AQI daily median is merged from EPA county-level data (uniform across all 11 districts).
4. Event-window indicators are assigned based on known wildfire-smoke date ranges.
5. Time fixed effects: day-of-week (Monday–Sunday) and month-year indicators.

### Timing Metrics

- **Received-to-Dispatch** (median + winsorized at 95th percentile)
- **Dispatch-to-On-Scene** (median + winsorized)
- **Received-to-Close** (median + winsorized)

### On-View Rate

Records flagged `On-View Initiated Calls` are officer-initiated rather than citizen-reported. The on-view rate is computed as `onview_calls / total_calls` per district-day.

### Denominator Tiers (Workload Sensitivity)

Four tiers test sensitivity to administrative/on-view records:

| Tier | Description | Exclusions |
|---|---|---|
| **A** | Full v0.3 baseline | None |
| **B** (preferred) | Exclude PASSING CALL records | 32,651 on-view admin records |
| **C** | Exclude admin_passing_call subclass | 32,792 records |
| **D** (strict) | Exclude admin + on-view + transport | 38,823 records |

See `report/01_full_cad_classification_and_workload_report.md` Section 5 for details.


%% My thoughts: This section has no any code snippets. Also, it doesn't introduce how to use the four types of data in section 2. How to merge them? This part should give an intuitive way to show. Especially what's the V2 looks like, and what's the V3 improved from the V2? I don't think our hybrid-NLP strategy is common in econ area, so we should give more details here for how to construct it and how it works. Especially, how the pipeline of using Deepkseek v4 flash doing the classification? Is that a deterministic way? Can and how it can be reused to others? The ideal way is that it is supposed to be using any api key to use the pipeline, and the workflow should illustrate clearly how to control the uncertainty, what's the determined, and what's not. We should minimize the uncertainty of LLM here.  %%


## Section 7: Workload Index v3 Reconstruction

### Overview

The Workload Index v3 is a composite measure that combines five subindices:

1. **Volume** — Raw call count per district-day
2. **Complexity** — Share of high-discretion calls (welfare check, mental health, suspicious, noise, civil standby)
3. **Delay** — Median received-to-dispatch time
4. **Documentation** — Share of records with narrative text available
5. **Geographic** — Shannon entropy of call distribution across districts

Each subindex is standardized to zero mean and unit variance across the full study window, then the composite is computed as the equally-weighted mean of the five subindices.

See `report/01_full_cad_classification_and_workload_report.md` Section 6 for the full results table.

### Key Finding

The composite workload index for the September 2020 Orange Sky event window under Tier B (preferred) is **+0.057 SD**, within the $\pm 0.5$ SD noise band. This indicates no detectable surge in composite police workload during the focal smoke event as measured by public CAD data.

%% My thoughts: Here I see an issue of not telling details for how to build this index, it lacks details, and what's the code to calculate that.  %%

%% My thoughts for Section 8: Looks better than others. But still some issues of background knowledge, give more introduce for how to link this to our reports. I find this is very weak in the whole notebook, the reviewers are interested in the code implementation details and what's the sections and why it's important. So you have to think hard for how to draw a more clearer pic, and let the reviewers know the topic in the shortest time.  %%