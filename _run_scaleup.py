#!/usr/bin/env python3
"""
Stage 3 Scale-Up Runner for SF Orange Sky First-Order NLP Dataset.
Executes the full classification pipeline.
"""

import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent

def main():
    print("=" * 70)
    print("SF Orange Sky First-Order NLP - Stage 3 Scale-Up")
    print("=" * 70)
    
    script = PROJECT_ROOT / "pilot_911_dv" / "src" / "build_sf_orange_sky_first_order_nlp.py"
    
    cmd = [
        sys.executable,
        str(script),
        "--stage", "full",
        "--n-workers", "10",
    ]
    
    print(f"\nExecuting: {' '.join(cmd)}")
    print("-" * 70)
    
    result = subprocess.run(cmd, cwd=str(PROJECT_ROOT))
    
    print("-" * 70)
    if result.returncode == 0:
        print("\n[SUCCESS] Scale-up completed successfully!")
    else:
        print(f"\n[ERROR] Scale-up failed with exit code: {result.returncode}")
    
    return result.returncode

if __name__ == "__main__":
    sys.exit(main())
