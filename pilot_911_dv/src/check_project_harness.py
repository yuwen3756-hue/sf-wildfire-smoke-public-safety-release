"""Lightweight project harness checks for coordination handoffs."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = PROJECT_ROOT.parent
EXPERIMENTS_ROOT = PROJECT_ROOT / "experiments"
AGENT_RUNS_ROOT = PROJECT_ROOT / "agent_runs"
SOURCE_DATA_ROOT = PROJECT_ROOT / "source_data"
COORDINATION_ROOT = PROJECT_ROOT / "coordination"
MEMORY_ROOT = PROJECT_ROOT / "memory"

REQUIRED_AGENT_FILES = {
    "README.md",
    "prompt.md",
    "actions.md",
    "files_changed.md",
    "validation.md",
    "open_questions.md",
}

REQUIRED_EXPERIMENT_PATHS = [
    "README.md",
    "config.json",
    "data/raw",
    "data/interim",
    "data/processed",
    "metadata",
    "plots",
    "notebooks",
]

FORBIDDEN_MD_DELIMITERS = re.compile(r"\\\(|\\\)|\\\[|\\\]")
FORBIDDEN_CAUSAL_PHRASES = [
    "smoke caused",
    "treatment effect",
    "causal impact",
    "effect of smoke on dv",
    "dv incidence fell",
    "dv incidence rose",
]
REVIEWER_TEXT_PATTERNS = [
    "research_memo.md",
    "results_overview.html",
    "experiments/*/memo.md",
    "experiments/*/report.md",
    "experiments/*/*.html",
    "experiments/*/notebooks/*.ipynb",
]


def rel(path: Path) -> str:
    return str(path.relative_to(REPO_ROOT))


def scan_project_docs(errors: list[str]) -> None:
    required = [
        REPO_ROOT / "AGENTS.md",
        PROJECT_ROOT / "PROJECT_RULES.md",
        PROJECT_ROOT / "MEMORY.md",
        PROJECT_ROOT / "COORDINATION.md",
        PROJECT_ROOT / "skills.md",
        PROJECT_ROOT / "AGENT_RUNS.md",
        PROJECT_ROOT / "EXPERIMENTS.md",
        PROJECT_ROOT / "SOURCE_DATA.md",
        COORDINATION_ROOT / "templates" / "codex_final_audit_template.md",
        COORDINATION_ROOT / "templates" / "antigravity_coordination_template.md",
        COORDINATION_ROOT / "templates" / "cline_workhorse_task_template.md",
        COORDINATION_ROOT / "templates" / "reviewer_package_checklist.md",
    ]
    for path in required:
        if not path.exists():
            errors.append(f"Missing coordination document: {rel(path)}")


def scan_memory_system(errors: list[str]) -> None:
    required = [
        MEMORY_ROOT / "README.md",
        MEMORY_ROOT / "knowledge_graph.md",
        MEMORY_ROOT / "shared_webai_memory.md",
        MEMORY_ROOT / "anchors" / "beland_police_workload_anchor.md",
        MEMORY_ROOT / "milestones" / "INDEX.md",
    ]
    for path in required:
        if not path.exists():
            errors.append(f"Missing memory document: {rel(path)}")
    if MEMORY_ROOT.exists():
        milestone_files = [
            path for path in (MEMORY_ROOT / "milestones").glob("*.md")
            if path.name != "INDEX.md"
        ] if (MEMORY_ROOT / "milestones").exists() else []
        if not milestone_files:
            errors.append("Memory system has no milestone notes")
        for path in sorted(MEMORY_ROOT.rglob("*.md")):
            text = path.read_text(encoding="utf-8", errors="ignore")
            if FORBIDDEN_MD_DELIMITERS.search(text):
                errors.append(f"{rel(path)} contains forbidden Obsidian math delimiters")
            lower = text.lower()
            forbidden_note_markers = [
                "call_type_original_notes",
                "call_type_final_notes",
                "classification_text",
                "public_call_text",
            ]
            for marker in forbidden_note_markers:
                if marker in lower:
                    errors.append(f"{rel(path)} contains raw-note column marker: {marker}")


def scan_agent_runs(errors: list[str]) -> None:
    for run_dir in sorted(path for path in AGENT_RUNS_ROOT.iterdir() if path.is_dir()):
        present = {path.name for path in run_dir.iterdir() if path.is_file()}
        missing = REQUIRED_AGENT_FILES - present
        if missing:
            errors.append(f"{rel(run_dir)} missing agent-run files: {sorted(missing)}")


def scan_experiments(errors: list[str]) -> None:
    for experiment_dir in sorted(path for path in EXPERIMENTS_ROOT.iterdir() if path.is_dir()):
        for required_path in REQUIRED_EXPERIMENT_PATHS:
            if not (experiment_dir / required_path).exists():
                errors.append(f"{rel(experiment_dir)} missing {required_path}")
        config_path = experiment_dir / "config.json"
        if config_path.exists():
            try:
                config = json.loads(config_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                errors.append(f"{rel(config_path)} is invalid JSON: {exc}")
                continue
            if config.get("experiment_id") != experiment_dir.name:
                errors.append(f"{rel(config_path)} experiment_id does not match folder name")


def iter_reviewer_text_files() -> set[Path]:
    files: set[Path] = set()
    for pattern in REVIEWER_TEXT_PATTERNS:
        files.update(path for path in PROJECT_ROOT.glob(pattern) if path.is_file())
    return files


def scan_reviewer_text(errors: list[str]) -> None:
    for path in sorted(iter_reviewer_text_files()):
        text = path.read_text(encoding="utf-8", errors="ignore")
        if path.suffix.lower() in {".md", ".ipynb"} and FORBIDDEN_MD_DELIMITERS.search(text):
            errors.append(f"{rel(path)} contains forbidden Obsidian math delimiters")
        lower = text.lower()
        for phrase in FORBIDDEN_CAUSAL_PHRASES:
            if phrase in lower:
                errors.append(f"{rel(path)} contains forbidden phrase: {phrase}")


def scan_source_data(errors: list[str]) -> None:
    for subdir in ["socrata", "epa_aqi"]:
        if not (SOURCE_DATA_ROOT / subdir).exists():
            errors.append(f"Missing source-data directory: {rel(SOURCE_DATA_ROOT / subdir)}")


def main() -> int:
    errors: list[str] = []
    scan_project_docs(errors)
    scan_memory_system(errors)
    scan_agent_runs(errors)
    scan_experiments(errors)
    scan_reviewer_text(errors)
    scan_source_data(errors)

    if errors:
        print("Project harness check: FAIL")
        for error in errors:
            print(f"- {error}")
        return 1

    print("Project harness check: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
