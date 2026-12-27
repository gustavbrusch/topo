# Diagnostico do ambiente, testes e demonstracao do laboratorio. Nao inicia servidor nem abre data/.
. (Join-Path $PSScriptRoot '..\..\hooks\comum.ps1')
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
Set-Location -LiteralPath $raiz

Write-Output '== Ambiente'
& powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $raiz 'verificar-ambiente.ps1')
$ambiente = $LASTEXITCODE

$node = Find-Node
if (-not $node) { Write-Output 'Node.js 24 ou superior nao foi encontrado.'; exit 1 }
Write-Output '== Testes do laboratorio'
& $node --test tests/harness.test.ts estudos/heranca/modelo.test.ts
$testes = $LASTEXITCODE
Write-Output '== Demonstracao em memoria'
& $node scripts/demo.ts
$demo = $LASTEXITCODE

Write-Output "== Resumo: ambiente=$ambiente (0 completo, 2 pendencia) testes=$testes demo=$demo"
if ($testes -ne 0 -or $demo -ne 0) { exit 1 }
exit 0
