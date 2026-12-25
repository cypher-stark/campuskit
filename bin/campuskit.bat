@echo off
setlocal
set SCRIPT_DIR=%~dp0
set ROOT_DIR=%SCRIPT_DIR%..
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 "%ROOT_DIR%\cli\campuskit.py" %*
  exit /b %errorlevel%
)
python "%ROOT_DIR%\cli\campuskit.py" %*
