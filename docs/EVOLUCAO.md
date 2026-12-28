# Regra de evolução • especificação

**Estado** — especificação aprovada pelo usuário em 27 de dezembro de 2026, já com o ajuste sobre o que avança em cada exercício e as regras 11 e 12, definidas com a [arquitetura de dados](ARQUITETURA.md). Em 28 de dezembro de 2026 foi implementado só o que cabe ao banco. O aplicativo ainda não existe. O laboratório continua com a regra anterior, de +1 no total da sessão, descrita em [Produto e roteiro](PRODUTO.md).

## Objetivo

Ao terminar um exercício, saber se chegou a hora de avançar e qual é o próximo passo, com uma regra que sirva para musculação e calistenia. A decisão final é sempre do usuário.

## O que foi decidido pelo usuário

- Cada exercício tem uma **faixa de repetições**. Ao completar o topo da faixa em todas as séries, sobe a carga ou a variação.
- O aplicativo sugere somente o **próximo passo configurado**. As outras opções ficam a um toque.
- Cada exercício avança por **uma coisa só**. Quando há altura e carga, uma avança e a outra fica fixa na meta.
- Nesta etapa a regra é apenas documentada, sem mudança de código.

## Regras complementares

Estas regras foram sugeridas durante a análise e aprovadas pelo usuário.

1. **Meta**. Passa a ser séries × faixa, como 3 × 8–12, com a carga ou assistência atual e, em apoio elevado, a altura. Em isometria, a faixa é em segundos.
2. **Séries que contam**. O aquecimento fica registrado, mas não entra na avaliação. Todas as séries de trabalho precisam atingir o topo, e a quantidade não pode ser menor que a planejada.
3. **Execução**. Todas as séries de trabalho precisam estar marcadas como boas.
4. **Carga e altura usadas**. Todas as séries de trabalho precisam usar pelo menos a carga atual da meta ou, na assistência com contrapeso, no máximo a ajuda atual. A altura precisa ser a da meta ou uma mais difícil. Um dia mais leve não gera avanço.
5. **Uma sessão basta**. Uma sessão concluída que cumpra os critérios já gera a sugestão.
6. **Tamanho do passo**. O aumento de carga, a redução de contrapeso ou a mudança de altura é definido por exercício.
7. **Peso corporal**. Aparece no histórico e não bloqueia a sugestão.
8. **Depois de avançar**. Com nova carga, ajuda ou altura, a mira volta à base da mesma faixa. Uma variação nova usa a própria faixa e o próprio histórico.
9. **Abaixo da base**. A meta é mantida. O aplicativo não reduz a carga nem a meta automaticamente.
10. **Correção de texto**. Corrigir nome ou instruções não apaga a meta, a faixa ou o próximo passo. Mudar a medida, possível só sem histórico, exige revisar a meta.
11. **Sugestão recusada**. A meta continua a mesma. O aviso só volta se o topo for completado de novo em outro treino do exercício.
12. **Meta do dia**. Cada treino é avaliado pela meta que valia nele. Mudar a meta não altera os topos já contados.

## Qual passo sugerir

Cada exercício define o que avança.

| O que avança | Ao completar o topo | Ao chegar ao limite |
| --- | --- | --- |
| Altura | Mudar a altura pelo passo definido. A resistência fica fixa | Sugerir o próximo exercício configurado |
| Resistência | Aumentar a carga, reduzir o contrapeso ou usar o próximo elástico. A altura fica fixa | Sugerir o próximo exercício configurado |
| Exercício | Sugerir o próximo exercício configurado | Não se aplica |

A medida, em repetições ou segundos, não muda o passo. O limite do contrapeso é zero e o do elástico é o último da ordem configurada, sem conversão de elástico em kg. Para a carga, o limite é opcional. O sentido e o limite da altura estão em [Composição de exercícios](COMPOSICAO.md).

Exercícios sem resistência nem altura avançam por exercício. O usuário pode trocar o que avança a qualquer momento. Sem próximo exercício configurado, o aplicativo mostra as opções disponíveis para escolha na hora.

O próximo passo é independente da origem do cadastro. “Barra com cinto” pode derivar de “Barra fixa” e também ser seu próximo passo, mas uma relação não cria a outra. O [estudo de herança](../estudos/heranca/README.md) já demonstra vínculos de progressão e alternativa entre exercícios. Falta indicar qual deles é o preferido.

## Exemplos e critérios de aceite

Os valores são ilustrativos, não recomendações de treino. Salvo indicação contrária, todas as execuções são boas. Supino e barra assistida avançam por resistência. Barra fixa e prancha avançam por exercício.

| Situação | Resultado esperado |
| --- | --- |
| Supino 3 × 8–12 com 60 kg, passo de 2,5 kg. Fez 12, 12, 12 | Sugerir 62,5 kg, mirando 8 ou mais |
| Mesmo supino. Fez 12, 12, 10 | Manter 60 kg |
| Mesmo supino. Fez 12, 12 e parou | Manter 60 kg, pois faltou uma série |
| Mesmo supino. Fez 12, 12, 12, com uma execução parcial | Manter 60 kg |
| Mesmo supino. Fez 12, 12, 12 com 50 kg | Manter a meta de 60 kg |
| Mesmo supino. Aquecimento de 15 com 20 kg e trabalho de 12, 12, 11 | Manter 60 kg. O aquecimento não conta |
| Supino em 62,5 kg. Fez 7, 7, 6 | Manter 62,5 kg, sem redução automática |
| Peso corporal 300 g maior que na sessão anterior | Não interfere na sugestão |
| Barra assistida 3 × 5–8 com 20 kg de ajuda, passo de 5 kg. Fez 8, 8, 8 | Sugerir 15 kg de ajuda, mirando 5 ou mais |
| Mesma barra com 20 kg de ajuda e “Barra fixa” como próximo exercício. Fez 8, 8, 8 | Sugerir 15 kg de ajuda. O próximo exercício espera o limite |
| Mesma barra com 5 kg de ajuda. Fez 8, 8, 8 | Sugerir o próximo exercício, como barra fixa |
| Barra fixa 3 × 8–12, com “Barra com cinto” configurada. Fez 12, 12, 12 | Sugerir só “Barra com cinto”, com as outras opções a um toque |
| Mesma barra, sem próximo passo. Fez 12, 12, 12 | Mostrar as opções para escolha na hora |
| Prancha 3 × 20–40 s, com próxima variação configurada. Fez 40, 40, 40 | Sugerir a próxima variação |
| O usuário recusa a sugestão | Manter a meta atual e não repetir o aviso para aquele treino |
| Depois da recusa, completa o topo em outro treino | Sugerir de novo |
| Completou o topo com 3 × 8–12 e depois mudou a meta para 3 × 10–15 | O treino antigo continua contando como topo completado |
| A meta muda enquanto a sugestão está aberta | Descartar a sugestão antiga |
| Corrigir uma instrução do exercício | Manter meta, faixa e próximo passo |

## Alternativas consideradas

| Tema | Escolha | Alternativa descartada |
| --- | --- | --- |
| Mais de um caminho | Próximo passo definido, por ser direto durante o treino | Mostrar todos os caminhos sempre, que exige decidir em cada avanço |
| O que avança | Escolha explícita por exercício | Dar prioridade ao próximo exercício configurado, que pularia a redução gradual da ajuda |
| Forma de trabalho | Só documentar, com o menor esforço agora | Validar no laboratório, que testaria a regra antes do app. Ir direto para Kotlin, que iniciaria a construção adiada |

Como a regra não foi executada, os exemplos acima devem virar testes quando a implementação for solicitada.

## Limites encontrados no laboratório

Em 27 de dezembro de 2026, os 17 testes existentes passaram. Uma simulação separada, em bancos temporários, mostrou situações que eles não cobrem.

### Tratados por esta regra

- Mudar a carga ou reduzir a ajuda suspende a sugestão.
- Séries de aquecimento entram no total e podem gerar sugestão mesmo quando as de trabalho caem.
- Qualquer diferença de peso corporal bloqueia a sugestão.
- Com meta manual de 20 e sessões de 16, a sugestão foi 17. Aceitá-la reduz a meta.
- Corrigir um texto cria uma revisão sem a meta e sem a sequência anterior.

### Tratados na especificação de registro

As soluções estão em [Registro de séries](REGISTRO.md).

- Isometria com peso ou com assistência.
- Séries separadas para os lados esquerdo e direito.
- Tentativa com zero repetições.
- Correção de uma série digitada errada.
- Continuar um exercício no treino aberto depois de corrigir seu texto.
- Diferença entre maiúsculas e minúsculas na configuração e no nome do elástico, tratada hoje como mudança.
- Mudança de medida no mesmo exercício, que hoje mistura formatos no histórico.

A combinação de características continua descrita em [Composição de exercícios](COMPOSICAO.md).

## Fora do escopo

A regra não avalia dor, descanso, recuperação ou capacidade física. Também não define periodização, redução programada de carga ou esforço percebido.
