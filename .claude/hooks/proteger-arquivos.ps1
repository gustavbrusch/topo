# PreToolUse. Sai com 2 para impedir a edicao de arquivos que nao devem ser alterados a mao.
$ErrorActionPreference = 'Stop'
try {
    . (Join-Path $PSScriptRoot 'comum.ps1')
    $rel = Read-CaminhoEditado
} catch {
    [Console]::Error.WriteLine("Protecao de arquivos falhou, edicao recusada: $_")
    exit 2
}
if (-not $rel) { exit 0 }

$motivo = $null
if ($rel -match '^data/' -or $rel -match '\.(db|sqlite3?)(-\w+)?$') {
    $motivo = 'banco ou dado pessoal. Use um banco descartavel em memoria ou na pasta temporaria.'
} elseif ($rel -match '(^|/)\.env(\.|$)' -and $rel -notmatch '\.env\.example$') {
    $motivo = 'configuracao privada. Edite apenas .env.example.'
} elseif ($rel -match '\.(jks|keystore)$') {
    $motivo = 'chave de assinatura.'
} elseif ($rel -match '^\.venv/') {
    $motivo = 'ambiente gerado. Altere requirements-dev.lock e recrie a .venv.'
} elseif ($rel -match '\.penpot$') {
    $motivo = 'pacote binario do Penpot. Exporte ou gere o arquivo de novo.'
} elseif ($rel -match '^db/\d+\.sql$' -and (Test-Path -LiteralPath (Join-Path $raiz $rel))) {
    $motivo = 'migracao existente. Crie a proxima migracao numerada e teste a atualizacao preservando dados.'
}
if ($motivo) {
    [Console]::Error.WriteLine("Edicao bloqueada em ${rel}: $motivo")
    exit 2
}
exit 0
