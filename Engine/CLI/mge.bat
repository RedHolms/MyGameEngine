@echo off

:: Check for mge-game.yaml straight away
if not exist .\mge-game.yaml (
  echo Error: Current directory isn't MyGameEngine game project. No 'mge-game.yaml' found.
  exit /b 1
)

setlocal EnableExtensions

set "_mge_dir=%~dp0..\"
set "_project_dir=%cd%\"
set "_venv_dir=%_project_dir%.venv\"

if exist "%_venv_dir%" goto :venv_exists

set "_python_bootstrap_int="

:: Search for valid Python interpreter

:: Check 'py -3'
where py >nul 2>&1
if not errorlevel 1 (
  py -3 -c "import sys; sys.exit(0)" >nul 2>&1
  if not errorlevel 1 (
    set "_python_bootstrap_int=py -3"
    goto :init_venv
  )
)

:: Check 'python' and 'python3'
for %%I in (python.exe python3.exe) do (
  for /f "delims=" %%P in ('where %%I 2^>nul') do (
    echo %%P | findstr /i "\\Microsoft\\WindowsApps\\" >nul
    if errorlevel 1 (
      set "_python_bootstrap_int=\"%%P\""
      goto :init_venv
    )
  )
)

echo Error: No Python interpreter found.
endlocal
exit /b 1

:init_venv

echo Creating virtual Python environment in "%_venv_dir%"...

%_python_bootstrap_int% -m venv %_venv_dir%
if errorlevel 1 (
  echo Error: Failed to create virtual Python environment.
  endlocal
  exit /b 1
)

:venv_exists

set "_python_int=%_venv_dir%Scripts\python.exe"

if not exist "%_python_int%" (
  echo Error: Virtual Python environment exists, but python.exe not found in "%_python_int%".
  endlocal
  exit /b 1
)

:: Install dependencies
if not exist "%_venv_dir%.requirements-intalled" (
  echo Installing Python dependencies...
  call "%_venv_dir%Scripts\pip.exe" install -r %~dp0requirements.txt
  if errorlevel 1 (
    echo Error: Failed to install Python dependencies.
    endlocal
    exit /b 1
  )
  echo. > %_venv_dir%.requirements-intalled
)

:: Execute the script
call "%_python_int%" "%~dp0mge.py" %*
exit /b %ERRORLEVEL%
