# Modelo SQLite v1

A fonte de verdade é o banco local. O harness abre uma conexão por processo. Ativa chaves estrangeiras, usa tabelas STRICT e executa a migração dentro de uma transação. O número de versão fica em `PRAGMA user_version`. As datas geradas pelo SQLite são UTC. O banco persistente do laboratório começa vazio.

```mermaid
erDiagram
    exercise ||--|{ revision : possui
    revision o|--o{ exercise : origina
    workout ||--o{ entry : inclui
    revision ||--o{ entry : identifica
    entry ||--|{ workout_set : registra
    revision ||--o{ goal : recebe
```

| Entidade | Responsabilidade |
| --- | --- |
| exercise | ID estável e revisão de origem opcional. Um exercício raiz não tem pai. |
| revision | Nome, modalidade, medida, equipamento e instruções de uma versão. A maior chave da identidade define a versão corrente. |
| catalog | Visão de leitura com uma linha por exercício e IDs da origem. |
| workout | Sessão com abertura, encerramento opcional e peso corporal em gramas. |
| entry | Vínculo da sessão com a revisão e descrição da configuração, como “pegada pronada”. |
| workout_set | Série numerada por exercício na sessão, com medidas e técnica autodeclarada. |
| goal | Registro de uma decisão manual ou aceita. A linha mais recente da revisão é a meta vigente. |

## Escritas e unidades

- A identidade nasce junto com sua primeira revisão. Falha de validação desfaz as duas escritas. Uma origem precisa existir antes do filho e não muda.
- Cada série é uma transação independente. O primeiro registro cria a entrada. O serviço impede trocar de revisão ou configuração no meio daquele exercício na sessão.
- Carga externa e contrapeso usam inteiros em gramas. O menu converte kg para g. O peso corporal fica separado. Elástico é um identificador informado pelo usuário, sem equivalência automática em kg.
- `reps` recebe contagem. `tempo` recebe segundos. `carga` recebe repetições e carga externa positiva. `assistida` recebe repetições e exatamente um tipo de assistência, elástico ou contrapeso.
- Séries de uma sessão encerrada ficam protegidas contra edição e exclusão pelas operações normais. A revisão antiga permanece acessível. Ainda não há fluxo de correção de erros no menu.
- O serviço normaliza nomes e valida duplicidade. Chamadas SQL diretas podem contornar regras do serviço. Acesso direto ao arquivo não é uma interface de edição.

## Consultas para inspecionar o laboratório

Todas as variações diretas e indiretas de uma base, substituindo `:base` pelo ID escolhido.

```sql
WITH RECURSIVE family(id, name, depth) AS (
  SELECT id, name, 0 FROM catalog WHERE id = :base
  UNION ALL
  SELECT c.id, c.name, f.depth + 1
  FROM catalog c JOIN family f ON c.parent_id = f.id
)
SELECT * FROM family ORDER BY depth, id;
```

Histórico por versão, incluindo as sessões em andamento. A revisão identifica o nome observado na época.

```sql
SELECT w.id, w.started_at, w.finished_at, r.name, r.metric, e.setup,
       s.position, s.reps, s.seconds, s.added_g, s.band, s.assistance_g
FROM workout w
JOIN entry e ON e.workout_id = w.id
JOIN revision r ON r.id = e.revision_id
JOIN workout_set s ON s.entry_id = e.id
WHERE r.exercise_id = :exercise
ORDER BY w.id DESC, s.position;
```

## Passagem para Android

O adaptador de laboratório depende de `node:sqlite` e do sistema de arquivos do computador. No Android, a implementação futura será em Kotlin. Avaliar Room, verificar a compatibilidade do motor SQLite com STRICT e conferir as chaves estrangeiras. Implementar a progressão em Kotlin com base nos critérios da [regra de evolução](EVOLUCAO.md), que substitui a regra do laboratório. Validar migração, interrupção durante gravação e restauração em dispositivo antes de confiar dados reais ao app. A API FastAPI não deve abrir o arquivo SQLite do aparelho.

Fichas planejadas devem ter tabelas próprias na etapa de planejamento. Alterar uma ficha não deve alterar `entry` ou `workout_set`. O esquema inicial cobre o treino executado.
