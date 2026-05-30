# SFFD/EMS Diagnostics Extension

This report extends the first SFFD/EMS reconciliation trial with internal diagnostics suggested by the external critique.

All outcomes remain administrative dispatch records or reported public calls for service, not incidence measures.

## Window Means

| window       | start_date   | end_date   |   n_days |   mean_police_reported_calls |   mean_ems_reported_calls |   mean_medical_respiratory_ems_reported_calls |   mean_ems_unit_response_rows |   mean_medical_respiratory_unit_response_rows |
|:-------------|:-------------|:-----------|---------:|-----------------------------:|--------------------------:|----------------------------------------------:|------------------------------:|----------------------------------------------:|
| pre_event    | 2020-08-01   | 2020-09-09 |       40 |                      1675.38 |                   378.85  |                                       319.35  |                        772    |                                       612.65  |
| event_window | 2020-09-10   | 2020-09-14 |        5 |                      1613    |                   348     |                                       299.4   |                        708.8  |                                       579.2   |
| post_event   | 2020-09-15   | 2020-10-15 |       31 |                      1721.19 |                   384.226 |                                       327.323 |                        779.71 |                                       629.129 |

## Incident Bundling Diagnostic

Fire/EMS records are unit-response rows. If the event window had more response rows per unique DEM `call_number`, that would be consistent with more bundled unit burden per logged incident.

| window       |   n_days |   mean_ems_calls |   mean_unit_response_rows |   mean_rows_per_call |   mean_p90_rows_per_call |   max_rows_per_call |   mean_unique_units_per_call |   mean_medical_respiratory_rows_per_call |
|:-------------|---------:|-----------------:|--------------------------:|---------------------:|-------------------------:|--------------------:|-----------------------------:|-----------------------------------------:|
| pre_event    |       40 |          378.85  |                    772    |              2.03259 |                        3 |                  26 |                      2.03259 |                                  1.91614 |
| event_window |        5 |          348     |                    708.8  |              2.0373  |                        3 |                  35 |                      2.0373  |                                  1.93356 |
| post_event   |       31 |          384.226 |                    779.71 |              2.02878 |                        3 |                  20 |                      2.02878 |                                  1.92187 |

## Hourly Saturation Shape

This table summarizes whether combined hourly administrative records flatten near a window-specific ceiling. It is descriptive only; actual 911 trunk-line saturation requires DEM switchboard data.

| window       | metric                 |   n_hours |     mean |       sd |   coefficient_of_variation |   p90 |    p95 |   max |   share_hours_at_95pct_of_window_max |
|:-------------|:-----------------------|----------:|---------:|---------:|---------------------------:|------:|-------:|------:|-------------------------------------:|
| pre_event    | combined_admin_rows    |       960 | 101.974  | 40.7262  |                   0.399379 | 152   | 165    |   237 |                           0.00104167 |
| pre_event    | combined_calls         |       960 |  85.5927 | 34.3412  |                   0.401216 | 127   | 136    |   183 |                           0.00208333 |
| pre_event    | ems_calls              |       960 |  15.7854 |  6.60235 |                   0.418256 |  24   |  27    |    39 |                           0.00104167 |
| pre_event    | ems_unit_response_rows |       960 |  32.1667 | 15.7447  |                   0.489474 |  52   |  61.05 |   111 |                           0.00104167 |
| pre_event    | police_calls           |       960 |  69.8073 | 29.4937  |                   0.422501 | 106   | 116    |   158 |                           0.00208333 |
| event_window | combined_admin_rows    |       120 |  96.7417 | 37.8019  |                   0.390751 | 142.1 | 152.1  |   177 |                           0.00833333 |
| event_window | combined_calls         |       120 |  81.7083 | 32.0754  |                   0.39256  | 120   | 126.05 |   159 |                           0.00833333 |
| event_window | ems_calls              |       120 |  14.5    |  6.0028  |                   0.413986 |  22   |  24    |    31 |                           0.00833333 |
| event_window | ems_unit_response_rows |       120 |  29.5333 | 13.7572  |                   0.465818 |  48.2 |  54    |    64 |                           0.0166667  |
| event_window | police_calls           |       120 |  67.2083 | 27.5217  |                   0.409498 |  96.3 | 107.2  |   139 |                           0.00833333 |
| post_event   | combined_admin_rows    |       744 | 104.204  | 40.8888  |                   0.39239  | 155   | 166.85 |   201 |                           0.0094086  |
| post_event   | combined_calls         |       744 |  87.7258 | 34.2224  |                   0.390106 | 126   | 136    |   180 |                           0.00403226 |
| post_event   | ems_calls              |       744 |  16.0094 |  6.74501 |                   0.421316 |  25   |  27    |    35 |                           0.00672043 |
| post_event   | ems_unit_response_rows |       744 |  32.4879 | 15.453   |                   0.475653 |  53   |  58    |    87 |                           0.00537634 |
| post_event   | police_calls           |       744 |  71.7164 | 29.3018  |                   0.408578 | 104   | 113    |   159 |                           0.00403226 |

## Weather Context

SFO NOAA daily temperatures provide a local ground-weather check for the suggested cooling/solar-shield mechanism. The September 5-9 heat-reference window is shown separately from the broader pre-event period.

| heat_reference_window    |   n_days |   mean_tmax_c |   mean_tmax_f |   max_tmax_c |   max_tmax_f |   mean_tmin_c |   mean_tmin_f |
|:-------------------------|---------:|--------------:|--------------:|-------------:|-------------:|--------------:|--------------:|
| pre_event                |       35 |       24.16   |       75.488  |         37.2 |        98.96 |       14.3771 |       57.8789 |
| sep_05_09_heat_reference |        5 |       30.78   |       87.404  |         38.9 |       102.02 |       16.08   |       60.944  |
| event_window             |        5 |       21.42   |       70.556  |         24.4 |        75.92 |       13.12   |       55.616  |
| post_event               |       31 |       26.2355 |       79.2239 |         35.6 |        96.08 |       14.6129 |       58.3032 |

## External-Data Limits

- Mobility-freeze claims require a mobility source and are not tested here.
- OEHHA, emergency-department, or hospital-utilization claims require external health data and are not tested here.
- Switchboard saturation cannot be verified from CAD records alone because unanswered or dropped calls do not create CAD rows.
