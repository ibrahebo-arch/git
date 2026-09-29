@echo off
cd /d "%~dp0"
python -c "import pandas, openpyxl" 2>nul || python -m pip install pandas openpyxl
python check_dump_daily.py %*
echo.
pause
