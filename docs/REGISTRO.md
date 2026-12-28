# Registro de séries • especificação

**Estado** — especificação aprovada pelo usuário em 27 de dezembro de 2026, já com os ajustes da [arquitetura de dados](ARQUITETURA.md). Em 28 de dezembro de 2026 foi implementado só o que cabe ao banco. O aplicativo ainda não existe. O laboratório continua com as limitações listadas em [Regra de evolução](EVOLUCAO.md).

## Objetivo

Registrar o que aconteceu no treino, inclusive isometria com peso, exercícios unilaterais, tentativas que falharam e erros de digitação, sem perder o histórico.

## O que foi decidido pelo usuário

- Em exercício unilateral, uma série reúne os **dois lados** e conta como uma única série.
- O **lado mais fraco** decide o avanço.
- Trocar **pegada, equipamento ou outra característica** de um exercício com histórico cria uma variação.
- Um **treino encerrado** pode ser removido e recuperado.
- O treino conta no **dia em que começou**.
- Nesta etapa o registro é apenas documentado, sem mudança de código.

## Regras complementares

Estas regras foram sugeridas durante a análise e aprovadas pelo usuário.

### Medida e resistência

1. O exercício define separadamente **o que se mede**, repetições ou segundos, e a **resistência**, que pode ser só o corpo, carga, elástico ou contrapeso.
2. Cada série usa um único tipo de resistência. Carga e assistência juntas continuam recusadas.
3. Séries de trabalho exigem a resistência definida no exercício. No aquecimento ela é opcional, o que permite aquecer sem peso na barra com cinto.
4. Pesos continuam em gramas, tempo em segundos e repetições em números inteiros.

### Lados

5. Em exercício unilateral, a série guarda um resultado para o esquerdo e outro para o direito, na mesma medida.
6. A carga informada vale para os dois lados. É possível anotar cargas diferentes, e cada lado precisa cumprir a carga da meta para avançar.
7. Uma série de trabalho com apenas um lado registrado é aceita, mas não completa o topo da faixa.
8. Exercício alternado, com os lados se revezando dentro da série, usa um único número, que representa as repetições de cada lado.

### Tentativas

9. Zero repetições ou zero segundos registra uma tentativa. Como série de trabalho, conta como não atingida e impede o avanço naquela sessão.
10. Resultado vazio é diferente de zero e não pode ser salvo, exceto no lado não realizado de uma série unilateral.

### Correções

11. Com o treino aberto, uma série pode ser corrigida ou apagada livremente.
12. Com o treino encerrado, a correção guarda o valor original e a data da mudança. Uma série removida deixa de contar, mas continua recuperável.
13. Depois da correção, a sugestão é recalculada. Uma meta já aceita não muda sozinha, e uma sugestão aberta antes da correção é descartada.
14. Cada correção é gravada por inteiro ou não é gravada.

### Cadastro durante o uso

15. Corrigir o texto de um exercício não interrompe o treino aberto, que continua com a revisão do início. O texto novo vale a partir do próximo treino.
16. Os elásticos vêm de uma lista do usuário, cada um com identidade própria. Renomear um elástico não muda o histórico.
17. Na comparação de configurações, maiúsculas, minúsculas e espaços repetidos não fazem diferença.
18. Medida, resistência, lateralidade, equipamento, pegada e as demais características só podem mudar em um exercício sem histórico. Com histórico, o aplicativo cria uma variação, e o exercício antigo mantém histórico e meta.

### Treino

19. O treino conta no dia em que começou, pelo horário do celular naquele momento. Esse dia não muda depois.
20. Só um treino encerrado pode ser removido. Ele sai do histórico, do resumo e das sugestões, mas continua recuperável.
21. Remover ou recuperar um treino recalcula a sugestão. Uma meta já aceita não muda sozinha.

## Efeito na regra de evolução

A tabela considera que os exercícios com resistência avançam por ela. O usuário pode escolher que avancem por altura ou por exercício.

| Exercício | Passo ao completar o topo |
| --- | --- |
| Isometria só com o corpo | Próximo exercício configurado |
| Isometria com carga | Somar o aumento definido |
| Isometria com contrapeso ou elástico | Reduzir a ajuda ou usar o próximo elástico, como nas repetições |
| Unilateral | Avança somente quando os dois lados completam o topo em todas as séries de trabalho. O passo vale para os dois lados |

As demais condições da [regra de evolução](EVOLUCAO.md) continuam valendo.

## Exemplos e critérios de aceite

Os valores são ilustrativos, não recomendações de treino. Salvo indicação contrária, todas as execuções são boas.

| Situação | Resultado esperado |
| --- | --- |
| Prancha com 10 kg por 30 s | Série aceita |
| Front lever com elástico E1 por 10 s | Série aceita |
| Prancha com carga e elástico juntos | Série recusada |
| Prancha com 10 kg, 3 × 20–40 s, passo de 2,5 kg. Fez 40, 40, 40 | Sugerir 12,5 kg, mirando 20 s ou mais |
| Barra com cinto, aquecimento de 5 repetições sem peso | Série aceita e fora da avaliação |
| Barra com cinto, série de trabalho sem peso | Pedir a carga antes de salvar |
| Remada unilateral 3 × 8–12 com 20 kg. Primeira série E 12, D 10 e as demais E 12, D 12 | Uma série por par, total de 3. Manter 20 kg |
| Mesma remada. Fez E 12, D 12 nas três séries, com passo de 2 kg | Sugerir 22 kg para os dois lados |
| Mesma remada. Esquerdo com 20 kg e direito com 18 kg, todos em 12 | Manter 20 kg, pois o direito usou menos que a meta |
| Mesma remada. Só o esquerdo foi feito na última série | Série aceita. Manter 20 kg |
| Tentativa de muscle-up sem completar | Registrar 0 repetições. Não avançar |
| Digitou 21 em vez de 12 com o treino aberto | Corrigir para 12, sem deixar marca no histórico |
| Mesmo erro percebido após encerrar | Passar a mostrar 12, guardar 21 como original e recalcular a sugestão |
| Correção de uma sessão cuja sugestão já foi aceita | Manter a meta aceita |
| Falha no meio de uma correção | Conservar o valor anterior |
| Corrigir a instrução do supino entre duas séries | Continuar o exercício na mesma sessão |
| Renomear o elástico E1 para “Vermelho” | Continuar tratando como o mesmo elástico |
| “Pegada pronada” e “pegada pronada” | Tratar como a mesma configuração |
| Mudar barra fixa de repetições para carga, já com histórico | Criar uma variação |
| Trocar a pegada de uma barra já treinada | Criar uma variação. A barra antiga mantém histórico e meta |
| Treino iniciado às 23h30 de domingo e encerrado à 0h40 de segunda | Contar no domingo |
| Remover um treino de teste já encerrado | Sair do histórico, do resumo e das sugestões. Poder recuperar |
| Remover um treino cuja sugestão já foi aceita | Manter a meta aceita |

## Alternativas consideradas

| Tema | Escolha | Alternativa descartada |
| --- | --- | --- |
| Lados | Uma série com os dois lados, mais rápida de registrar e com uma só meta | Cada lado com carga e sugestão próprias, que atende diferenças grandes mas exige duas metas |
| Isometria com resistência | Separar medida e resistência | Criar um formato novo para cada combinação, que multiplicaria os casos |
| Correção após encerrar | Corrigir guardando o original | Manter o bloqueio atual, que preserva o erro. Sobrescrever, que apaga o que havia sido registrado |

## Diferenças em relação ao laboratório

O [modelo SQLite v1](SQLITE.md) une medida e resistência em um só campo, exige valores maiores que zero, guarda o elástico como texto e impede alterar séries. O Android começará com um esquema próprio, descrito em [Arquitetura de dados e API](ARQUITETURA.md), sem migrar o banco do laboratório. Os exemplos acima devem virar testes quando a implementação for solicitada.

## Fora do escopo

Descartar um treino aberto por engano, que ainda precisa de regra. Acrescentar uma série esquecida a um treino encerrado, tempo de descanso, esforço percebido e metas diferentes por lado.
