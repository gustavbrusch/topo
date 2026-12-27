# Guia do projeto

O produto se chama **Topo**, nome que vem do topo da faixa de repetições. A pasta, o package.json e o menu do laboratório mantêm o nome anterior, Treino Local.

Diário pessoal Android, em português do Brasil, para musculação e calistenia. A fase atual é de preparação do ambiente e especificação. O usuário adiou a construção. Aguarde uma solicitação de implementação antes de criar endpoints, telas, projetos Gradle ou migrações. O laboratório existente em TypeScript e SQLite documenta o comportamento de referência.

## Direção técnica

- Android em Kotlin e backend em Python com FastAPI, escolhas do usuário. SQLite no dispositivo. O registro do treino deve continuar se o servidor estiver indisponível.
- Jetpack Compose e Room são sugestões para a etapa móvel. A primeira entrega sugerida para o backend é a distribuição opcional de um catálogo versionado. Ainda não há decisões sobre hospedagem, autenticação ou sincronização.
- Leia primeiro docs/AMBIENTE.md e docs/COMPOSICAO.md. Depois consulte docs/PRODUTO.md, docs/SQLITE.md, docs/DERIVACAO.md, docs/EVOLUCAO.md, docs/REGISTRO.md, docs/PERFIL.md e docs/ARQUITETURA.md. Verifique o estado de aprovação no início de cada especificação. Confira o estado do projeto antes de qualquer mudança.
- Use o Python do projeto em .venv. A verificação em verificar-ambiente.ps1 não deve iniciar serviços, alterar bancos ou compilar o aplicativo.

## Contratos

- Uma derivação copia a configuração e referencia a revisão de origem. Nunca copie sessões ou metas. A origem é independente da dificuldade.
- Para composição futura, use uma origem direta e atributos reutilizáveis por dimensão. Distinga manter, substituir e limpar. Recuse conflitos antes da gravação e apresente o resultado para confirmação.
- Preserve a revisão usada no dia e a gravação atômica por série. Ative chaves estrangeiras em todas as conexões.
- Separe pesos em gramas, tempo em segundos e repetições inteiras. Elásticos possuem identidade própria.
- Sugestões precisam de justificativa e confirmação. Uma sugestão desatualizada não pode sobrescrever uma nova meta.
- Para o aplicativo, siga a regra de docs/EVOLUCAO.md. A regra de +1 no total em src/progression.ts é o comportamento do laboratório e não deve ser portada como regra final.
- Mantenha dados pessoais e arquivos SQLite fora do versionamento. Testes e demonstrações usam bancos descartáveis.
- Mantenha a lógica de progressão independente do adaptador. O runtime Node pertence ao laboratório.

## Ciclo de trabalho

1. Quando a implementação for solicitada, comece pelos critérios de docs/COMPOSICAO.md. Escreva testes no módulo afetado, em Kotlin para comportamento local e em Python para contratos da API. Para mudanças no laboratório, use tests/harness.test.ts ou estudos/heranca/modelo.test.ts.
2. Altere o menor conjunto de módulos necessário. Para bancos já criados, acrescente uma migração numerada e teste a atualização preservando dados.
3. Para o laboratório existente, execute `node --test tests/harness.test.ts estudos/heranca/modelo.test.ts` e `node scripts/demo.ts`. Esses testes não validam o aplicativo Android ou o backend futuro.
4. Atualize os documentos afetados, registre o que ficou pendente e diferencie testes em computador de testes em Android.

## Configuração do Claude Code

- `.claude/settings.json` impede a edição de bancos, `.env`, chaves, `.venv`, pacotes `.penpot` e migrações existentes em `db/`. Também roda os testes do laboratório após mudanças no código dele.
- `/verificar` roda diagnóstico, testes e demonstração. `/especificar` conduz uma especificação em `docs/`. O agente `revisor-de-contratos` confere mudanças contra as regras aprovadas.
- As proteções valem para as ferramentas de edição, e não para comandos de terminal. Quando houver código em Python ou Kotlin, inclua os testes dele em `/verificar` e no hook.

Primeiro fluxo proposto para quando a construção começar — buscar uma base local, combinar atributos, exibir diferenças, confirmar uma única variação e recuperar essa revisão após reabrir o aplicativo offline.
