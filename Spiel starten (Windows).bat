@echo off
rem pushd funktioniert auch auf Netzlaufwerken (\\server\...)
pushd "%~dp0"
where py >nul 2>nul && (py "%~dp0main.py") || (python "%~dp0main.py")
if errorlevel 1 pause
popd
