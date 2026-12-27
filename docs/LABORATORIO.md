# Laboratório • Topo

O laboratório em TypeScript e SQLite testa o cadastro, as variações, o histórico e as metas antes da construção do aplicativo. Os comandos partem da raiz do projeto. A regra de sugestão usada aqui, de +1 no total da sessão, é um experimento. A regra do aplicativo está em [Regra de evolução](EVOLUCAO.md).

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

A edição por revisão está disponível na função `edit` e nos testes. O menu atual cobre criação e derivação.
