# Stage 3 Scale-Up Runner for SF Orange Sky First-Order NLP Dataset
# Run with: .\\_run_scaleup.ps1

$PYTHON = "C:\Users\zhuyw\anaconda3\python.exe"
$SCRIPT = "c:\Users\zhuyw\OneDrive - Carleton University\RA_Topic\pilot_911_dv\src\build_sf_orange_sky_first_order_nlp.py"
$CHECK_SCRIPT = "c:\Users\zhuyw\OneDrive - Carleton University\RA_Topic\_check_outputs.py"

Write-Host "=" * 70
Write-Host "SF Orange Sky First-Order NLP - Stage 3 Scale-Up"
Write-Host "=" -ForegroundColor Cyan
Write-Host ""

$ErrorActionPreference = "Continue"

# Run the scale-up
Write-Host "[1/2] Running classification scale-up..." -ForegroundColor Yellow
& $PYTHON $SCRIPT --stage full --n-workers 10

$scaleupExit = $LASTEXITCODE

Write-Host ""
Write-Host "[2/2] Checking outputs..." -ForegroundColor Yellow
& $PYTHON $CHECK_SCRIPT

Write-Host ""
Write-Host "=" * 70
if ($scaleupExit -eq 0) {
    Write-Host "[SUCCESS] Scale-up completed!" -ForegroundColor Green
} else {
    Write-Host "[ERROR] Scale-up failed with exit code: $scaleupExit" -ForegroundColor Red
}
Write-Host "=" * 70
