# Diagnostico local. Nao instala pacotes, nao compila e nao inicia servidor.
[CmdletBinding()]
param([string]$SdkPath, [string]$StudioPath = "$env:ProgramFiles\Android\Android Studio")
$ErrorActionPreference = 'Stop'
$pending = [System.Collections.Generic.List[string]]::new()
function Register-MissingTool([string]$Description) {
    $pending.Add($Description)
    Write-Output "[PENDENTE] $Description"
}

$pythonExe = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (Test-Path -LiteralPath $pythonExe -PathType Leaf) {
    & $pythonExe -B -c "import sys,sqlite3,fastapi,pydantic,uvicorn,pytest,httpx; print('Python',sys.version.split()[0], '| SQLite',sqlite3.sqlite_version, '| FastAPI',fastapi.__version__,'| Pydantic',pydantic.__version__, '| Uvicorn',uvicorn.__version__, '| pytest',pytest.__version__, '| HTTPX',httpx.__version__)"
    if ($LASTEXITCODE -ne 0) { Register-MissingTool 'Python ou pacotes da .venv' }
    else {
        & $pythonExe -B -m pip --disable-pip-version-check check
        if ($LASTEXITCODE -ne 0) { Register-MissingTool 'Dependencias Python inconsistentes' }
    }
} else { Register-MissingTool 'Ambiente Python .venv' }

if (Test-Path -LiteralPath (Join-Path $StudioPath 'bin\studio64.exe')) {
    Write-Output "[OK] Android Studio em $StudioPath"
} else { Register-MissingTool 'Android Studio' }
$jdk = Join-Path $StudioPath 'jbr'
if (-not (Test-Path -LiteralPath (Join-Path $jdk 'bin\java.exe')) -and $env:JAVA_HOME) { $jdk = $env:JAVA_HOME }
$java = Join-Path $jdk 'bin\java.exe'
$kotlinc = Join-Path $StudioPath 'plugins\Kotlin\kotlinc\bin\kotlinc.bat'
if (Test-Path -LiteralPath $java) {
    & $java --version
    if ($LASTEXITCODE -ne 0) { Register-MissingTool 'Java' }
    if (Test-Path -LiteralPath $kotlinc) {
        $oldJavaHome = $env:JAVA_HOME
        try {
            $env:JAVA_HOME = $jdk
            & $kotlinc -version
            if ($LASTEXITCODE -ne 0) { Register-MissingTool 'Compilador Kotlin' }
        } finally { $env:JAVA_HOME = $oldJavaHome }
    } else { Register-MissingTool 'Compilador Kotlin do Android Studio' }
} else { Register-MissingTool 'JDK para Android e Kotlin' }

if (-not $SdkPath) {
    $SdkPath = @($env:ANDROID_HOME, $env:ANDROID_SDK_ROOT, "$env:LOCALAPPDATA\Android\Sdk") |
        Where-Object { $_ -and (Test-Path -LiteralPath $_ -PathType Container) } | Select-Object -First 1
}
if ($SdkPath -and (Test-Path -LiteralPath $SdkPath -PathType Container)) {
    Write-Output "Android SDK em $SdkPath"
    foreach ($pattern in @('platforms\android-*\android.jar','build-tools\*\aapt2.exe','platform-tools\adb.exe')) {
        if (-not (Test-Path -Path (Join-Path $SdkPath $pattern))) { Register-MissingTool $pattern }
        else { Write-Output "[OK] $pattern" }
    }
} else { Register-MissingTool 'Android SDK. Verifique Tools > SDK Manager ou informe -SdkPath.' }

if ($pending.Count) { Write-Output "Pendencias encontradas: $($pending.Count)"; exit 2 }
Write-Output 'Ferramentas localizadas. Nenhuma compilacao foi realizada.'
exit 0
