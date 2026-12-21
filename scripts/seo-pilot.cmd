@echo off
REM Windows launcher (CMD or PowerShell): creates a private Python environment on first run, then runs the CLI.
setlocal
set "ROOT=%~dp0.."
if "%SEO_PILOT_VENV%"=="" set "SEO_PILOT_VENV=%USERPROFILE%\.seo-pilot\venv"
if not exist "%SEO_PILOT_VENV%\Scripts\python.exe" (
  py -3 -m venv "%SEO_PILOT_VENV%" 2>nul || python -m venv "%SEO_PILOT_VENV%"
  "%SEO_PILOT_VENV%\Scripts\pip" install -q -r "%ROOT%\requirements.txt"
)
set "PYTHONPATH=%ROOT%\scripts;%PYTHONPATH%"
"%SEO_PILOT_VENV%\Scripts\python.exe" -m seo_pilot %*
