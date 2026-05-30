# Open Questions

## Pre-implementation

1. **Geographic dispersion subindex feasibility** — SF has ~10 police districts. With a 6-day event window, the district-hour cells may be too sparse for meaningful dispersion measurement. DeepSeek V4 Pro's recommendation on this point is awaited.

2. **Geographic dispersion at district-hour level** — At the district-hour unit, each cell is for a single district, so district-level dispersion is not measurable within a cell. Need clarity on whether dispersion should be measured by aggregating to day level or using a cross-district metric.

3. **Zero-call cells** — How should cells with zero calls contribute to the subindices? Should they be excluded (missing), treated as zero contributions, or handled with a special value?

4. **Timing data completeness** — Many records lack dispatch/onscene/close timestamps. The delay subindex must handle this missingness explicitly.

5. **Beland comparison matrix structure** — What specific columns should the Beland comparison matrix contain to align with the Beland framework's measures?

## Implementation questions to resolve with DeepSeek

_(to be completed after reading response)_