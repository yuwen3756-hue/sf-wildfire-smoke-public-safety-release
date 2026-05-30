# PDF Text Extract: RA_2026 - DV Measure vs Beland PPT.pdf

- Source: `C:\Users\zhuyw\OneDrive - Carleton University\RA_Topic\pilot_911_dv\Brainstorms\20260526\RA_2026 - DV Measure vs Beland PPT.pdf`
- Generated UTC: 2026-05-27T00:33:38.395197+00:00
- Pages extracted: 25 of 25

## Page 1

已思考 3m 44s
The core difference is: your DV measure is a dependent-variable construction
problem, while the prof’s Beland ppt is mainly an identification/design template using
air-pollution shocks to study policing, crime, and general 911 demand.
1. What your DV measure is
Your measure is something like:
So the intellectual contribution is measurement: can we identify reported DV more
accurately than standard dispatch-code categories alone? This is close to Leslie &
Wilson’s approach, but potentially richer. In their appendix, they emphasize that call-for-
service descriptions are not uniformly coded across cities, so researchers must infer which
calls are likely DV-related; they observe individual calls with date, time, and a brief
description. 
 Their city terms include labels like “domestic,”
“domestic violence,” “family fight,” “domestic disturbance,” “dv,” and exclusions such as
Seattle’s “not dv” cases. 
DV_911 = reported domestic-violence-related 911/CAD calls, identified from
structured dispatch fields plus unstructured call notes.
1-s2.0-S0047272720301055-mmc1
1-s2.0-S0047272720301055-mmc1
RA_2026
分享

## Page 2

But your version is sharper because you are not only using dispatch categories. You are
trying to use the raw 911/CAD notes to recover hidden DV cases that might be coded as
“disturbance,” “family problem,” “threat,” “noise,” “well-being check,” etc. Your earlier
research plan explicitly framed this as using raw unstructured fields like San Francisco’s
call_type_original_notes  to identify DV incidents that structured codes may miss.
So your measure should be described as:
That caveat is important because 911 calls reflect reporting behavior. A rise in calls could
mean more violence, greater willingness or opportunity to report, more third-party reporting,
or some combination. Your own research notes also emphasize this incidence-versus-
help-seeking issue and the danger of false positives in administrative dispatch data.
2. What the prof’s Beland ppt is doing
The Beland ppt is not primarily about measuring domestic violence. It is about air
pollution as a shock to police activity and public-safety outcomes.
From the visible slides, the research question is: how do short-term air-pollution shocks
affect police activity, deployment/responsiveness, crime, and citizen engagement with law
enforcement. The slides use LAPD police stops, area-day crime data, and area-day 911
calls. For 911, the key variables are total calls for service, police response time, and
priority vs. non-priority calls, not DV-specific calls. 
The empirical design in the slides uses EPA AirNow PM2.5 pollution measures,
categorized into NOAA-style bins: normal, “unhealthy for sensitive groups,” and “unhealthy
or higher.” The fixed-effects model uses area fixed effects, time fixed effects, and weather
controls such as temperature, precipitation, and wind speed. 
The conclusion slide is especially important: high-pollution days lead to fewer police
stops, fewer officers conducting stops, slower 911 response times, and more 911
calls. The interpretation is that air pollution both reduces enforcement capacity and
increases demand for police services. 
So the prof’s framework is:
chatlog_1
A text-enhanced measure of reported domestic violence / DV-related emergency
help-seeking, not true domestic violence incidence.
Gemini_Deep_Research_1
beland ppt_260521_164810
beland ppt_260521_164810
beland ppt_260521_164810
Pollution shock → police capacity / public-safety demand / general 911 calls /
crime outcomes.

## Page 3

Your framework is:
3. Side-by-side difference
Dimension
Your DV 911 measure
Prof’s Beland ppt idea
Main object
Domestic violence reporting / help-seeking
Police activity, crime, response
time, total 911 demand
Role of 911 data
Core DV outcome
One broad public-safety
outcome
Type of 911
measure
Narrow, DV-specific, text-enhanced
Aggregate: total calls, priority
calls, non-priority calls,
response time
Key innovation
Better classification of DV using structured
codes + notes
Causal identification using
PM2.5 pollution shocks
Treatment / shock
Not inherent in the measure; needs to be
attached, e.g. wildfire smoke, pollution,
policy, stock shock
Air pollution categories:
“unhealthy for sensitive
groups,” “unhealthy or higher”
Interpretation
Reported DV, not true DV incidence
Public demand for policing and
police supply/capacity
Mechanism
Household stress, co-presence, violence
escalation, reporting constraints
Officer performance,
deployment, citizen calls,
enforcement capacity
Unit of analysis
Starts from individual CAD rows; can
aggregate to hour/day/tract
Area-day panel
Main risk
Misclassification and reporting bias
Confounding pollution with
weather, mobility, crime
seasonality
4. The best way to connect them
The strongest framing is not “my project is different from the prof’s.” It is:
Shock → text-identified DV-related 911 calls.

## Page 4

That is, you can borrow the empirical skeleton from the prof:
But define 
 as:
1. Code-only DV calls
2. Text-only / hidden DV calls
3. Combined code + text DV calls
4. Non-DV 911 calls as a comparison outcome
5. Total 911 calls, to align with the prof’s original outcome
This gives you a clean contribution:
That is a much more distinctive research angle than simply running “pollution on total 911
calls” again.
The prof’s pollution paper gives us a causal-shock architecture. My project
replaces the broad 911 outcome with a better, DV-specific, text-enhanced 911
outcome.
Y
​ =
it
β
​PollutionShock
​ +
1
it
X
​γ +
it
′
α
​ +
i
δ
​ +
t
ϵ
​
it
Y
​
it
Existing pollution/policing work shows that pollution changes total 911 demand and
police capacity. We ask whether pollution or wildfire-smoke shocks affect a hidden,
high-stakes category inside 911 demand: domestic violence. We further test whether
unstructured CAD notes reveal effects that structured dispatch codes miss.
来源
来源

## Page 5

已思考 27s
You should not frame this as “my DV measure versus the professor’s idea.” Since you
are his RA and potentially coauthoring, frame it as:
That makes the connection collaborative rather than competitive.
Best framing
The clean connection is:
In the Beland ppt, the research architecture is already there: pollution is the shock; police
stops, crime, police responsiveness, and 911 calls are outcomes. The slides include
outcomes such as total 911 calls, priority calls, non-priority calls, and police response time,
and the conclusion suggests that high-pollution days are linked to fewer police stops,
slower 911 response, and more 911 calls. 
Your contribution is to say:
That is the bridge.
The three-layer connection
Layer 1: Professor’s core design
His design is:
This is the empirical backbone. It gives you the treatment variable, fixed-effects logic, and
the public-safety setting.
We are extending the professor’s pollution–policing framework into a more
specific household-safety outcome: domestic violence 911 reporting, measured
more accurately with CAD text.
Beland’s existing project studies how air pollution affects public safety systems:
police stops, officer deployment, response time, crime, and total 911 calls. Our
RA extension asks whether the same type of environmental shock also affects a
hidden, high-stakes category within 911 demand: domestic violence.
beland ppt_260521_164810
Total 911 calls are too broad. If pollution increases general emergency demand,
we need to know whether it also increases domestic violence-related emergency
demand. But DV is often misclassified in structured dispatch codes, so we use
unstructured CAD notes to build a better DV measure.
Pollution shock → police behavior / crime / 911 demand

## Page 6

Layer 2: Your RA contribution
Your contribution is:
This matters because Leslie and Wilson show that domestic-violence call descriptions are
not uniformly coded across cities, so researchers must infer likely DV calls using terms like
“domestic,” “domestic disturbance,” “family fight,” “dv,” and related labels.
 They also observe individual calls with date, time, brief
description, and sometimes geographic information, which is exactly the kind of high-
frequency administrative structure your project needs. 
Layer 3: Joint paper contribution
The joint paper becomes:
That is a strong coauthored paper because it combines his identification strength with your
measurement/data-construction work.
How to say it to him
You could say:
That sounds collaborative and directly tied to his agenda.
The paper framing
A good working title/frame would be:
Or more econometric:
Improve the outcome variable by identifying DV-related 911 calls using structured
codes plus unstructured call notes.
1-s2.0-S0047272720301055-mmc1
1-s2.0-S0047272720301055-mmc1
Do environmental shocks affect domestic violence reporting, and can
unstructured 911/CAD notes reveal effects that standard dispatch categories
miss?
I think the natural way to connect my DV measure with your pollution-policing project is
to treat domestic violence as a specific, under-measured component of 911 demand.
Your slides already show that pollution affects police activity, responsiveness, and total
911 calls. My RA contribution would be to go inside the 911 call data and construct a
more accurate DV-related outcome using both structured dispatch codes and
unstructured CAD notes. Then we can test whether pollution or wildfire-smoke shocks
increase reported DV, whether the effect is visible in code-only measures, and whether
call notes uncover hidden DV cases that standard categories miss.
Visible Disasters, Invisible Harm: Air Pollution, 911 Call Notes, and Domestic
Violence Reporting

## Page 7

The abstract-level pitch:
Why this is a good RA/coauthor contribution
Your role is not just “collecting data.” It is a real research contribution:
1. Measurement contribution: Build a better DV outcome from CAD notes.
2. Substantive contribution: Move from total 911 demand to household violence / help-
seeking.
3. Identification contribution: Apply his pollution-shock framework to a sensitive
hidden outcome.
4. Validation contribution: Compare code-only DV, text-only DV, combined DV, total
911 calls, and non-DV calls.
The most important sentence is:
That is the right way to frame the connection.
Air Pollution, Emergency Response, and Domestic Violence: Evidence from Text-
Enhanced 911 Calls
This project builds on evidence that short-run air-pollution shocks affect policing and
911 demand. We ask whether these shocks also affect domestic violence-related
emergency reporting. Because DV is frequently hidden within broad dispatch
categories such as disturbances, family problems, threats, and welfare checks, we
construct a text-enhanced measure of DV using structured CAD fields and unstructured
call notes. We then estimate the effect of pollution or wildfire-smoke shocks on code-
only DV calls, text-identified DV calls, and total 911 calls.
We are not replacing the professor’s idea; we are refining one outcome inside it.
来源
来源
The 21.31% Missingness Barrier: Your earlier diagnostics 
revealed that public text notes are completely missing or 
blank for 78.69% of the 2020 dataset. A perfect, human-
level AI classifier can still only extract insights from the 
21.31% of rows where text actually exists.
Here should we consider the distribution of the text-based 
call? If they are even or not may impact the final results

## Page 8

已思考 15s
Yes. You must consider the distribution of text-available calls. With only 21.31% of
rows having usable public notes, the key question is not just “can AI classify the text?” but:
If text availability is uneven, the text-based DV measure may be selected and could distort
the final result.
The core issue
A perfect classifier only solves classification error conditional on text existing. It does
not solve selection into having text.
So the causal object becomes ambiguous:
That distinction is crucial.
What you should check
You need a missingness / selection audit before using the text-based DV measure as the
main outcome.
The most important diagnostic is:
where 
 if the CAD row has nonblank public notes.
Then check whether this indicator varies by:
Dimension
Why it matters
Date / event window
If notes are less available during wildfire smoke days, the shock
may mechanically suppress text-detectable DV
Hour of day
DV calls often have strong evening/night patterns
Day of week
DV and 911 reporting differ between weekdays/weekends
Call type / dispatch code
If only certain call types receive notes, text-DV may overrepresent
some categories
Which calls get text notes, and is note availability correlated with the shock, DV
status, dispatch code, time, neighborhood, priority, or reporting process?
Are we measuring the effect of the shock on domestic violence reporting,
or the effect of the shock on the subset of calls where public notes happen to be
available?
TextAvailable
​ =
i
1
TextAvailable
​ =
i
1

## Page 9

Dimension
Why it matters
Priority level
Serious calls may have more notes, biasing toward severe
incidents
Police district / neighborhood
Spatial missingness could confound pollution exposure
Disposition / response
outcome
If notes are more common for calls with police response, you may
measure police-processing behavior
DV-code status
If known DV-coded calls are more or less likely to have notes, text
classification is selected
The most important regression
Run this first:
Then richer versions:
If  is large or significant, then the shock changes note availability itself, which is
dangerous. It means the wildfire/pollution event may affect your measurement pipeline, not
just DV reporting.
How it affects your final results
There are three possible cases.
Case 1: Text availability is stable and balanced
This is the best case.
If the 21.31% text-available rows are distributed smoothly across time, geography, call type,
and shock exposure, then the text sample may still be useful. You can say:
Then text-enhanced DV can be credible as a supplementary or main outcome.
Case 2: Text availability is uneven but predictable
For example, notes may be more common for high-priority calls or certain call types. This is
not fatal, but you should adjust.
TextAvailable
​ =
it
βShock
​ +
t
α
​ +
dow
α
​ +
hour
α
​ +
district
ϵ
​
it
TextAvailable
​ =
it
βShock
​ +
t
γCallType
​ +
i
δPriority
​ +
i
α
​ +
dow
α
​ +
hour
α
​ +
district
ϵ
β
Although public notes are only available for 21.31% of calls, note availability is not
differentially related to the shock window after conditioning on time, geography, and call
characteristics.

## Page 10

Possible solutions:
1. Control for text availability predictors
2. Use inverse probability weighting
3. Report results separately by note-availability strata
4. Use code-only DV as the full-sample baseline and text-DV as an augmentation
The framing becomes:
Case 3: Text availability changes exactly during the shock
This is the dangerous case.
Suppose public notes drop during Sept 10–14, 2020, or become concentrated in only
certain dispatch categories. Then a fall or rise in text-identified DV could be a
documentation artifact.
In that case, you should not use text-DV alone as the main outcome. You should use:
Do not treat blank notes as non-DV
This is the biggest methodological trap.
A row with missing notes is not:
It is:
So the classifier outcome should not be coded like this:
That would mechanically undercount DV in the 78.69% missing-note sample.
Instead, separate the two concepts:
and
The text measure is not a complete DV measure. It is a high-precision measure within a
selected subset of calls.
Full-sample structured DV codes as the primary outcome, and text-enhanced DV
as a validation / discovery layer.
“No DV language found.”
“No text observed.”
DV Text
​ =
i
0
when notes are blank
TextAvailable
​i
DV Text
​ ∣
i
TextAvailable
​ =
i
1

## Page 11

Then report:
1. Text availability rate
2. DV share among text-available calls
3. Code-based DV rate in full sample
4. Code + text-enhanced DV rate in the observable text sample
5. Bounds or sensitivity analysis for the missing-text sample
Best outcome structure for your paper
I would suggest four DV measures:
Measure
Sample
Purpose
Code-only DV
Full sample
Main comparable baseline
Text-only DV
Text-available rows only
Measures hidden DV language
Code-or-text DV
Text-available rows only
Best classification within observable
notes
Augmented DV
Full sample
Code-only for no-text rows, code-or-text
for text rows
The fourth one is useful but must be carefully described:
This avoids throwing away 78.69% of the data while still using text where available.
What I would tell the professor
Frame it like this:
The key sentence:
So yes: the distribution of text-based calls is central. It may determine whether the text-
enhanced DV measure is a main result, a robustness check, or a measurement appendix.
For rows without public notes, classification relies only on structured dispatch fields.
For rows with public notes, classification uses both structured fields and text.
The 21.31% note availability rate creates a missingness barrier. Before treating the
NLP-based DV measure as an outcome, we need to audit whether public note
availability is balanced across time, location, dispatch category, priority, and the
wildfire-smoke window. If note availability is stable, the text field can improve DV
measurement. If note availability is selected, we should use code-only DV as the full-
sample baseline and text-enhanced DV as a robustness, validation, or hidden-case
discovery measure.
The AI classifier solves classification conditional on observed text; it does not
solve selection into text observability.

## Page 12

I saved the web-AI hook prompt here:
web_ai_discussion_hook_2026-05-22_053231.md. 
give your suggestions according to the new progress of 
these uploaded attachments. Give your insights for what's 
the next for this research on my side
已思考 20s
Your current progress is good, but the project has now moved into a measurement-and-
identification cleanup stage, not a “claim the result” stage.
The best next framing is:
The uploaded audit reaches the same conclusion: the experiment is “promising but
provisional,” and the current package should be revised before external use because the
placebo distribution is small, the canonical event registry is incomplete, and some report
language overstates rarity. 
1. My view of the web-AI hook prompt
The hook prompt is strong. It correctly forces reviewers to treat the outcome as reported
calls for service, not true DV incidence, and it asks for methodological critique rather than
prose polishing. 
We have a promising pilot signal: acute, visually salient wildfire-smoke episodes
may coincide with temporary changes in reported domestic-related 911 calls. But
before this becomes a paper result, we need to prove the pattern is not a data
artifact, calendar artifact, general call-volume artifact, or text-missingness artifact.
codex_senior_final_audit_2026-0…
web_ai_discussion_hook_2026-05-…
codex_senior_final_au…
文件
codex_senior_final_au…
文件
memo.md
文件
report.pdf
PDF
web_ai_discussion_ho…
文件
06_sf_historical_smoke…
文件
07_codex_senior_final…
文件

## Page 13

But I would slightly sharpen it. Right now, the prompt asks many good questions, but it may
let web AIs give generic advice. I would divide the reviewer task into three stricter roles:
Role A: Identification reviewer
Ask whether the current smoke design can identify anything beyond descriptive event-time
patterns.
Role B: Measurement reviewer
Ask whether combined DV, direct DV, notes-DV, RO/legal-protection calls, and DV share
should be treated as separate outcomes.
Role C: Artifact/data auditor
Ask whether the registry/report/notebook/plots are reproducible from one source of truth.
Your hook already mentions the core threats: incomplete registry, only 38 placebo
windows, complicated negative controls, overclaiming language, COVID context, county-
level AQI, weather, and CAD-note redaction. 
 The
improvement is to make each web-AI reviewer attack only one layer at a time, otherwise
they may give broad but shallow feedback.
2. The main research insight from the new attachments
Your project is no longer simply:
It is more subtle:
That is a much better research idea because your observed 2020 pattern is not simply an
increase. The memo says the September 2020 event had a V-score of 2.1205, a
combined-DV drop of about 6.1%, a rebound of about 12.2%, and 10.5% of placebo
windows exceeded the event V-score. 
 That means the pattern is suggestive, but
not rare enough to claim strong statistical abnormality.
So your key mechanism should not be “smoke causes DV.” It should be:
This fits your data better than a simple violence-incidence story.
3. The biggest immediate blocker
The first thing to fix is not the model. It is the canonical event registry.
web_ai_discussion_hook_2026-05-…
Wildfire smoke → DV calls
Acute visible smoke shock → temporary disruption in domestic-related help-
seeking/reporting → possible post-event rebound
memo
During acute visible smoke events, reported domestic-related calls may
temporarily fall because help-seeking is disrupted, then rebound afterward as
delayed reporting occurs.

## Page 14

The audit says historical_event_registry.csv  has missing values for pre-event mean,
event mean, post-event mean, drop percentage, rebound percentage, V-score, and
percentile for five of six events, while the written report gives V-scores for all six.
That is a serious reproducibility problem. Even if the numbers are recoverable elsewhere,
the source-of-truth artifact is not reliable. On your side, this should be treated as a hard
stop:
Your next instruction to the coding agent should be:
4. The second blocker: the placebo design is too thin
The V-score is useful as a diagnostic, but not enough as a primary statistic. With only 38
rolling placebo windows, percentile claims are coarse. The audit notes that one placebo
window equals roughly 2.6 percentile points, and the maximum placebo V-score is above
all target smoke events. 
So your next move is to keep V-score, but demote it:
Add three supplements:
1. Matched day-of-week placebo windows
Compare event windows only to placebo windows with the same weekday
composition.
2. Holiday-aware placebo windows
Exclude or flag Labor Day, Thanksgiving-adjacent days, major holidays, and unusual
civic events.
3. Permutation/event-start placebo
Randomly assign pseudo-event starts within smoke season and possibly within the
full year, then recompute drop/rebound.
The question becomes:
That is more convincing than a simple rolling placebo distribution.
codex_senior_final_audit_2026-0…
No further substantive interpretation until registry, report, memo, plots, and
notebook all agree.
Rebuild historical_event_registry.csv  as the only event-level source of truth.
Every report table, memo number, plot label, and audit check must be generated from
that file or from the same upstream event-summary object.
codex_senior_final_audit_2026-0…
V-score = descriptive screening statistic, not final inference statistic.
Does the V-shape survive when fake events are forced to have the same calendar
structure as the real event?

## Page 15

5. The third blocker: negative controls are not clean enough yet
Your report seems to want a clean story: DV drops but negative controls do not. The audit
says the actual numbers are more complicated. For November 2018, combined DV fell, but
total calls, theft, noise, and suspicious calls also fell; for September 2020, combined DV
and RO calls fell/rebounded, but traffic and theft moved too. 
This means you should not frame the evidence as:
Frame it as:
The next empirical step is to build a relative outcome design:
and maybe:
Not necessarily exactly that formula, but the idea is to ask:
That directly addresses the negative-control problem.
6. The missingness issue should become its own appendix/table
Your earlier 21.31% text availability concern is now even more important. The memo
explicitly lists redaction and suppressed notes as a limitation, saying sensitive calls with
suppressed notes are flagged but the true number of suppressed DV-related calls is
unknown. 
So on your side, create a Text Availability and Selection Audit with these outcomes:
Then test whether text availability changes around smoke events. If text notes are less
available during the event window, then notes-based DV can mechanically fall even if
actual DV reporting does not.
codex_senior_final_audit_2026-0…
“The effect is DV-specific.”
September 2020 is not a simple across-the-board collapse in all calls, but some
non-DV categories also move, so domestic-specificity remains a hypothesis
requiring stronger tests.
DV Share
​ =
t
​
TotalCalls
​t
DV Calls
​t
DomesticSpecificIndex
​ =
t
DV Calls
​ −
t
w
​Traffic
​ −
1
t
w
​Theft
​ −
2
t
w
​Noise
​
3
t
Do domestic-related calls move differently from the citywide call environment?
memo
TextAvailable
​i
NotesDV ∣
i
TextAvailable
​ =
i
1
SuppressedSensitive
​i

## Page 16

This is crucial because your text-enhanced DV measure is only credible if the text-
observable sample is not differentially selected around the shock.
7. Stay in San Francisco for now
Do not expand to Dallas/Austin yet. The senior audit explicitly recommends delaying
Dallas/Austin until the SF recurrence framework is stable, because the immediate
bottleneck is internal validity and measurement clarity, not cross-city sample size.
I agree. If you expand now, you will multiply unresolved problems:
different CAD coding systems;
different text-field availability;
different redaction regimes;
different smoke exposure measurement;
different police response systems;
different seasonal patterns.
The better path is:
8. What you should do next, in order
Step 1: Repair the research artifact pipeline
Ask the coding agent to produce one canonical event-summary table with:
event label;
start/end dates;
duration;
AQI metrics;
pre/event/post means for every outcome;
drop percentage;
rebound percentage;
V-score;
percentile;
placebo exceedance share;
number of valid placebo windows;
missingness/text-availability diagnostics.
Then make the report, memo, plots, and audit read from that table.
Step 2: Split outcomes cleanly
Do not keep “combined DV” as the only headline outcome. Use this hierarchy:
codex_senior_final_audit_2026-0…
Make SF airtight as a pilot. Then use Dallas/Austin only after the measurement
pipeline and placebo design are locked.

## Page 17

Outcome
Purpose
Total CAD calls
Citywide emergency demand
Direct DV
Full-sample structured DV baseline
Notes-DV
Text-discovered DV, conditional on text availability
Combined DV
Augmented reported-DV measure
RO/legal-protection calls
Specific domestic/legal help-seeking
DV share of total calls
Domestic-specificity test
Negative controls
General mobility/reporting comparison
Text availability
Measurement artifact test
This will make the paper much more credible.
Step 3: Upgrade exposure data
County-level AQI is acceptable for pilot discovery, but not for stronger design. The audit
recommends station-level PM2.5, visibility, temperature, wind, and heat.
Prioritize in this order:
1. station-level PM2.5;
2. visibility/smoke salience;
3. wind direction and speed;
4. temperature/heat;
5. day-of-week and holidays;
6. COVID mobility for 2020 specifically.
The big conceptual distinction is:
Your mechanism may be more about salience/reporting disruption than biological pollution
exposure.
Step 4: Improve placebo logic
Use four placebo designs:
1. rolling wildfire-season placebo;
2. matched weekday-composition placebo;
3. same-calendar-date placebo across years;
codex_senior_final_audit_2026-0…
PM2.5 exposure is not the same as visible orange-sky salience.

## Page 18

4. non-smoke matched-weather placebo.
Only if the 2020/2017/2018 events remain upper-tail across several placebo designs
should you strengthen the language.
Step 5: Prepare a professor-facing update
Your professor probably does not need every technical detail yet. The message should be:
That is a mature RA framing.
9. My bottom-line recommendation
Your next research milestone should be called something like:
Not “final report,” not “causal analysis,” and not “paper draft.”
The v2 package should answer four questions:
1. Are the event-level numbers reproducible from one canonical registry?
2. Is the V-shape robust to better placebo designs?
3. Is the domestic-related pattern different from total CAD and non-DV controls?
4. Is notes-based DV biased by text availability or redaction around smoke events?
Once those four are answered, then you can decide whether this becomes:
a measurement paper;
a wildfire-smoke/DV reporting paper;
a section inside your professor’s pollution-policing project;
or a pilot appendix motivating a stronger multi-city design.
We found a suggestive recurrence pattern, but we are treating it as a pilot. The next
stage is to repair the event registry, improve placebo design, add exposure/weather
controls, and separate total calls, direct DV, notes-DV, RO calls, and DV share. The key
hypothesis is not simply that smoke increases DV, but that acute visible smoke may
disrupt domestic-related help-seeking during the event and produce delayed reporting
afterward.
SF Smoke-DV Measurement Validity Pack v2
来源
来源
here is the new reports after addressing the reproductive 
issues. Next, what's the trials should be supplemented 
report.html
文件

## Page 19

已思考 28s
Now that the reproducibility issue is addressed, the next phase should be falsification and
stress testing. The new report is cleaner: it defines the outcome as reported calls for
service, uses EPA county PM2.5 AQI to define smoke events, computes a V-score for
drop-then-rebound patterns, and compares against 38 rolling placebo windows with
negative-control call categories. 
The trials to supplement should answer one question:
Priority 1: Measurement-validity trials
1. Text-availability / redaction selection trial
This is the most important supplement.
Your combined DV measure uses structured direct DV calls plus notes-derived
domestic/legal-protection flags. The report defines Combined DV, Direct DV, and RO/legal-
protection calls separately, with notes-derived fields playing a role in the combined and RO
measures. 
So you need to test whether note availability itself changes during smoke events.
Run event-window comparisons for:
Outcome
Purpose
text_available_rate
Are public notes less available during smoke?
suppressed_note_rate
Are sensitive/redacted notes more common during
smoke?
notes_dv_rate_given_text
Does text-based DV rise/fall only among observable
notes?
direct_dv_rate_full_sample
Full-sample baseline not dependent on notes
combined_dv_rate
Final augmented measure
The key regression:
report
Does the smoke-event V-shape survive when we attack it from measurement,
placebo, negative-control, exposure, and confounding angles?
report
TextAvailable
​ =
it
βSmokeEvent
​ +
t
γX
​ +
it
α
​ +
dow
α
​ +
district
ϵ
​
it

## Page 20

If text availability drops during smoke windows, then a drop in notes-DV could be a
measurement artifact, not a reporting pattern.
2. Outcome decomposition trial
Do not rely only on Combined DV. Report the same event-window/V-score table for:
1. Total CAD calls
2. Direct DV
3. Notes-only DV
4. RO/legal-protection calls
5. Combined DV
6. DV share of total CAD
7. Non-DV negative controls
This is essential because the current report already claims that Direct DV and RO
sometimes co-move, especially in higher-V-score events. 
 That claim should be
supported by a formal table, not only plots.
Priority 2: Specificity trials
3. Domestic-specificity trial against negative controls
The report uses traffic, theft, alarm, noise, suspicious person, and welfare calls as negative
controls. 
 The next step is to formally test whether DV moves differently from
those categories.
Use a stacked category-day regression:
where  is call category. The coefficient on 
 tells you whether
domestic-related calls move differently from non-DV categories.
Also compute:
If Combined DV falls but total CAD falls similarly, the story is general call suppression. If
DV share changes, the story becomes more domestic-specific.
4. Cumulative catch-up trial
This is directly tied to your mechanism.
If the smoke event suppresses reporting temporarily and calls rebound afterward, then
cumulative calls over the full pre/event/post window may be close to normal. If smoke
increases true incidents, cumulative calls may rise.
report
report
Y
​ =
ct
β
​Smoke
​ ×
1
t
Domestic
​ +
c
α
​ +
c
α
​ +
t
ϵ
​
ct
c
Smoke
​ ×
t
Domestic
​c
DV Share
​ =
t
​
TotalCAD
​t
DV Calls
​t

## Page 21

Compute:
Window
Interpretation
Event-only drop
Temporary suppression
Post-event rebound
Delayed reporting
Event + post cumulative total
Catch-up vs true net increase
Event + 14-day post cumulative DV share
Domestic-specific delayed reporting
This trial can distinguish:
That is a stronger mechanism test than the V-score alone.
Priority 3: Placebo and inference trials
5. Matched day-of-week placebo trial
The current report uses 38 rolling placebo windows from August 1 to October 15. 
That is useful, but thin.
Supplement with placebo windows matched on:
same event duration;
same day-of-week composition;
same month or wildfire-season segment;
exclusion of real smoke days;
exclusion or flagging of holidays.
This matters because DV and 911 calls are highly day-of-week sensitive. A 3-day event
starting Tuesday is not comparable to a 3-day placebo starting Friday.
6. Same-calendar-date placebo trial
For each real event, compare the same calendar dates in other non-smoke years.
For example:
This tests whether the pattern is just seasonal or holiday-related.
“Calls disappeared”
from
“Calls were delayed.”
report
Sept 10–15, 2020 vs Sept 10–15 in 2017, 2018, 2019, 2021, 2022, etc., excluding
smoke-contaminated windows.

## Page 22

7. V-score specification sensitivity trial
Keep the V-score, but show it is not fragile.
Recalculate V-score under:
Sensitivity
Values
Pre-baseline window
7, 14, 21, 30 days
Post-rebound window
3, 7, 14, 30 days
Smoothing
none, 3-day, 7-day
Smoke event definition
AQI > 75, >100, >150
Clean-gap rule
no gap, 1-day gap, 2-day gap
Outcome scale
levels, normalized levels, IHS, share of total
The report currently uses 14-day pre-event normalization in the glossary, while the
methodology mentions 30-day pre/post windows. 
 That is not necessarily wrong,
but the sensitivity table should make the window logic transparent.
Priority 4: Exposure and mechanism trials
8. Exposure-definition trial
County-level PM2.5 AQI is a good pilot source, but the report itself lists AQI coarseness as
a limitation because county-level exposure ignores neighborhood microclimates. 
Supplement with multiple exposure definitions:
1. EPA county AQI event indicator
2. Continuous daily PM2.5 AQI
3. AQI bins: moderate / unhealthy for sensitive groups / unhealthy / very unhealthy
4. Station-level PM2.5 if available
5. NOAA/METAR visibility
6. HRRR smoke or satellite smoke plume indicator
7. wind speed and wind direction
This matters because your mechanism may be visible/salient smoke, not only biological
PM2.5 exposure.
9. Lag-structure trial
Test event time dynamically:
report
memo

## Page 23

You need to know whether calls move:
before smoke starts;
same day;
1–3 days after;
after smoke clears;
only after the visual/salience peak.
A true smoke-linked reporting disruption should not strongly appear before the smoke
window, except perhaps if public warnings precede visible smoke.
10. Visibility versus pollution trial
This is a high-value mechanism test.
Create separate indicators for:
Condition
Interpretation
High PM2.5 + low visibility/orange sky
Salient visible disaster
High PM2.5 + normal visibility
Invisible pollution exposure
Low PM2.5 + low visibility/weather
Visual disruption not smoke-specific
If the V-shape is strongest under visible smoke, your mechanism is likely help-
seeking/reporting disruption. If it is strongest under invisible PM2.5, the mechanism may
be more physiological or stress-related.
Priority 5: Confounding trials
11. Weather-control trial
Add daily controls for:
temperature;
heat index;
precipitation;
wind speed;
humidity;
day-of-week;
holiday;
school day / non-school day if available.
Y
​ =
t
​β
​1[RelativeDay =
k=−14
∑
21
k
k] + FE + ϵ
​t

## Page 24

This is especially important because heat is a known violence confounder, and wind is
related to smoke transport.
12. COVID-era trial
The September 2020 event is central, but it occurred during COVID-era mobility disruption.
The report explicitly lists COVID-era baseline conditions as a limitation. 
Run versions:
1. Exclude 2020 entirely and test whether 2017/2018 still show the pattern.
2. Estimate 2020 separately and label it “COVID-era case study.”
3. Add mobility proxies if available: SafeGraph, Google mobility, transit use, OpenTable,
or workplace presence.
4. Compare September 2020 smoke days to nearby non-smoke COVID days.
The goal is to avoid letting the 2020 story carry the whole paper.
Priority 6: Reporting-system trials
13. Priority and response-time trial
If SF CAD contains priority or response/disposition variables, test:
priority distribution;
response time;
cancellation rate;
officer-initiated vs citizen-initiated calls;
duplicate call rate.
If smoke affects emergency-system processing, not just public reporting, you may see
changes in priority mix or response behavior.
This would connect directly back to the professor’s broader policing/911 framework.
14. Hour-of-day trial
Aggregate calls by hour or time block:
Time block
Why
morning
school/work routines
afternoon
household co-presence
evening
high DV reporting period
late night
high-risk domestic period
memo

## Page 25

If the drop is concentrated in certain hours, that gives mechanism evidence about phone
access, co-presence, or delayed reporting.
What I would ask the coding agent to implement next
Use this as the next task list:
1. Build an event-level robustness table with one row per event and one column per
outcome.
2. Add text-availability and redaction diagnostics around every event.
3. Add DV-share-of-total-CAD as a formal outcome.
4. Add matched day-of-week and same-calendar-date placebo windows.
5. Add V-score sensitivity over pre/post windows, smoothing choices, and AQI
thresholds.
6. Add stacked negative-control regressions to test domestic-specificity.
7. Add cumulative event+post totals to test delayed reporting versus net decline.
8. Add weather and visibility controls.
9. Separate 2020 COVID-era results from non-2020 recurrence results.
10. Produce one “minimum credible evidence” table: baseline result, placebo
p/exceedance, negative-control comparison, text-missingness check, and window
sensitivity.
My bottom-line advice
The next report should not be another prettier narrative report. It should be a robustness
matrix.
Your current report already says the three higher V-score events are October 2017,
November 2018, and September 2020, while September 2017, October 2020, and
August–September 2021 do not show the same V-shaped structure. 
 The next
question is whether that division survives these trials.
The most important supplement is:
If the pattern survives those three, you will have something worth showing the professor as
a credible pilot finding.
report
A text-missingness + negative-control + matched-placebo robustness package.
来源
来源
