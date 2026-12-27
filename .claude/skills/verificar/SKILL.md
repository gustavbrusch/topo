---
name: verificar
description: Verifica o projeto Topo. Roda o diagnóstico do ambiente, os testes do laboratório e a demonstração em memória. Use antes de dizer que uma mudança em src, db, tests, scripts ou estudos está pronta, ou quando pedirem para verificar o ambiente ou rodar os testes.
---

# Verificar o projeto

Na raiz do projeto, execute:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .claude/skills/verificar/verificar.ps1
```

O script não inicia servidor, não compila o aplicativo e não abre `data/`.

## Como relatar

- Informe a contagem de testes e o resultado da demonstração.
- `ambiente=2` indica ferramenta pendente. O Android SDK é uma pendência conhecida, descrita em `docs/AMBIENTE.md`. Cite qualquer outra que aparecer.
- Se um teste falhar, mostre o nome do teste e a mensagem.
- Deixe claro que isso valida o laboratório em TypeScript no computador, e não o aplicativo Android nem o backend.

Quando existirem testes em Python ou Kotlin, acrescente-os ao script e a esta página.
