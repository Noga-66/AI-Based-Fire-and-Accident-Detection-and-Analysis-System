@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    py -3.12 -m venv .venv || python -m venv .venv || goto failed
)
if not exist ".venv\ain_ready" (
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto failed
    echo installed > ".venv\ain_ready"
)
".venv\Scripts\python.exe" -m streamlit run app.py --server.address localhost --browser.gatherUsageStats false
if errorlevel 1 goto failed
exit /b
:failed
echo Please check the errors above. Use 64-bit Python 3.12 and an internet connection for setup.
pause
