"""Quick test to verify the secondary analysis script can run."""
import subprocess, sys, os

os.chdir(r"c:\Users\zhuyw\OneDrive - Carleton University\RA_Topic")

# Run the script with output going to a file
with open("_secondary_log.txt", "w") as f:
    result = subprocess.run(
        [sys.executable, "pilot_911_dv/src/run_unclassifiable_secondary_analysis.py"],
        stdout=f, stderr=subprocess.STDOUT,
        cwd=r"c:\Users\zhuyw\OneDrive - Carleton University\RA_Topic",
        timeout=300
    )
    f.write(f"\nReturn code: {result.returncode}\n")
print(f"Done. Return code: {result.returncode}")