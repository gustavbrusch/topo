@echo off
setlocal
cd /d "%~dp0"
set "RUNTIME=C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1221-1159-0_26.1221.1159.0_x64__3k8sg7r9htsxt\dependencies\node\bin\node.exe"
if not exist "%RUNTIME%" set "RUNTIME=node.exe"
"%RUNTIME%" -e "process.exit(Number(process.versions.node.split('.')[0]) >= 24 ? 0 : 1)" >nul 2>&1
if errorlevel 1 (
  echo E necessario ter o Node.js 24 ou superior no PATH.
  pause
  exit /b 1
)
if /i "%~1"=="testes" goto testes
if /i "%~1"=="demo" goto demo
"%RUNTIME%" scripts\lab.ts
if errorlevel 1 pause
exit /b %errorlevel%
:testes
"%RUNTIME%" --test tests\harness.test.ts
exit /b %errorlevel%
:demo
"%RUNTIME%" scripts\demo.ts
exit /b %errorlevel%
