from __future__ import annotations

import json

from conftest import AGENT_RUNS_ROOT, EXPERIMENTS_ROOT, PROJECT_ROOT, SOURCE_DATA_ROOT


REQUIRED_AGENT_RUN_FILES = {
    "README.md",
    "prompt.md",
    "actions.md",
    "files_changed.md",
    "validation.md",
    "open_questions.md",
}


def test_project_rule_documents_exist():
    required = [
        PROJECT_ROOT.parent / "AGENTS.md",
        PROJECT_ROOT / "AGENT_RUNS.md",
        PROJECT_ROOT / "EXPERIMENTS.md",
        PROJECT_ROOT / "SOURCE_DATA.md",
        EXPERIMENTS_ROOT / "INDEX.md",
        AGENT_RUNS_ROOT / "INDEX.md",
        SOURCE_DATA_ROOT / "INDEX.md",
    ]
    missing = [str(path) for path in required if not path.exists()]
    assert not missing, f"Missing project convention docs: {missing}"


def test_agent_run_folders_have_required_log_files():
    run_dirs = [path for path in AGENT_RUNS_ROOT.iterdir() if path.is_dir()]
    assert run_dirs, "Expected at least one agent run folder"
    offenders: list[str] = []
    for run_dir in run_dirs:
        present = {path.name for path in run_dir.iterdir() if path.is_file()}
        missing = REQUIRED_AGENT_RUN_FILES - present
        if missing:
            offenders.append(f"{run_dir.name}: missing {sorted(missing)}")
    assert not offenders, "; ".join(offenders)


def test_experiment_folders_have_config_and_metadata_layout():
    experiment_dirs = [path for path in EXPERIMENTS_ROOT.iterdir() if path.is_dir()]
    assert experiment_dirs, "Expected at least one experiment folder"
    offenders: list[str] = []
    for experiment_dir in experiment_dirs:
        required_paths = [
            experiment_dir / "README.md",
            experiment_dir / "config.json",
            experiment_dir / "data" / "raw",
            experiment_dir / "data" / "interim",
            experiment_dir / "data" / "processed",
            experiment_dir / "metadata",
            experiment_dir / "plots",
            experiment_dir / "notebooks",
        ]
        missing = [str(path.relative_to(PROJECT_ROOT)) for path in required_paths if not path.exists()]
        if missing:
            offenders.append(f"{experiment_dir.name}: missing {missing}")
            continue
        config = json.loads((experiment_dir / "config.json").read_text(encoding="utf-8"))
        assert config.get("experiment_id") == experiment_dir.name
        assert config.get("start_date") in experiment_dir.name
        assert config.get("end_date") in experiment_dir.name
    assert not offenders, "; ".join(offenders)


def test_source_data_cache_layout_initialized():
    required_dirs = [
        SOURCE_DATA_ROOT / "socrata",
        SOURCE_DATA_ROOT / "epa_aqi",
        SOURCE_DATA_ROOT / "socrata" / "sf_2zdj-bwza",
        SOURCE_DATA_ROOT / "epa_aqi" / "daily_aqi_by_county",
    ]
    missing = [str(path.relative_to(PROJECT_ROOT)) for path in required_dirs if not path.exists()]
    assert not missing, f"Missing source-data cache directories: {missing}"
