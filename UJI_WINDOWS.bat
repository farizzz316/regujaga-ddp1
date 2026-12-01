@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -m unittest discover -s tests -v
) else (
    where py >nul 2>nul
    if errorlevel 1 (
        python -m unittest discover -s tests -v
    ) else (
        py -m unittest discover -s tests -v
    )
)
set "rc=%errorlevel%"
pause
exit /b %rc%
