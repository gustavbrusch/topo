# Composição de exercícios • especificação

**Estado** — especificação aprovada pelo usuário em 27 de dezembro de 2026. Nada foi implementado. Nenhuma alteração no esquema SQLite, na interface ou no backend foi aplicada nesta etapa.

## O que foi decidido pelo usuário

- A **altura do apoio** faz parte da meta, como a carga. Mudar a altura não cria outra variação.
- Cada exercício avança por **uma coisa só**, altura ou carga. A outra fica fixa na meta.
- Nesta etapa a composição é apenas documentada, sem mudança de código.

## Exemplo central

Quero registrar uma flexão declinada, com mãos em diamante e carga adicional. Seleciono “Flexão tradicional” e escolho três características na mesma prévia. Ao confirmar, quero salvar uma única variação. Não preciso cadastrar uma flexão diamante, outra declinada e uma terceira intermediária.

| Dimensão | Base | Minha escolha | O que a revisão guarda |
| --- | --- | --- | --- |
| Identidade | Flexão tradicional | Novo nome | ID próprio e revisão de origem |
| Altura dos apoios | Mãos e pés no mesmo nível | Pés elevados | Declinada |
| Posição das mãos | Convencional | Diamante | Diamante |
| Resistência | Peso corporal | Carga adicional | Carga externa, com a medida da base |
| Amplitude | Completa | Manter | Completa |
| Lateralidade | Bilateral | Manter | Bilateral |

Se o treino de hoje usa 5 kg e o próximo 7 kg, os valores de 5.000 g e 7.000 g pertencem às séries da mesma variação. O número de repetições e a altura do apoio também ficam na série. Passar os pés de 30 para 45 cm continua na mesma variação.

## Qual é o papel de cada vínculo?

- **Derivação** conserva a única revisão escolhida como ponto de partida.
- **Composição** reúne opções reutilizáveis de dimensões diferentes. “Carga adicional” pode ser usada em uma flexão e em uma barra, com equipamentos apropriados a cada uma.
- **Progressão, regressão e alternativa** orientam caminhos entre identidades conforme o objetivo. Exigem configuração própria. Aplicar “diamante” não cria automaticamente uma etapa mais avançada.

## Fluxo proposto no Android

1. Escolher o exercício-base e manter o ID da revisão mostrada.
2. Oferecer as opções aplicáveis ao movimento. Uma opção por dimensão exclusiva. Permitir manter, trocar ou limpar um campo opcional. Voltar à configuração da base é diferente de limpar.
3. Conferir o resultado completo, incluindo equipamentos e instruções. Mostrar o que foi herdado, alterado e removido. Resistência adicional pede carga externa e assistência pede elástico ou contrapeso, tanto para repetições quanto para segundos. Apoio elevado pede a altura na meta.
4. Detectar opções incompatíveis antes de salvar. Se a escolha conflitar com uma opção herdada, mostrar a substituição. Se houver duas escolhas explícitas para a mesma dimensão, pedir que o usuário escolha uma.
5. Comparar a configuração resultante com as variações da mesma família. Se uma já existir, abrir a existente em vez de criar outra igual. A ordem dos toques e o nome digitado não devem determinar equivalência. Não fundir históricos automaticamente.
6. Confirmar uma vez e persistir localmente a identidade, a revisão resolvida e as escolhas em uma transação. Se a revisão de origem mudou durante a prévia, pedir nova conferência. Cancelar deixa o banco intacto.

## Regras complementares

Estas regras foram sugeridas durante a análise e aprovadas pelo usuário.

### Composição

1. **Resistência**. Só o corpo, carga, elástico ou contrapeso, uma por variação. Vale para repetições e para segundos, conforme o [registro de séries](REGISTRO.md).
2. **Lateralidade**. É uma dimensão como as outras. Escolher unilateral faz a série pedir os dois lados.
3. **Nome**. O aplicativo sugere um nome a partir das escolhas, e o usuário pode mudar.
4. **Equivalência**. Compara características, medida, tipo de resistência e equipamento. Nome, instruções, músculos, altura e carga não contam.
5. **Opções próprias**. O usuário pode criar opções dentro das dimensões existentes e indicar em quais movimentos elas valem.
6. **Músculos e instruções**. São copiados da base, com aviso para revisar.
7. **Meta e próximo passo**. A variação começa sem histórico e sem meta, e o aplicativo pede a faixa. Pode oferecer a variação como próximo passo da base, mas só cria o vínculo após confirmação.

### Altura do apoio

8. A altura é registrada por série, em centímetros inteiros, e só existe em variações com apoio elevado.
9. A opção de apoio define o sentido da dificuldade. Com **pés elevados**, subir a altura avança. Com **mãos elevadas**, baixar a altura avança.
10. O usuário define o tamanho do passo e, se quiser, uma altura-limite. Com mãos elevadas, o limite padrão é o chão.
11. Todas as séries de trabalho precisam usar a altura da meta ou uma mais difícil. Uma altura mais fácil não gera avanço.
12. Em exercício unilateral, a altura vale para os dois lados.

## Relação com a regra de evolução

Cada exercício define se avança por altura, resistência ou exercício. A [regra de evolução](EVOLUCAO.md) descreve o passo e o limite de cada caso.

## Organização do banco a avaliar

| Conceito futuro | Função | Relação |
| --- | --- | --- |
| Dimensão | Define a pergunta, como posição das mãos | Uma dimensão possui várias opções |
| Opção versionada | Identifica uma característica com significado estável | Uma opção pode ser usada por várias revisões |
| Aplicabilidade | Restringe opções por família de movimento | Muitas opções para muitas famílias |
| Escolha da revisão | Registra qual opção foi aplicada e sua procedência | Uma escolha por dimensão exclusiva e revisão |
| Revisão completa | Guarda o resultado efetivo para consulta offline e histórico | Uma identidade tem uma ou mais revisões |

A configuração resolvida conserva as medidas, os equipamentos e os valores efetivos da época. Guardar também a intenção permite distinguir “mantive o valor herdado” de “fixei esse valor por escolha própria”. Limpeza explícita precisa de representação própria. Equipamentos e músculos podem ter vários itens. Carga externa, assistência e peso corporal são opções distintas e não podem se sobrescrever silenciosamente. A altura e a carga da meta ficam fora da revisão, para que avançar não crie outra revisão.

## Cenários de aceite para a fase de construção

| Cenário | Resultado observável |
| --- | --- |
| Combinar pés elevados, diamante e carga em ordens diferentes | Mesma configuração efetiva. Apenas uma variação confirmada. |
| Escolher pés elevados e mãos elevadas como inclinações opostas | Mostrar conflito na dimensão de apoio relativo. |
| Aplicar posição das mãos em diamante à barra fixa | Opção indisponível para essa família no catálogo inicial. |
| Selecionar assistência e carga adicional juntas | Impedir a confirmação no modelo inicial. |
| Derivar de uma flexão já declinada e trocar apenas as mãos | Herdar a inclinação da revisão escolhida. |
| Adicionar carga a uma barra e a uma flexão | Reutilizar a opção, preservar identidades e históricos independentes. |
| Alterar de 5 para 7 kg no treino | Registrar outra série na mesma variação. |
| Passar os pés de 30 para 45 cm na flexão declinada | Registrar na mesma variação. |
| Compor uma variação igual a outra já salva, com nome diferente | Abrir a existente. Não criar outra. |
| Compor prancha com carga adicional | Aceitar. A série pede segundos e carga. |
| Escolher unilateral em uma remada | Criar uma variação cuja série pede os dois lados. |
| Criar uma pegada própria para barra | Oferecer nas barras e não nas flexões. |
| Salvar uma variação nova | Começar sem meta e pedir a faixa. Não alterar o próximo passo da base sem confirmação. |
| Flexão declinada 3 × 8–12 a 30 cm e 5 kg, avançando por altura, passo de 15 cm. Fez 12, 12, 12 | Sugerir 45 cm com os mesmos 5 kg, mirando 8 ou mais. |
| Mesma flexão, avançando por carga, passo de 2,5 kg. Fez 12, 12, 12 | Sugerir 7,5 kg com os mesmos 30 cm. |
| Mesma flexão com meta de 45 cm. Fez 12, 12, 12 a 30 cm | Manter a meta de 45 cm. |
| Flexão com mãos a 40 cm, avançando por altura, passo de 10 cm. Fez 12, 12, 12 | Sugerir 30 cm. |
| Flexão com mãos a 10 cm, passo de 10 cm. Fez 12, 12, 12 | Sugerir o próximo exercício, como flexão tradicional. |
| Barra assistida com 20 kg de ajuda, avançando por resistência, com barra fixa como próximo exercício. Completou o topo | Sugerir reduzir a ajuda. A barra fixa só aparece quando a ajuda chegaria a zero. |
| Mudar a descrição da opção no catálogo mais tarde | Preservar a leitura das séries anteriores. |
| Cancelar ou falhar no meio da gravação | Nenhum cadastro incompleto. |
| Abrir o aplicativo sem servidor e sem internet | Poder consultar a base local, compor, salvar e reabrir. |

## Alternativas consideradas

| Tema | Escolha | Alternativa descartada |
| --- | --- | --- |
| Altura do apoio | Parte da meta, para acompanhar a evolução em uma só variação | Só anotar, que ignoraria a altura ao sugerir. Uma variação por altura, que multiplicaria os cadastros |
| Altura e carga juntas | Avançar por uma coisa só | Avançar pelas duas, que exigiria definir uma ordem entre elas |

## Limite da primeira etapa

O Kotlin deverá resolver a composição usando dados locais. Um catálogo inicial embarcado permite o primeiro uso em modo avião. A distribuição de atualizações por FastAPI é uma proposta. Antes da integração, definir como identificar versões, descartar uma atualização inválida e preservar escolhas personalizadas. O modelo não exige sincronização dos treinos para funcionar.
