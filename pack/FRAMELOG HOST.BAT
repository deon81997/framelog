@echo off
rem FRAMELOG HOST.BAT - double-click: FRAMELOG's host tools in your web browser (app\flgui.py).
rem Finds Python 3, installs pyserial the first time, opens the page. Close this window to stop.
title FRAMELOG Host
cd /d "%~dp0"
set PY=
py -3 -c "import sys" >nul 2>&1 && set PY=py -3
if not defined PY python -c "import sys; sys.exit(sys.version_info[0] < 3)" >nul 2>&1 && set PY=python
if not defined PY goto nopython
%PY% "app\flgui.py" %*
if errorlevel 1 pause
exit /b

:nopython
echo.
echo  Python 3 is not installed on this PC. FRAMELOG Host needs it (free, one time).
echo.
where winget >nul 2>&1 || goto manual
choice /C YN /M " Install Python 3 now"
if errorlevel 2 goto manual
winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
echo.
echo  Done. Close this window and double-click FRAMELOG HOST again.
pause
exit /b

:manual
echo  Get it from https://www.python.org/downloads/ and tick "Add python.exe to PATH"
echo  in the installer. Then double-click FRAMELOG HOST again.
start "" https://www.python.org/downloads/
pause
