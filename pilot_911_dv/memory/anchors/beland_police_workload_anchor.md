# Beland Police Workload Anchor

## Source

PDF: local brainstorm file `beland ppt_260521_164810.pdf`

The deck is image-only. PyMuPDF found no extractable text, so the memory below is based on visual inspection of rendered pages.

Rendered pages are stored in:

`pilot_911_dv/memory/assets/beland_ppt_260521_rendered_pages/`

## Page-Indexed Memory

- **PDF page 1** shows the research question and literature motivation. The visible slide states that the paper studies short-term relationships between air pollution and police activity. It emphasizes that police officers often work outdoors and perform physically and cognitively demanding tasks. It lists possible channels through police activity, deployment and responsiveness, and crime or citizen interaction with law enforcement.
- **PDF page 2** shows data slides for police stops, crime, and 911 calls. Police-stop data are organized as area-day observations; 911 call data include total calls, police response time, and priority/non-priority call types.
- **PDF page 3** shows pollution measurement and the fixed-effects model. Pollution is based on 24-hour average PM2.5, matched to police districts or monitoring stations, with weather controls and area/time fixed effects.
- **PDF page 4** shows results for police stops and police units/officers. The visible tables indicate that higher pollution bins are associated with fewer total stops and fewer units/officers.
- **PDF page 5** shows results for geographic coverage and post-stop police actions. The visible geographic-coverage table indicates fewer districts or areas with stops under higher pollution bins.
- **PDF page 6** shows police responsiveness and crime outcomes. The visible response-time table indicates longer response times under higher pollution bins, while the crime table reports higher recorded crime outcomes under those bins.

## Anchor Takeaway

The deck is not only about whether pollution changes crime. Its strongest contribution for this project is that pollution can alter the **production of public safety**:

- deployment;
- officer availability;
- geographic coverage;
- response time;
- post-stop behavior;
- observed crime and 911 outcomes.

## Why This Matters For `pilot_911_dv`

The SF smoke-DV project should not treat reported DV-related calls as a pure behavioral outcome. Reported calls are produced through an emergency-response system. During severe wildfire smoke, the system may face:

- changed call demand;
- altered agency workload;
- slower or shifted response;
- shorter or less informative public notes;
- structured-code substitutions;
- different text availability and redaction patterns.

This motivates an **operational stress and measurement friction** design.

## Connection To Current NLP Work

The NLP supplement is valuable because it tests whether structured dispatch codes miss reported DV-related contexts under broad call types. The Orange Sky result suggests additional DV-related context is concentrated in `FIGHT NO WEAPON`, but the cross-window pattern still needs cautious interpretation because classification coverage and public text availability vary.

## Paper-Safe Framing

Use:

> Wildfire smoke may stress the emergency-response environment in which reported DV-related calls are documented and classified.

Do not use:

> The NLP results prove victim silence or police exhaustion.

The current evidence supports a measurement and workload hypothesis, not a definitive behavioral mechanism.
