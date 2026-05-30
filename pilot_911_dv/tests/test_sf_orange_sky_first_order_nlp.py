#!/usr/bin/env python3
"""
Stage 1 smoke test runner for sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset.
Creates subdirectories and runs a small batch test.
"""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
EXPERIMENT_DIR = PROJECT_ROOT / "experiments" / "sf_2020-09-10_2020-09-15_orange-sky-first-order-nlp-dataset"


def ensure_dirs():
    """Ensure all required subdirectories exist."""
    subdirs = [
        "data/raw",
        "data/interim",
        "data/processed",
        "metadata",
        "outputs",
        "reports",
        "plots",
        "notebooks",
    ]
    for subdir in subdirs:
        path = EXPERIMENT_DIR / subdir
        path.mkdir(parents=True, exist_ok=True)
        print(f"  [OK] {subdir}")


def run_smoke_test():
    """Run the builder with small sample."""
    import subprocess
    
    script = PROJECT_ROOT / "pilot_911_dv" / "src" / "build_sf_orange_sky_first_order_nlp.py"
    cmd = [
        sys.executable,
        str(script),
        "--sample-size", "20",
        "--stage", "smoke",
        "--n-workers", "5",
    ]
    
    print("\n[Stage 1] Running smoke test...")
    result = subprocess.run(cmd, cwd=str(PROJECT_ROOT))
    return result.returncode == 0


def run_audit():
    """Run the audit script."""
    import subprocess
    
    script_nlp = PROJECT_ROOT / "pilot_911_dv" / "src" / "audit_sf_orange_sky_first_order_nlp.py"
    cmd_nlp = [sys.executable, str(script_nlp)]
    print("\n[Stage 2a] Running basic NLP audit...")
    result_nlp = subprocess.run(cmd_nlp, cwd=str(PROJECT_ROOT))
    
    script_auth = PROJECT_ROOT / "pilot_911_dv" / "src" / "audit_sf_orange_sky_first_order_authenticity.py"
    cmd_auth = [sys.executable, str(script_auth)]
    print("\n[Stage 2b] Running authenticity audit...")
    result_auth = subprocess.run(cmd_auth, cwd=str(PROJECT_ROOT))
    
    return (result_nlp.returncode == 0) and (result_auth.returncode == 0)


def main():
    print("=" * 70)
    print("SF Orange Sky First-Order NLP Dataset - Smoke Test Runner")
    print("=" * 70)
    
    # Stage 0: Ensure directories
    print("\n[Stage 0] Ensuring experiment directory structure...")
    ensure_dirs()
    
    # Stage 1: Run smoke test
    smoke_ok = run_smoke_test()
    if not smoke_ok:
        print("\n[ERROR] Smoke test failed!")
        return 1
    
    # Stage 2: Run audit
    audit_ok = run_audit()
    if not audit_ok:
        print("\n[ERROR] Audit failed!")
        return 1
    
    print("\n" + "=" * 70)
    print("All stages completed successfully!")
    print("=" * 70)
    return 0


if __name__ == "__main__":
    sys.exit(main())
