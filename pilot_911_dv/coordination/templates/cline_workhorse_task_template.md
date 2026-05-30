# Cline Workhorse Task Template

## Role

You are Cline, the workhorse implementer. Execute only the narrow task below.
Use the existing project structure and avoid broad refactors.

## Task

`<one-sentence task>`

## Context Files

- `pilot_911_dv/memory/knowledge_graph.md`
- `pilot_911_dv/memory/milestones/INDEX.md`
- `<file_1>`
- `<file_2>`
- `<file_3>`

## Required Changes

1. `<change_1>`
2. `<change_2>`
3. `<change_3>`

## Constraints

- Do not expose full raw call-note text or exact addresses.
- Do not duplicate reusable raw data outside `source_data/`.
- Use descriptive language: reported calls, observed counts, consistent with.
- Avoid unsupported causal phrases such as smoke caused, treatment effect, or
  DV incidence.
- Use dollar-sign math delimiters in Markdown.
- Do not edit memory files unless the task explicitly asks for a milestone or
  knowledge-graph update.

## Validation

Run:

```powershell
C:\Users\zhuyw\anaconda3\python.exe -m pytest pilot_911_dv/tests/
C:\Users\zhuyw\anaconda3\python.exe pilot_911_dv/src/check_project_harness.py
```

If a test fails, stop and report:

- failing command;
- failing test or error;
- likely cause;
- smallest proposed fix.
