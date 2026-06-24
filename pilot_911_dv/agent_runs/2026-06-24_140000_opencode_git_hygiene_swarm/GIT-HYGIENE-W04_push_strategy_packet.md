# GIT-HYGIENE-W04 Git Hygiene Packet

terminal_status: ready_for_reducer
model_used: opencode-go/kimi-k2.7-code
scope: Design a clean push strategy for GIT-HYGIENE-20260624-A that avoids pushing the historical large-file blobs currently present on `feature/loop-engineering-pilot`, and provide exact command templates for publishing future clean work without history mutation.
commands_run: |
  git log --oneline --decorate --all --max-count=30
  git remote -v
  git status --short --branch
  git ls-tree -r --long HEAD | Sort-Object

## Clean Push Strategy Summary

Current state:

- HEAD is on `feature/loop-engineering-pilot` at commit `f1fe8fa`.
- The only configured remote is `release-origin` pointing to `https://github.com/yuwen3756-hue/sf-wildfire-smoke-public-safety-release.git`.
- `release-origin/main` exists at `f55eaac` and is a much smaller, release-focused base.
- `release-origin/research-project-new-chat-bootstrap-skill` exists at `9e58f95`, demonstrating that narrow skill-only branches can already be pushed cleanly.
- `git ls-tree -r --long HEAD` shows many tracked blobs larger than GitHub's 100 MB limit, especially under:
  - `pilot_911_dv/source_data/socrata/sf_2zdj-bwza/`
  - `pilot_911_dv/source_data/socrata/sf_wg3w-h783/`
  - `pilot_911_dv/data/processed/`
  - `pilot_911_dv/data/raw/`
  - various experiment output CSVs and plots

Because of those historical blobs, a normal push of `feature/loop-engineering-pilot` to `release-origin` will be rejected. The safest path is therefore:

1. Do **not** push `feature/loop-engineering-pilot` as-is.
2. Use **standalone orphan branches** for narrow, transferable artifacts (e.g., a single skill, a single protocol, a clean release package).
3. Use **release branches cut from `release-origin/main`** for curated, review-ready work.
4. Keep raw/processed data and large generated artifacts **outside Git**; they are already archived in the local workspace and should be ignored, not pushed.
5. If the project ever needs a single clean long-lived branch that preserves the loop-engineering work, that requires **history rewrite** of the existing branch. History rewrite is out of scope for this planning stage and must have separate human approval.
6. For future large but legitimate versioned assets (e.g., rendered release diagrams under a few MB), Git LFS can be enabled on a clean branch **before** those files are added. LFS will not remove blobs already in history.

## Bucket Table

| path_or_pattern | current_git_status | recommended_bucket | confidence | reason | evidence_command |
|---|---|---|---|---|---|
| `feature/loop-engineering-pilot` | tracked branch with large historical blobs | `archive_outside_git` / `investigate_before_action` | high | Normal push is blocked by blobs >100 MB; do not push as-is. | `git ls-tree -r --long HEAD \| Sort-Object` |
| `release-origin/main` | clean remote branch at `f55eaac` | `commit_now` (use as base) | high | Smaller release base; use as parent for future release branches. | `git log --oneline --decorate --all --max-count=30` |
| `release-origin/research-project-new-chat-bootstrap-skill` | already-pushed orphan-style skill branch | `commit_now` (model to replicate) | high | Demonstrates narrow, clean branches can be published. | `git log --oneline --decorate --all --max-count=30` |
| `pilot_911_dv/source_data/socrata/**/*.json` | tracked large raw downloads in history | `archive_outside_git` | high | Multiple blobs exceed 100 MB; keep local only. | `git ls-tree -r --long HEAD -- pilot_911_dv/source_data/socrata/` |
| `pilot_911_dv/data/processed/*.csv` | tracked processed outputs in history | `archive_outside_git` | high | `micro_record_panel_hashed_no_text_v03_fullcad.csv` (~78 MB) and `sf_calls_classified.csv` (~47 MB) are sensitive/heavy. | `git ls-tree -r --long HEAD -- pilot_911_dv/data/processed/` |
| Future narrow skill/protocol package | not yet created | `commit_now` (as orphan branch) | medium | Cleanest way to publish isolated reusable artifacts. | n/a |
| Future release-ready code + docs | not yet created | `commit_now` (from `release-origin/main`) | medium | Curated branches avoid carrying experimental history. | n/a |

## Risk Notes

| risk_id | risk | affected_paths | recommended_guardrail |
|---|---|---|---|
| R1 | Accidentally pushing `feature/loop-engineering-pilot` and getting rejected or polluting remote history. | Entire branch | Never run `git push release-origin feature/loop-engineering-pilot`; use branch naming conventions that distinguish clean release branches. |
| R2 | A new clean branch accidentally inherits large blobs via an incorrect base commit. | Any future branch cut from `feature/loop-engineering-pilot` | Always branch from `release-origin/main` or use `--orphan`; verify with `git ls-tree -r --long HEAD` before pushing. |
| R3 | Future raw data or model outputs are committed and pushed again. | `pilot_911_dv/source_data/`, `pilot_911_dv/data/`, experiment outputs | Add/update `.gitignore` for `*.csv`, `*.json`, `*.zip`, `*.png` under data paths; run a pre-commit size check. |
| R4 | Git LFS is enabled after large files already exist, giving a false sense of a clean history. | Any large tracked blob | Only enable LFS on a clean branch before adding files; never rely on LFS to retroactively remove existing blobs. |
| R5 | History rewrite is attempted without a full backup, destroying local research context. | `feature/loop-engineering-pilot` | Mark all rewrite commands `DO_NOT_RUN_WITHOUT_SEPARATE_HUMAN_APPROVAL`; archive the branch pointer first. |

## Proposed Ignore Rules

| pattern | scope | reason | risk_if_wrong |
|---|---|---|---|
| `pilot_911_dv/source_data/**` | untracked and future files | Raw downloads belong outside Git; already cached locally. | Could lose a canonical source reference; mitigate with `metadata/source_references.json`. |
| `pilot_911_dv/data/raw/**` | untracked and future files | Row-level raw call data must not be published. | Privacy/rejection risk; high impact. |
| `pilot_911_dv/data/processed/**` | untracked and future files | Processed panels can be regenerated and may be large. | Reduces reproducibility unless code/metadata are committed; acceptable per project rules. |
| `pilot_911_dv/experiments/*/data/**` | untracked and future files | Experiment data folders are regenerable outputs. | None if scripts/metadata are committed. |
| `pilot_911_dv/experiments/*/plots/*.png` | untracked and future files | Plots are generated artifacts; keep only small release plots. | Reviewers may need some plots; release branches can add selected small plots explicitly. |
| `pilot_911_dv/agent_runs/**` | untracked and future files | Agent logs are workspace ephemera, not release artifacts. | None; logs remain local. |
| `pilot_911_dv/.runtime/**` | untracked and future files | Registry/runtime SQLite files are local indexes. | None; regenerate from code. |
| `trials/**` | untracked and future files | Historical trial directory contains heavy generated outputs. | None if reusable code is moved to `pilot_911_dv/src/`. |
| `.obsidian/workspace-*.json` | untracked and future files | Obsidian workspace state, not project content. | None. |
| `*.log`, `test_output.log` | untracked and future files | Test/build logs are ephemeral. | None. |

## Human Decisions Needed

| decision_id | question | options | recommended_default |
|---|---|---|---|
| D1 | Should `feature/loop-engineering-pilot` ever be pushed after a history rewrite, or abandoned in favor of clean orphan/release branches? | (a) Abandon and rebuild clean branches; (b) Schedule history rewrite with backup; (c) Leave unpublished indefinitely. | (a) Abandon and rebuild clean branches. |
| D2 | Which future artifacts should live in orphan branches vs. release branches from `release-origin/main`? | (a) Skills/protocols as orphan branches, curated releases from `main`; (b) Everything from `main`; (c) Everything as orphan branches. | (a) Skills/protocols as orphan branches, curated releases from `main`. |
| D3 | Should Git LFS be adopted for future release assets such as diagrams or small data extracts? | (a) Yes, on clean branches only; (b) No, keep all binaries out of Git; (c) Migrate historical files with LFS. | (a) Yes, on clean branches only, for files under a project-defined size threshold (e.g., 10 MB). |
| D4 | Where should the canonical local archive for raw/processed data live if not in Git? | (a) Local workspace only; (b) External encrypted storage; (c) Separate private repository. | (a) Local workspace only, with metadata documenting provenance. |

## Exact Command Templates

All commands below are read-only or safe branch-creation/push commands unless explicitly marked.

### Inspect current branch and large blobs (safe)

```powershell
git log --oneline --decorate --all --max-count=30
git remote -v
git status --short --branch
git ls-tree -r --long HEAD | Sort-Object
```

### List the largest blobs currently reachable from HEAD (safe)

```powershell
git rev-list --objects HEAD |
  git cat-file --batch-check='%(objecttype) %(objectname) %(objectsize) %(rest)' |
  Where-Object { $_ -match '^blob' } |
  ForEach-Object {
    $parts = $_ -split ' ', 4
    [PSCustomObject]@{ Size = [int64]$parts[2]; Path = $parts[3] }
  } |
  Sort-Object Size -Descending |
  Select-Object -First 30
```

### Start a clean release branch from `release-origin/main` (safe)

```powershell
git fetch release-origin
git checkout -b release/<YYYY-MM-DD>_<purpose> release-origin/main
# ... add only curated files ...
# git add <curated-paths>
# git commit -m "<message>"
git push -u release-origin release/<YYYY-MM-DD>_<purpose>
```

### Create a standalone orphan branch for a narrow transferable artifact (safe)

`git checkout --orphan` creates a new root commit; it does not rewrite existing history.

```powershell
git checkout --orphan <artifact-name>-<version>
git rm -rf .
# Copy in only the narrow artifact files
# git add <artifact-files>
# git commit -m "Add <artifact-name> <version>"
git push -u release-origin <artifact-name>-<version>
```

### Verify a branch has no large blobs before pushing (safe)

```powershell
$threshold = 100MB
git rev-list --objects HEAD |
  git cat-file --batch-check='%(objecttype) %(objectname) %(objectsize) %(rest)' |
  Where-Object { $_ -match '^blob' } |
  ForEach-Object {
    $parts = $_ -split ' ', 4
    if ([int64]$parts[2] -gt $threshold) {
      [PSCustomObject]@{ Size = [int64]$parts[2]; Path = $parts[3] }
    }
  } |
  Sort-Object Size -Descending
```

### Install a simple pre-push hook to block pushes containing large blobs (safe to create, but edits `.git/hooks`)

```powershell
$hook = @'
#!/bin/sh
# Block push if any blob in the pushed commits exceeds 100 MB
THRESHOLD=104857600
for commit in $(git rev-list $2 --not --all)
do
  git ls-tree -r -l $commit | awk -v t=$THRESHOLD '$4 > t {print $4, $5}' | while read size path
  do
    echo "ERROR: $path in $commit is $size bytes (>100 MB)"
  done
  git ls-tree -r -l $commit | awk -v t=$THRESHOLD '$4 > t {exit 1}' || exit 1
done
'@
$hook | Out-File -Encoding utf8 .git/hooks/pre-push
```

`DO_NOT_RUN_WITHOUT_SEPARATE_HUMAN_APPROVAL` — history-rewriting or destructive commands:

```powershell
# DO_NOT_RUN_WITHOUT_SEPARATE_HUMAN_APPROVAL
# Remove large blobs from existing history; rewrites all commits referencing them.
git filter-repo --strip-blobs-bigger-than 100M

# DO_NOT_RUN_WITHOUT_SEPARATE_HUMAN_APPROVAL
# Legacy equivalent of filter-repo; slower and riskier.
git filter-branch --force --index-filter 'git rm --cached --ignore-unmatch <path>' HEAD

# DO_NOT_RUN_WITHOUT_SEPARATE_HUMAN_APPROVAL
# Convert historical files to LFS; rewrites history and may still fail on remote size limits if not done correctly.
git lfs migrate import --include="*.csv,*.json,*.png,*.zip"

# DO_NOT_RUN_WITHOUT_SEPARATE_HUMAN_APPROVAL
# Force-push a rewritten branch; overwrites remote history.
git push --force-with-lease release-origin feature/loop-engineering-pilot

# DO_NOT_RUN_WITHOUT_SEPARATE_HUMAN_APPROVAL
# Force-push without lease; dangerous on shared branches.
git push --force release-origin feature/loop-engineering-pilot
```

## Recommendation

For immediate next steps, do not push `feature/loop-engineering-pilot`. Publish future work through one of the two safe patterns above: (1) orphan branches for narrow reusable artifacts, or (2) curated release branches cut from `release-origin/main`. Keep all raw data, processed panels, and large generated outputs local and ignored. If a unified clean history is ever required, treat history rewrite as a separate, explicitly approved migration with a full local backup first.
