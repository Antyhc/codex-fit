@echo off
setlocal
cd /d "%SystemRoot%" || exit /b 1
py -3 -I -B "%~dp0desktop.py"
if not errorlevel 1 exit /b 0
echo Check Python 3.10+ with Tk and Node.js 20+ on PATH. See docs\desktop.md.
pause
exit /b 1
