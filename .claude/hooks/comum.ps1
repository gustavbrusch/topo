# Funcoes usadas pelos hooks e pela skill verificar. Texto sem acentos para o PowerShell 5.1.
$raiz = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path

function Read-CaminhoEditado {
    # Devolve o caminho relativo a raiz, com barras normais, ou $null se estiver fora do projeto.
    $leitor = New-Object System.IO.StreamReader([Console]::OpenStandardInput(), [System.Text.Encoding]::UTF8)
    $dados = $leitor.ReadToEnd() | ConvertFrom-Json
    $arquivo = $dados.tool_input.file_path
    if (-not $arquivo) { $arquivo = $dados.tool_input.notebook_path }
    if (-not $arquivo) { return $null }
    if (-not [System.IO.Path]::IsPathRooted($arquivo)) { $arquivo = Join-Path $raiz $arquivo }
    $completo = [System.IO.Path]::GetFullPath($arquivo)
    $prefixo = $raiz.TrimEnd('\') + '\'
    if (-not $completo.StartsWith($prefixo, [System.StringComparison]::OrdinalIgnoreCase)) { return $null }
    return $completo.Substring($prefixo.Length).Replace('\', '/')
}

function Find-Node {
    # Usa o mesmo Node.js do iniciar.cmd e, se ele nao existir, o do PATH.
    $linha = Select-String -LiteralPath (Join-Path $raiz 'iniciar.cmd') -Pattern 'set "RUNTIME=(.+\\node\.exe)"' | Select-Object -First 1
    if ($linha) {
        $candidato = $linha.Matches[0].Groups[1].Value
        if (Test-Path -LiteralPath $candidato) { return $candidato }
    }
    $doPath = Get-Command node.exe -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($doPath) { return $doPath.Source }
    return $null
}
