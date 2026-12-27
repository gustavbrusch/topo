# Topo

Harness do Topo, um diário pessoal de musculação e calistenia. A fase atual é de preparação de ambiente. O produto planejado usa Kotlin no Android, Python com FastAPI no backend e SQLite local para treino offline.

## Comece pela preparação

- [Ambiente e ferramentas](docs/AMBIENTE.md) explica como verificar dependências e recriar o ambiente isolado.
- [Composição de exercícios](docs/COMPOSICAO.md) descreve os atributos reutilizáveis e os cenários para a futura implementação.
- [Orientações para desenvolvimento](AGENTS.md) registra as decisões para sessões futuras.

No PowerShell, use `.\verificar-ambiente.ps1` para diagnosticar a máquina. Os exemplos a seguir pertencem ao laboratório anterior em TypeScript. Ainda não há servidor do produto, telas Kotlin ou projeto Gradle.

## Experimentar no Windows

Abra **iniciar.cmd** para usar o menu interativo. Na primeira vez o catálogo estará vazio. O arquivo procura o Node.js incluído no ambiente de desenvolvimento desta máquina e, se não o encontrar, usa o Node.js 24 ou superior disponível no PATH. Não há dependências para baixar.

No PowerShell, a partir da pasta do projeto, também há duas opções rápidas.

```powershell
.\iniciar.cmd demo
.\iniciar.cmd testes
```

A demonstração usa dados fictícios em memória. Os testes usam bancos isolados. O menu normal salva cada série em **data/laboratorio.sqlite** e retoma a sessão aberta na próxima execução. Não há backup automático, criptografia adicional ou sincronização. Use dados de teste.

Com Node.js 24+ no PATH, os comandos abaixo são equivalentes e incluem um modo interativo descartável.

```powershell
node scripts/demo.ts
node --test tests/harness.test.ts
node scripts/lab.ts
node scripts/lab.ts --temporario
```

## Primeiro experimento

1. Escolha **2** e crie “Barra fixa” com `calistenia`, `reps` e equipamento “Barra”. Use Enter para aceitar padrões.
2. Escolha **3**, informe o ID da barra e digite “Barra assistida”. Troque a medida para `assistida` e o equipamento para “Barra + elástico”.
3. Em **5**, escolha a variação, digite M e defina 16 repetições no total.
4. Em **6**, abra uma sessão. Use **7** três vezes para registrar 6, 5 e 4 repetições na variação. Informe o mesmo elástico E1 e marque a execução fictícia como `boa`. Encerre com **8**.
5. Repita com 6, 5 e 5. Mantenha a mesma configuração e o mesmo peso corporal informado, ou deixe ambos os pesos em branco.
6. Em **5**, confira a sugestão de 17. Enter mantém a meta em 16. A aceita 17. M define qualquer outra meta positiva.
7. Confira **4** para cada ID. A barra livre continua sem séries. Troque E1 por E2 em outra sessão e confira por que a sugestão fica suspensa.

## Mapa do projeto

- [Produto e roteiro](docs/PRODUTO.md) registra o que foi definido e as decisões provisórias.
- [Modelo SQLite](docs/SQLITE.md) explica as relações, invariantes e consultas.
- [Cadastro e derivação](docs/DERIVACAO.md) descreve o fluxo e os critérios de aceite.
- [Regra de evolução](docs/EVOLUCAO.md) especifica quando avançar a carga ou a variação. Ainda não foi implementada.
- [Registro de séries](docs/REGISTRO.md) especifica isometria com resistência, lados, tentativas e correções. Ainda não foi implementada.
- [Perfil e métricas](docs/PERFIL.md) registra a identificação por perfis no aparelho e os dados pessoais.
- [Arquivo de design](design/topo.penpot) reúne a marca, os componentes e 22 telas para importar no Penpot, além da versão clara anterior com 8 telas, em páginas separadas. É uma cópia de 27 de dezembro de 2026 e não acompanha edições feitas no Penpot.
- [Configuração do Claude Code](.claude/settings.json) protege arquivos sensíveis e roda os testes do laboratório. As skills e o agente estão descritos no guia de manutenção.
- [Guia de manutenção](AGENTS.md) orienta a próxima sessão de desenvolvimento.
- [Migração inicial](db/001.sql), [operações](src/store.ts), [regra de evolução](src/progression.ts) e [testes](tests/harness.test.ts) formam a especificação executável.

A edição por revisão está disponível na função `edit` e nos testes. O menu atual cobre criação e derivação. Ainda não há APK nem validação no dispositivo.
