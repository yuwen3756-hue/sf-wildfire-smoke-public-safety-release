# Prompt / User Intent

The user reviewed Antigravity's 2020 smoke extension outputs and raised two issues:

1. The plots are counter-intuitive: high AQI days coincide with fewer total and DV-related 911 calls.
2. The data-management workflow is inefficient: each experiment appears to download and store raw source files again inside the experiment folder.

Coordinator interpretation:

- The counter-intuitive result should be treated as a reporting/mobility warning, not as evidence that smoke lowers DV incidence.
- Future experiments should use a shared `source_data/` cache for reusable raw downloads, with experiment folders storing derived outputs and source pointers.
