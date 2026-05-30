@echo off
REM Check experiment outputs first
python "c:\Users\zhuyw\OneDrive - Carleton University\RA_Topic\_check_outputs.py" > "c:\Users\zhuyw\OneDrive - Carleton University\RA_Topic\_output_status.txt" 2>&1
echo Check output status written to _output_status.txt

REM Run the scale-up
python "c:\Users\zhuyw\OneDrive - Carleton University\RA_Topic\_run_scaleup.py" > "c:\Users\zhuyw\OneDrive - Carleton University\RA_Topic\_scaleup_log.txt" 2>&1
echo Scale-up log written to _scaleup_log.txt
