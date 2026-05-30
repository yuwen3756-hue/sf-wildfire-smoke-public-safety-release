import subprocess, sys, os
os.chdir(r"c:\Users\zhuyw\OneDrive - Carleton University\RA_Topic")
result = subprocess.run(
    [sys.executable, "-u", "pilot_911_dv/src/run_unclassifiable_secondary_analysis.py"],
    capture_output=True, text=True
)
print("STDOUT:")
print(result.stdout)
print("STDERR:")
print(result.stderr)
print(f"Return code: {result.returncode}")
with open("_secondary_output.txt", "w") as f:
    f.write(result.stdout)
    f.write(result.stderr)