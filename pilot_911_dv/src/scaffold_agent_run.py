"""Create a timestamped agent-run folder with standard log files."""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
AGENT_RUNS_ROOT = PROJECT_ROOT / "agent_runs"
REQUIRED_FILES = [
    "README.md",
    "prompt.md",
    "actions.md",
    "files_changed.md",
    "validation.md",
    "open_questions.md",
]


def slugify(value: str) -> str:
    cleaned = []
    for char in value.strip().lower():
        if char.isalnum():
            cleaned.append(char)
        elif char in {" ", "-", "_"}:
            cleaned.append("_")
    slug = "".join(cleaned).strip("_")
    while "__" in slug:
        slug = slug.replace("__", "_")
    return slug or "session"


def build_file_content(filename: str, run_id: str, agent: str, label: str) -> str:
    title = filename.removesuffix(".md").replace("_", " ").title()
    if filename == "README.md":
        return (
            f"# {run_id}\n\n"
            f"- **Agent:** {agent}\n"
            f"- **Label:** {label}\n"
            "- **Status:** Initialized\n"
            "- **Purpose:** Fill in before implementation or audit begins.\n"
        )
    return f"# {title}\n\n- Run: `{run_id}`\n- Status: Initialized\n"


def create_agent_run(agent: str, label: str) -> Path:
    timestamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
    run_id = f"{timestamp}_{slugify(agent)}_{slugify(label)}"
    run_dir = AGENT_RUNS_ROOT / run_id
    run_dir.mkdir(parents=True, exist_ok=False)
    for filename in REQUIRED_FILES:
        content = build_file_content(filename, run_id, agent, label)
        (run_dir / filename).write_text(content, encoding="utf-8")
    return run_dir


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent", required=True, choices=["codex", "antigravity", "cline"])
    parser.add_argument("--label", required=True, help="Short task label for the folder name.")
    args = parser.parse_args()
    run_dir = create_agent_run(args.agent, args.label)
    print(run_dir)


if __name__ == "__main__":
    main()
