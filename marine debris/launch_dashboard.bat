@echo off
title Marine Debris Detection Dashboard
echo ============================================================
echo   Launching Marine Debris Detection and Monitoring System
echo   NOAA / Hydrographic Acoustic AI Pipeline
echo ============================================================
echo.

cd /d "%~dp0"

:: 1. Check if the Marine Debris AI backend is ALREADY running and healthy on port 8000
powershell -NoProfile -Command "try { $r = Invoke-RestMethod -Uri 'http://127.0.0.1:8000/health' -TimeoutSec 2 -ErrorAction Stop; if ($r.backend -eq 'running') { exit 0 } else { exit 1 } } catch { exit 1 }" >nul 2>&1
if %ERRORLEVEL% EQU 0 goto server_running

:: 2. Port is not healthy. Clear any stale or foreign process occupying port 8000
echo [INFO] Ensuring port 8000 is clean and available...
powershell -NoProfile -Command "Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue }" >nul 2>&1
ping 127.0.0.1 -n 2 >nul

echo [INFO] Starting Autonomous Sonar Backend Server...
start /min "Marine Debris Backend" python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000

echo [INFO] Initializing model and acoustic neural cache...
set attempts=0

:check_loop
ping 127.0.0.1 -n 2 >nul
set /a attempts+=1
powershell -NoProfile -Command "try { $r = Invoke-RestMethod -Uri 'http://127.0.0.1:8000/health' -TimeoutSec 2 -ErrorAction Stop; if ($r.backend -eq 'running') { exit 0 } else { exit 1 } } catch { exit 1 }" >nul 2>&1
if %ERRORLEVEL% EQU 0 goto server_ready
if %attempts% LSS 15 goto check_loop

echo [WARN] Backend initialization took longer than expected. Continuing...
goto open_browser

:server_running
echo [INFO] Marine Debris AI backend is already running and healthy on port 8000.
goto open_browser

:server_ready
echo [INFO] Model loaded and primed successfully!

:open_browser
echo [INFO] Opening Dashboard in your web browser...
start http://127.0.0.1:8000/

echo.
echo ============================================================
echo   Dashboard is LIVE at: http://127.0.0.1:8000/
echo   Autonomous Sonar AI pipeline ready for real-time scans.
echo   To stop the server anytime, run stop_dashboard.bat
echo ============================================================
ping 127.0.0.1 -n 3 >nul
