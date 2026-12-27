# Produto e roteiro

## Decisões do usuário

Uso pessoal em Android, combinando musculação e calistenia. É preciso poder cadastrar exercícios próprios, partir de uma lista e criar variações. Metas manuais e sugestões automáticas devem coexistir. O primeiro estudo usa SQLite.

## Hipótese de produto

Ao abrir a próxima sessão, a pessoa deve conseguir descobrir o último resultado comparável, entender o motivo de uma sugestão e decidir se altera a meta. O histórico de uma família mostra as variações praticadas. Recordes e orientações de uma variação dependem de seus próprios registros.

## Escopo validado pelo harness

| Pergunta | Evidência |
| --- | --- |
| É possível mudar só alguns campos de uma variação? | O teste de dois níveis altera instruções, nome e medida em etapas distintas. |
| Editar o pai reescreve o passado? | A série referencia a revisão usada no dia e a variação guarda a revisão de origem. |
| Uma sessão admite supino e barra assistida? | Cada exercício da sessão valida suas próprias unidades. |
| Fechar o programa perde a série? | Um teste grava um arquivo, fecha a conexão e retoma a sequência em outra conexão. |
| Quem decide sobre a meta? | A sugestão é consultiva. A aceitação explícita verifica se a proposta continua atual. |

## Experimento de progressão

Esta seção descreve a regra que o laboratório executa hoje. A regra desejada para o aplicativo usa faixa de repetições e próximo passo configurado, conforme a [regra de evolução](EVOLUCAO.md).

A regra inicial é uma hipótese de interface. Considera as duas sessões concluídas mais recentes da mesma revisão, ordenadas pelo ID de abertura. Exige a mesma quantidade de séries, configuração textual, peso corporal informado e carga ou assistência em cada posição. Dois pesos omitidos são tratados como equivalentes. Exige execução autodeclarada boa em todas as séries. Se o total não caiu, sugere uma unidade a mais no total da sessão para aquele exercício. A unidade é repetição ou segundo. O usuário pode manter a meta atual.

A regra apenas demonstra a mecânica de decisão. Ela não avalia capacidade física, descanso, dor ou recuperação. Uma meta manual pode ser maior que a proposta. Alterar a revisão inicia uma nova referência para metas e sugestões. A exigência de peso idêntico pode bloquear sugestões úteis, especialmente no supino. Testar critérios específicos por modalidade antes do uso diário.

## Próximas entregas

1. **Cadastro Android**. Lista local pesquisável, ação “Criar variação”, prévia das diferenças e confirmação. Abrir um banco real com o adaptador Android e repetir os cenários de derivação, inclusive sem conexão.
2. **Treino Android**. Último resultado comparável, salvamento por série, correção auditável, recuperação após encerrar o processo e cronômetro. Testar em aparelho físico.
3. **Preservação dos dados**. Exportação e restauração completas com versão do esquema. Restaurar em banco vazio e conferir relações e totais antes de usar como único diário.
4. **Evolução personalizada**. Metas por séries e faixa, aumento de carga ou redução de ajuda por exercício e próximo passo configurado, conforme a [regra de evolução](EVOLUCAO.md). Validar cada mudança com dados fictícios.

O aplicativo identifica a pessoa por perfis no aparelho, conforme [Perfil e métricas](PERFIL.md). Conta, rede social e sincronização ficam fora do primeiro ciclo. O produto se chama Topo, nome adotado pelo usuário em 27 de dezembro de 2026. Falta pesquisar o registro de marca antes de uma publicação.

## Direção para a futura construção

Kotlin no Android e Python com FastAPI no backend foram escolhidos pelo usuário. A base local é SQLite. Jetpack Compose e Room são propostas. O dispositivo deve permitir consultar, cadastrar, compor e registrar exercícios mesmo sem rede. Uma primeira função possível da API é distribuir versões do catálogo que o aparelho possa baixar e reutilizar localmente. O estudo de [composição](COMPOSICAO.md) descreve como combinar atributos sem multiplicar os cadastros.
