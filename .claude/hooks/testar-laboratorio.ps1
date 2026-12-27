# PostToolUse. Roda os testes do laboratorio quando o codigo dele muda.
. (Join-Path $PSScriptRoot 'comum.ps1')
$rel = Read-CaminhoEditado
if (-not $rel -or $rel -notmatch '^(src|db|tests|scripts|estudos/heranca)/.+\.(ts|sql)$') { exit 0 }

$node = Find-Node
if (-not $node) {
    [Console]::Error.WriteLine('Testes nao executados: Node.js 24 ou superior nao foi encontrado.')
    exit 2
}
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
Set-Location -LiteralPath $raiz
$saida = & $node --test tests/harness.test.ts estudos/heranca/modelo.test.ts
if ($LASTEXITCODE -ne 0) {
    [Console]::Error.WriteLine("Testes do laboratorio falharam depois da edicao de $rel")
    # So o que falhou e o motivo, sem a pilha interna do Node.
    $util = $saida | Where-Object { $_ -match '^\s*\S+ (tests|pass|fail) \d+$' -or ($_ -match 'Error|expected|actual|\.ts:\d+' -and $_ -notmatch 'node:internal') -or $_ -match "^\s*$([char]0x2716)" }
    if (-not $util) { $util = $saida | Select-Object -Last 60 }
    [Console]::Error.WriteLine((($util | Select-Object -Unique -First 50) -join "`n"))
    exit 2
}
exit 0
