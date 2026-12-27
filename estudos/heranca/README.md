# Como uma variação nasce e evolui

Estudo executável sobre o modelo v1 do Topo. O exemplo abre apenas SQLite em memória. A versão atual do menu e o arquivo pessoal continuam na v1. O script 002.sql é uma experiência de migração e não deve ser aplicado diretamente ao banco do aplicativo, cujo adaptador ainda aceita somente a v1.

## Experimente

Na raiz do projeto, com Node.js 24 ou superior, execute os comandos a seguir. Nenhuma instalação de pacote é necessária.

```powershell
node estudos/heranca/exemplo.ts
node --test estudos/heranca/modelo.test.ts
```

No Windows, o arquivo `estudos\heranca\estudo.cmd` também executa o exemplo e os testes. O exemplo usa dados fictícios. Para variar o cenário, edite os argumentos de `s.derive` no exemplo e rode novamente.

## 1. Identidade e origem

O ID do exercício responde “qual movimento estou acompanhando?”. O ID da revisão responde “qual descrição estava em uso?”. Uma identidade pode ter várias revisões. Cada revisão pertence a uma identidade. A família nasce do campo opcional `exercise.parent_revision_id`. O exercício de origem deve existir antes da cópia. Um filho possui uma única origem direta. Uma revisão pode originar vários filhos.

O cadastro seleciona uma base, mostra os dados copiados, pede outro nome e permite substituir campos. Ao confirmar, o serviço lê a revisão corrente, cria a identidade, salva a revisão completa e grava seus músculos em uma transação. Uma falha desfaz a operação inteira. No Android, vale enviar a revisão exibida na prévia e pedir uma nova conferência se a base mudar antes de salvar.

**Exemplo com IDs ilustrativos**. A barra fixa tem ID 10 e revisão 31. A variação assistida ganha ID 11 e revisão 32. Sua origem é 31. Uma edição na barra produz a revisão 33 do exercício 10. O filho 11 ainda aponta para 31. Uma variação criada agora a partir de 10 usa 33. Uma neta de 11 usa a revisão corrente de 11. As consultas de treino leem diretamente a revisão realizada, sem percorrer os ancestrais.

## 2. Biomecânica e herança

| Ação no cadastro | Entrada no exemplo | Resultado salvo |
| --- | --- | --- |
| Manter a pegada | Omitir `grip` | Copia o valor da revisão de origem. |
| Trocar a pegada | `grip: 'neutra'` | O filho usa neutra. |
| Limpar um campo opcional | `grip: null` | Fica sem valor, inclusive em leituras futuras. |
| Manter grupos musculares | Omitir `muscles` | Copia todas as linhas para a nova revisão. |
| Trocar os grupos | `muscles: {dorsal:'principal'}` | Substitui a lista inteira. |
| Limpar a lista | `muscles: {}` | A nova revisão não tem músculos cadastrados. |

Movimento, pegada, amplitude e lateralidade pertencem à revisão. Cada músculo pode aparecer em várias revisões, com um papel por revisão. Os papéis disponíveis são principal, secundário e estabilizador. Os exemplos são rótulos de cadastro. A cada troca de técnica, convém revisar os grupos e as instruções herdadas.

**Cópia ou vínculo vivo?** A cópia ocupa algumas linhas extras, mas simplifica leitura offline, depuração e reprodução do histórico. Uma referência viva exigiria decidir se cada alteração deve atingir netos, como preservar limpezas explícitas e como reconstruir a configuração passada. O estudo guarda os valores finais e a origem. Duas entradas iguais não revelam se alguém redigitou o mesmo valor. Se futuramente for necessário sincronizar seletivamente, registre também a intenção por campo e gere uma nova revisão após confirmação.

## 3. Medição

| Camada | O que guarda | Exemplo |
| --- | --- | --- |
| revision | O formato permitido da série | assistida |
| workout | Dados da sessão | peso corporal opcional em gramas |
| entry | Exercício na sessão e configuração complementar | revisão 32, elástico preso ao pé |
| workout_set | Resultado observado | 6 repetições, elástico E1, execução boa |
| goal | Decisão manual ou aceita para uma revisão | 16 repetições na sessão |

Os formatos são repetições, carga com repetições, assistência com repetições e duração em segundos. A assistência exige elástico identificado ou contrapeso em gramas. A medida de carga externa do supino é a carga levantada. Na barra com cinto é o peso extra. O estudo não soma automaticamente o peso corporal.

**Regra prática**. Variar a carga de 5 para 7 kg costuma mudar só a série. Trocar E1 por E2 também. Uma técnica com histórico próprio ou uma troca de perfil de medição justifica outra variação. Corrigir uma instrução gera nova revisão da mesma identidade. A v1 associa sugestões e metas à revisão, então até uma correção textual reinicia a comparação. Esse comportamento continua nesta experiência.

## 4. Relacionamentos

| Vínculo | Onde é salvo | Como consultar |
| --- | --- | --- |
| Derivação | Identidade do filho aponta para a revisão de origem | Ler a origem ou localizar os filhos de uma identidade. |
| Progressão | Uma linha de A para B em um contexto | Em A, mostrar B como próximo passo. |
| Regressão | Calculada a partir da progressão | Em B, mostrar A como passo anterior. |
| Alternativa | Uma linha com os IDs em ordem crescente | Exibir nos dois sentidos, dentro do contexto. |

A árvore de origem e a rede de opções são independentes. A barra com elástico pode nascer da barra livre e vir antes dela numa trilha pessoal. Uma alternativa fica disponível no contexto escolhido. Nenhum vínculo é propagado para os filhos. O modelo aceita ramificações e mais de uma rota para o mesmo objetivo. Uma verificação recursiva bloqueia ciclos de progressão dentro da mesma trilha. Uma alternativa de uma alternativa não vira automaticamente uma alternativa da primeira.

Os vínculos de progressão usam identidades estáveis. Trocar o nome preserva as conexões. Se a mudança altera a natureza do movimento, crie outro exercício ou revise esses vínculos. O mapa de opções não altera metas nem autoriza avançar sozinho.

## Consultas úteis

Consultar o valor original, o valor atual do pai e o do filho. A comparação detecta diferenças de valor, sem presumir intenção.

```sql
SELECT child.name, original.grip AS pegada_na_origem,
       latest.grip AS pegada_atual_do_pai, current.grip AS pegada_do_filho
FROM catalog child
JOIN revision original ON original.id=child.parent_revision_id
JOIN catalog parent ON parent.id=original.exercise_id
JOIN revision latest ON latest.id=parent.revision_id
JOIN revision current ON current.id=child.revision_id
WHERE child.id=:filho;
```

Ver os caminhos disponíveis a partir de uma identidade e um contexto.

```sql
SELECT n.kind, c.name
FROM neighbors n JOIN catalog c ON c.id=n.target
WHERE n.source=:id AND n.context=:contexto
ORDER BY n.kind,c.name;
```

## Limites do estudo

A lista de músculos e os contextos usam texto normalizado. A API grava os músculos em conjunto com a revisão. Antes de integrar ao app, convém impedir também a inserção avulsa de músculos em revisões já publicadas por SQL direto, definir um vocabulário pesquisável e separar alterações puramente textuais de alterações que afetam comparabilidade. Ainda não há motor de critérios para mudar de exercício, tela Android ou atualização do banco real.

Arquivos de referência — [estrutura SQLite](002.sql), [operações](modelo.ts), [demonstração](exemplo.ts) e [testes](modelo.test.ts).
