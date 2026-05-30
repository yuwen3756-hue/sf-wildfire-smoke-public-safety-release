from __future__ import annotations

import subprocess
import sys

from conftest import PROJECT_ROOT


def test_coordination_docs_exist():
    required = [
        PROJECT_ROOT / "COORDINATION.md",
        PROJECT_ROOT / "coordination" / "README.md",
        PROJECT_ROOT / "coordination" / "templates" / "codex_final_audit_template.md",
        PROJECT_ROOT / "coordination" / "templates" / "antigravity_coordination_template.md",
        PROJECT_ROOT / "coordination" / "templates" / "cline_workhorse_task_template.md",
        PROJECT_ROOT / "coordination" / "templates" / "reviewer_package_checklist.md",
        PROJECT_ROOT / "src" / "scaffold_agent_run.py",
        PROJECT_ROOT / "src" / "check_project_harness.py",
    ]
    missing = [str(path.relative_to(PROJECT_ROOT)) for path in required if not path.exists()]
    assert not missing, f"Missing coordination scaffold files: {missing}"


def test_coordination_docs_define_all_three_agents():
    text = (PROJECT_ROOT / "COORDINATION.md").read_text(encoding="utf-8").lower()
    for agent in ["codex", "antigravity", "cline"]:
        assert agent in text


def test_project_harness_script_passes():
    result = subprocess.run(
        [sys.executable, str(PROJECT_ROOT / "src" / "check_project_harness.py")],
        cwd=PROJECT_ROOT.parent,
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
