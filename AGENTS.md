# Guia do projeto

O produto se chama **Topo**, nome que vem do topo da faixa de repetições. A pasta, o package.json e o menu do laboratório mantêm o nome anterior, Treino Local.

Diário pessoal Android, em português do Brasil, para musculação e calistenia. O esquema dos bancos em `db/perfil` e `db/aparelho` e a API do catálogo em `api/` foram implementados a pedido do usuário. O aplicativo Android ainda não começou: aguarde uma solicitação antes de criar telas ou projetos Gradle. O laboratório existente em TypeScript e SQLite documenta o comportamento de referência.

## Direção técnica

- Android em Kotlin e backend em Python com FastAPI, escolhas do usuário. SQLite no dispositivo. O registro do treino deve continuar se o servidor estiver indisponível.
- Jetpack Compose e Room são sugestões para a etapa móvel. O backend distribui somente o catálogo versionado, como atualização opcional, e não recebe dados pessoais. Ainda não há decisões sobre hospedagem ou sincronização.
- Leia primeiro docs/AMBIENTE.md e docs/COMPOSICAO.md. Depois consulte docs/PRODUTO.md, docs/SQLITE.md, docs/DERIVACAO.md, docs/EVOLUCAO.md, docs/REGISTRO.md, docs/PERFIL.md e docs/ARQUITETURA.md. Verifique o estado de aprovação no início de cada especificação. Confira o estado do projeto antes de qualquer mudança.
- Use o Python do projeto em .venv. A verificação em verificar-ambiente.ps1 não deve iniciar serviços, alterar bancos ou compilar o aplicativo.

## Contratos

- Uma derivação copia a configuração e referencia a revisão de origem. Nunca copie sessões ou metas. A origem é independente da dificuldade.
- Para composição futura, use uma origem direta e atributos reutilizáveis por dimensão. Distinga manter, substituir e limpar. Recuse conflitos antes da gravação e apresente o resultado para confirmação.
- Preserve a revisão usada no dia e a gravação atômica por série. Ative `foreign_keys` e `recursive_triggers` em todas as conexões.
- Separe pesos em gramas, tempo em segundos e repetições inteiras. Elásticos possuem identidade própria.
- Sugestões precisam de justificativa e confirmação. Uma sugestão desatualizada não pode sobrescrever uma nova meta.
- Para o aplicativo, siga a regra de docs/EVOLUCAO.md. A regra de +1 no total em src/progression.ts é o comportamento do laboratório e não deve ser portada como regra final.
- Mantenha dados pessoais e arquivos SQLite fora do versionamento. Testes e demonstrações usam bancos descartáveis.
- Mantenha a lógica de progressão independente do adaptador. O runtime Node pertence ao laboratório.

## Ciclo de trabalho

1. Quando a implementação for solicitada, comece pelos critérios de docs/COMPOSICAO.md. Escreva testes no módulo afetado, em Kotlin para comportamento local e em Python para contratos da API. Para mudanças no laboratório, use tests/harness.test.ts ou estudos/heranca/modelo.test.ts.
2. Altere o menor conjunto de módulos necessário. Para bancos já criados, acrescente uma migração numerada e teste a atualização preservando dados.
3. Para o laboratório existente, execute `node --test tests/harness.test.ts estudos/heranca/modelo.test.ts` e `node scripts/demo.ts`. Esses testes não validam o aplicativo Android ou o backend futuro.
4. Para os bancos do aplicativo e a API, execute `python -m pytest tests/banco api/tests` com o Python da .venv. Não edite arquivos de `api/catalogo/pacotes`; mude as fontes e publique, conforme `api/README.md`.
5. Atualize os documentos afetados, registre o que ficou pendente e diferencie testes em computador de testes em Android.

## Configuração do Claude Code

- `.claude/settings.json` impede a edição de bancos, `.env`, chaves, `.venv`, pacotes `.penpot` e migrações existentes em `db/`. Também roda os testes do laboratório após mudanças no código dele.
- `/verificar` roda diagnóstico, testes e demonstração. `/especificar` conduz uma especificação em `docs/`. O agente `revisor-de-contratos` confere mudanças contra as regras aprovadas.
- As proteções valem para as ferramentas de edição, e não para comandos de terminal. Os testes em Python dos bancos e da API ainda não estão em `/verificar` nem no hook; rode-os à parte. Quando houver código em Kotlin, inclua também os testes dele.

Primeiro fluxo proposto para quando a construção começar — buscar uma base local, combinar atributos, exibir diferenças, confirmar uma única variação e recuperar essa revisão após reabrir o aplicativo offline.
