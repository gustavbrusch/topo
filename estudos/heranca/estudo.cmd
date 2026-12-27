@echo off
setlocal
cd /d "%~dp0"
set "RUNNER=C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1221-1159-0_26.1221.1159.0_x64__3k8sg7r9htsxt\dependencies\node\bin\node.exe"
if not exist "%RUNNER%" set "RUNNER=node.exe"
"%RUNNER%" -e "process.exit(Number(process.versions.node.split('.')[0]) >= 24 ? 0 : 1)" >nul 2>&1
if errorlevel 1 (
  echo Necessario Node.js 24 ou superior no PATH.
  pause
  exit /b 1
)
"%RUNNER%" exemplo.ts
if errorlevel 1 exit /b 1
"%RUNNER%" --test modelo.test.ts
if errorlevel 1 exit /b 1
if /i not "%~1"=="auto" pause
