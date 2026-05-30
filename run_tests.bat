@echo off
cd /d "c:\Users\zhuyw\OneDrive - Carleton University\RA_Topic"
python -m pytest pilot_911_dv/tests/ -v
echo Exit code: %ERRORLEVEL%
