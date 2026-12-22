@echo off
setlocal
cd /d "%~dp0"
if not exist "app.py" (
    echo Copy this file into the Ain_Incident_Dashboard folder, next to app.py.
    goto failed
)
if not exist ".venv\Scripts\python.exe" (
    echo The existing .venv was not found. Complete dependency installation first.
    goto failed
)
if not exist "Ain_CNN.keras" (
    echo Ain_CNN.keras is missing from the project folder.
    goto failed
)
if not exist ".runtime" mkdir ".runtime"
if not exist ".runtime" goto failed
set "TEMP=%CD%\.runtime"
set "TMP=%CD%\.runtime"
set "PYTHONDONTWRITEBYTECODE=1"
echo.
echo Starting AIN Incident Dashboard...
echo Open http://127.0.0.1:8501 in your browser.
echo Keep this window open while using the app.
echo.
".venv\Scripts\python.exe" -c "import asyncio,sys; asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy()); from streamlit.web import cli; sys.argv=['streamlit','run','app.py','--server.address=127.0.0.1','--server.port=8501','--server.headless=true','--server.fileWatcherType=none','--browser.gatherUsageStats=false']; cli.main()"
if errorlevel 1 goto failed
exit /b 0
:failed
echo Startup failed. Check the message above.
pause
exit /b 1
