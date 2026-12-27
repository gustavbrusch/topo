# Arquitetura de dados e API • especificação

**Estado** — aprovados pelo usuário em 27 de dezembro de 2026: as quatro decisões de arquitetura, as regras para as lacunas e os três complementos. Os contratos da FastAPI, o uso do Room, o mecanismo da cópia e os detalhes do SQL seguem como proposta, a confirmar na construção. Nada foi implementado. O SQL abaixo foi executado somente em memória, no computador.

## Resumo

1. O esquema v1 do laboratório não atende às quatro especificações aprovadas. O banco do Android nasce com um esquema próprio, em vez de herdar o v1 por migração.
2. Cada perfil tem **o próprio arquivo SQLite**. Separar, exportar, restaurar e excluir passam a ser operações sobre um arquivo.
3. A proposta é que a FastAPI distribua **somente o catálogo**, em pacotes versionados e imutáveis. Ela não receberia treinos, medidas nem perfis e não precisaria de login nem de banco próprio.

## Requisitos e premissas

| Tipo | Requisito |
| --- | --- |
| Funcional | Compor variações, registrar séries com lados e resistência, corrigir sem perder o original, sugerir avanço, manter perfis e medidas |
| Disponibilidade | Tudo o que é do treino funciona sem rede e sem servidor |
| Durabilidade | Uma série confirmada na tela sobrevive ao fechamento do aplicativo e à falta de energia |
| Privacidade | Dados pessoais ficam no aparelho, salvo se a pessoa ligar a cópia da conta Google ou exportar um arquivo |
| Restrições | Uma pessoa desenvolvendo, Kotlin, FastAPI e SQLite já escolhidos |

Premissa de volume, a confirmar com uso real: 4 treinos por semana, 5 exercícios e 4 séries cada, cerca de 4.200 séries por ano. Isso não exige particionar, guardar totais nem usar cache no aparelho.

## Visão geral

```mermaid
flowchart LR
  subgraph Aparelho
    UI[Telas] --> R[Regras em Kotlin puro]
    R --> D[Repositórios]
    D --> A[(aparelho.db<br/>lista de perfis e PIN)]
    D --> P1[(perfil-1.db)]
    D --> P2[(perfil-2.db)]
    C[Catálogo local<br/>embarcado ou baixado] --> R
  end
  subgraph Servidor
    F[FastAPI] --> K[Pacotes imutáveis do catálogo]
  end
  F -. só leitura, opcional .-> C
```

As regras de avanço não conhecem banco, tela nem rede. O treino nunca espera pelo servidor.

## O que falta no esquema v1

| Regra aprovada | Situação no v1 | Consequência |
| --- | --- | --- |
| Medida e resistência separadas | Um só campo `metric` | Prancha com carga é recusada |
| Dois lados na mesma série | Um resultado por série | Unilateral não pode ser registrado |
| Tentativa com zero | `CHECK (reps > 0)` | Tentativa é recusada |
| Corrigir após encerrar, guardando o original | Alteração e exclusão bloqueadas, sem alternativa | Erro de digitação é definitivo |
| Aquecimento fora da avaliação | Sem campo | Aquecimento entra no total |
| Meta como séries × faixa, com passo | Um total por meta | A regra de evolução não pode ser calculada |
| Corrigir texto não apaga a meta | Meta ligada à revisão | A meta some a cada correção |
| Mesmo exercício uma vez por treino, com a revisão do início | Unicidade por treino e revisão | O banco aceita o exercício duas vezes no mesmo treino. Só o serviço impede |
| Elástico com identidade | Texto livre | Renomear divide o histórico |
| Excluir um perfil | Gatilhos impedem apagar revisões e séries | A exclusão falharia em um banco compartilhado |
| Variação equivalente não é duplicada | Só o nome é comparado, no serviço | Configurações iguais viram cadastros diferentes |

## Lacunas definidas com o usuário

Estes pontos surgiram ao cruzar os documentos. O usuário escolheu cada regra em 27 de dezembro de 2026. A última coluna mostra como o modelo proposto atende.

| Tema | Regra escolhida | No modelo |
| --- | --- | --- |
| Trocar pegada, equipamento ou outra característica | Com histórico, o aplicativo cria uma variação. O exercício antigo mantém histórico e meta | A assinatura não muda depois do primeiro treino |
| Recusar uma sugestão | O aviso só volta se o topo for completado de novo em outro treino do exercício | `suggestion_refusal` guarda a meta e o treino recusados |
| Topos completados no passado | Vale a meta do dia. Mudar a meta não altera o resumo antigo | `entry.goal_id` aponta para a meta daquele treino |
| Dia do treino | Conta no dia em que começou, pelo horário do celular | `local_date` é gravada no início e não muda |
| Treino encerrado que não deveria existir | Sai do histórico, do resumo e das sugestões, e pode ser recuperado | `removed_at` no treino |
| Peso ou medida digitada errada | Corrigir ou apagar direto, sem guardar o original | Alteração e exclusão liberadas nessas duas tabelas |
| Cópia da conta Google | Opcional, começa desligada | Ver [Cópia opcional na conta Google](#cópia-opcional-na-conta-google) |

Complementos sugeridos durante a análise e aprovados pelo usuário:

- Remover ou recuperar um treino recalcula a sugestão. Uma meta já aceita não muda, como nas correções de série.
- O peso informado em um treino removido continua no histórico de peso, porque é uma medida real. Pode ser apagado separadamente.
- Só um treino encerrado pode ser removido. Descartar um treino aberto ainda não tem regra.

## Decisão 1 • Um arquivo por perfil

| Critério | Um arquivo por perfil | Um banco com `profile_id` |
| --- | --- | --- |
| Isolar dados | Garantido pelo arquivo | Depende de toda consulta filtrar certo |
| Excluir perfil | Apagar o arquivo e os auxiliares | Apagar em cascata, contornando os gatilhos de histórico |
| Exportar | Cópia consistente do arquivo | Extrair e remontar um subconjunto |
| Restaurar como perfil novo | Validar e guardar outro arquivo | Renumerar todos os IDs |
| Migrar versão | Uma vez por perfil, ao abrir | Uma vez |
| Comparar perfis | Exige abrir dois arquivos | Consulta direta |

**Escolha:** um arquivo por perfil. A seção “Efeito no banco” de [Perfil e métricas](PERFIL.md) já segue esta escolha. A comparação entre pessoas não está no escopo.

O `aparelho.db` guarda o nome do arquivo de cada perfil, uma cópia do nome para a lista e a verificação do PIN. O PIN não viaja na cópia exportada.

## Decisão 2 • Começar um esquema novo no Android

O projeto não tem banco pessoal do laboratório para preservar, pois `data/` não existe. Levar o v1 para o Android traria limitações que seriam desfeitas na primeira migração. O Android começa na própria versão 1, e o laboratório continua como referência.

A exigência de migrações numeradas passa a valer desde a primeira versão instalada no Android. Se aparecer um banco do laboratório com dados úteis, a saída é um importador, não uma migração.

## Decisão 3 • Versões da série em vez de alteração

Revisões e metas já funcionam como uma lista em que a linha mais recente vale. A série passa a usar a mesma ideia:

- `workout_set` diz qual é a série. `set_version` guarda o resultado.
- Com o treino aberto, corrigir substitui a versão, sem deixar marca.
- Com o treino encerrado, corrigir acrescenta uma versão. A primeira é o valor original.
- Remover acrescenta uma versão marcada como removida, que pode ser recuperada.

Os dois lados ficam na mesma linha. Assim cada série é gravada por inteiro com um único comando.

## Decisão 4 • Meta em cadeia

Uma linha de meta reúne séries, faixa, carga ou elástico, altura, o que avança, passo, limite e próximo exercício. Qualquer mudança cria outra linha que aponta para a anterior, e cada meta só pode ter uma sucessora.

Isso resolve a sugestão desatualizada no próprio banco: se a meta mudou enquanto a sugestão estava aberta, a gravação falha. O aplicativo ainda recalcula a sugestão antes de aceitar, porque uma correção de série também pode invalidá-la.

## Modelo proposto

```mermaid
erDiagram
  exercise ||--|{ revision : possui
  revision o|--o{ exercise : origina
  revision ||--o{ revision_choice : combina
  option ||--o{ revision_choice : descreve
  exercise ||--o{ goal : "tem metas"
  workout ||--o{ entry : inclui
  exercise ||--o{ entry : "treinado em"
  goal o|--o{ entry : "valia em"
  entry ||--|{ workout_set : contem
  workout_set ||--|{ set_version : "tem versões"
  band o|--o{ set_version : usa
  workout o|--o| body_weight : informa
```

- **Unidades:** gramas, segundos, repetições, centímetros para apoio e milímetros para o corpo, sempre inteiros. `amount` é repetição ou segundo conforme `unit` da revisão, que não muda.
- **Lados:** em exercício unilateral, `amount` é o esquerdo e `amount_right` é o direito. Peso ou elástico direito vazio significa igual ao esquerdo.
- **Assinatura:** texto canônico com medida, resistência, lateralidade, opções por ID e equipamentos, em ordem fixa. Músculos, nome, instruções, altura e carga ficam fora. O Kotlin calcula, e o banco impede repetição na mesma família.
- **Nomes:** `name_key` é o nome sem diferença de maiúsculas e espaços, calculado no Kotlin, porque o `lower()` do SQLite não trata letras acentuadas.
- **Opções:** ao usar uma opção do catálogo, o perfil copia aquela versão. O arquivo fica completo sozinho, e mudar o catálogo não altera o passado.

<details>
<summary>SQL do arquivo de perfil</summary>

```sql
PRAGMA application_id = 1416589423;

CREATE TABLE profile (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  name TEXT NOT NULL CHECK (length(trim(name)) > 0),
  height_mm INTEGER CHECK (height_mm > 0),
  born_on TEXT,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
) STRICT;

-- Características copiadas do catálogo ou criadas pelo usuário.
CREATE TABLE option (
  id TEXT NOT NULL,
  version INTEGER NOT NULL CHECK (version > 0),
  dimension TEXT NOT NULL,
  label TEXT NOT NULL CHECK (length(trim(label)) > 0),
  custom INTEGER NOT NULL DEFAULT 0 CHECK (custom IN (0,1)),
  PRIMARY KEY (id, version),
  UNIQUE (id, version, dimension)
) STRICT;
CREATE TABLE option_movement (
  option_id TEXT NOT NULL,
  option_version INTEGER NOT NULL,
  movement TEXT NOT NULL,
  PRIMARY KEY (option_id, option_version, movement),
  FOREIGN KEY (option_id, option_version) REFERENCES option(id, version)
) STRICT;

-- rank maior significa menos ajuda.
CREATE TABLE band (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL CHECK (length(trim(name)) > 0),
  name_key TEXT NOT NULL UNIQUE,
  rank INTEGER NOT NULL,
  archived_at TEXT
) STRICT;

CREATE TABLE exercise (
  id INTEGER PRIMARY KEY,
  root_id INTEGER REFERENCES exercise(id),
  parent_revision_id INTEGER REFERENCES revision(id),
  current_revision_id INTEGER NOT NULL,
  movement TEXT NOT NULL,
  name_key TEXT NOT NULL UNIQUE,
  signature TEXT NOT NULL,
  catalog_id TEXT,
  archived_at TEXT,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CHECK ((root_id IS NULL) = (parent_revision_id IS NULL)),
  FOREIGN KEY (current_revision_id, id) REFERENCES revision(id, exercise_id)
    DEFERRABLE INITIALLY DEFERRED
) STRICT;
CREATE UNIQUE INDEX one_configuration ON exercise(coalesce(root_id, id), signature);
CREATE INDEX exercise_children ON exercise(parent_revision_id);

CREATE TABLE revision (
  id INTEGER PRIMARY KEY,
  exercise_id INTEGER NOT NULL REFERENCES exercise(id),
  name TEXT NOT NULL CHECK (length(trim(name)) > 0),
  modality TEXT NOT NULL CHECK (modality IN ('musculacao','calistenia')),
  unit TEXT NOT NULL CHECK (unit IN ('reps','segundos')),
  resistance TEXT NOT NULL CHECK (resistance IN ('corpo','carga','elastico','contrapeso')),
  laterality TEXT NOT NULL CHECK (laterality IN ('bilateral','unilateral','alternada')),
  harder_height TEXT CHECK (harder_height IN ('subir','descer')),
  signature TEXT NOT NULL,
  instructions TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (id, exercise_id)
) STRICT;
CREATE INDEX revision_history ON revision(exercise_id, id DESC);

CREATE TABLE revision_choice (
  revision_id INTEGER NOT NULL REFERENCES revision(id),
  dimension TEXT NOT NULL,
  intent TEXT NOT NULL CHECK (intent IN ('herdada','escolhida','limpa')),
  option_id TEXT,
  option_version INTEGER,
  PRIMARY KEY (revision_id, dimension),
  CHECK ((intent = 'limpa') = (option_id IS NULL)),
  CHECK ((option_id IS NULL) = (option_version IS NULL)),
  FOREIGN KEY (option_id, option_version, dimension) REFERENCES option(id, version, dimension)
) STRICT;
CREATE TABLE revision_equipment (
  revision_id INTEGER NOT NULL REFERENCES revision(id),
  name_key TEXT NOT NULL,
  name TEXT NOT NULL,
  PRIMARY KEY (revision_id, name_key)
) STRICT;
CREATE TABLE revision_muscle (
  revision_id INTEGER NOT NULL REFERENCES revision(id),
  muscle TEXT NOT NULL,
  role TEXT NOT NULL CHECK (role IN ('principal','secundario','estabilizador')),
  PRIMARY KEY (revision_id, muscle)
) STRICT;

CREATE TABLE workout (
  id INTEGER PRIMARY KEY,
  started_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  local_date TEXT NOT NULL,
  finished_at TEXT,
  removed_at TEXT,
  CHECK (removed_at IS NULL OR finished_at IS NOT NULL)
) STRICT;
CREATE UNIQUE INDEX one_open_workout ON workout((1)) WHERE finished_at IS NULL;
CREATE INDEX workout_by_date ON workout(local_date);

CREATE TABLE goal (
  id INTEGER PRIMARY KEY,
  exercise_id INTEGER NOT NULL REFERENCES exercise(id),
  previous_id INTEGER UNIQUE,
  sets INTEGER NOT NULL CHECK (sets > 0),
  low INTEGER NOT NULL CHECK (low > 0),
  high INTEGER NOT NULL,
  weight_g INTEGER CHECK (weight_g > 0),
  band_id INTEGER REFERENCES band(id),
  height_cm INTEGER CHECK (height_cm >= 0),
  advance_by TEXT NOT NULL CHECK (advance_by IN ('altura','resistencia','exercicio')),
  step_g INTEGER CHECK (step_g > 0),
  step_cm INTEGER CHECK (step_cm > 0),
  limit_g INTEGER CHECK (limit_g >= 0),
  limit_cm INTEGER CHECK (limit_cm >= 0),
  next_exercise_id INTEGER REFERENCES exercise(id),
  origin TEXT NOT NULL CHECK (origin IN ('manual','aceita')),
  source_entry_id INTEGER REFERENCES entry(id),
  reason TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (id, exercise_id),
  CHECK (high >= low),
  CHECK (weight_g IS NULL OR band_id IS NULL),
  CHECK (advance_by <> 'altura' OR (height_cm IS NOT NULL AND step_cm IS NOT NULL)),
  CHECK (advance_by <> 'resistencia' OR band_id IS NOT NULL
    OR (weight_g IS NOT NULL AND step_g IS NOT NULL)),
  CHECK (next_exercise_id IS NULL OR next_exercise_id <> exercise_id),
  CHECK (origin <> 'aceita' OR source_entry_id IS NOT NULL),
  FOREIGN KEY (previous_id, exercise_id) REFERENCES goal(id, exercise_id)
) STRICT;
CREATE UNIQUE INDEX one_first_goal ON goal(exercise_id) WHERE previous_id IS NULL;
CREATE INDEX goals_by_exercise ON goal(exercise_id, id DESC);

CREATE TABLE entry (
  id INTEGER PRIMARY KEY,
  workout_id INTEGER NOT NULL REFERENCES workout(id),
  exercise_id INTEGER NOT NULL REFERENCES exercise(id),
  revision_id INTEGER NOT NULL,
  goal_id INTEGER,
  setup TEXT NOT NULL DEFAULT '',
  UNIQUE (workout_id, exercise_id),
  FOREIGN KEY (revision_id, exercise_id) REFERENCES revision(id, exercise_id),
  FOREIGN KEY (goal_id, exercise_id) REFERENCES goal(id, exercise_id)
) STRICT;
CREATE INDEX entry_history ON entry(exercise_id, workout_id DESC);

CREATE TABLE workout_set (
  id INTEGER PRIMARY KEY,
  entry_id INTEGER NOT NULL REFERENCES entry(id),
  position INTEGER NOT NULL CHECK (position > 0),
  UNIQUE (entry_id, position)
) STRICT;
CREATE TABLE set_version (
  id INTEGER PRIMARY KEY,
  set_id INTEGER NOT NULL REFERENCES workout_set(id),
  kind TEXT NOT NULL CHECK (kind IN ('trabalho','aquecimento')),
  form TEXT NOT NULL CHECK (form IN ('boa','parcial','nao_avaliada')),
  amount INTEGER CHECK (amount >= 0),
  amount_right INTEGER CHECK (amount_right >= 0),
  weight_g INTEGER CHECK (weight_g > 0),
  weight_right_g INTEGER CHECK (weight_right_g > 0),
  band_id INTEGER REFERENCES band(id),
  band_right_id INTEGER REFERENCES band(id),
  height_cm INTEGER CHECK (height_cm >= 0),
  removed INTEGER NOT NULL DEFAULT 0 CHECK (removed IN (0,1)),
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CHECK (amount IS NOT NULL OR amount_right IS NOT NULL),
  CHECK (weight_right_g IS NULL OR weight_g IS NOT NULL),
  CHECK (band_right_id IS NULL OR band_id IS NOT NULL)
) STRICT;
CREATE INDEX latest_version ON set_version(set_id, id DESC);

CREATE VIEW current_set AS
SELECT s.entry_id, s.position, v.*
FROM workout_set s JOIN set_version v ON v.id =
  (SELECT max(id) FROM set_version WHERE set_id = s.id)
WHERE v.removed = 0;

-- Histórico, resumo e sugestões leem daqui. O treino aberto e os removidos ficam fora.
CREATE VIEW counted_workout AS
SELECT * FROM workout WHERE finished_at IS NOT NULL AND removed_at IS NULL;

CREATE TABLE suggestion_refusal (
  goal_id INTEGER NOT NULL REFERENCES goal(id),
  entry_id INTEGER NOT NULL REFERENCES entry(id),
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (goal_id, entry_id)
) STRICT;

CREATE TABLE body_weight (
  id INTEGER PRIMARY KEY,
  measured_on TEXT NOT NULL,
  weight_g INTEGER NOT NULL CHECK (weight_g > 0),
  workout_id INTEGER UNIQUE REFERENCES workout(id),
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
) STRICT;
CREATE TABLE body_measure (
  id INTEGER PRIMARY KEY,
  measured_on TEXT NOT NULL,
  kind TEXT NOT NULL CHECK (length(trim(kind)) > 0),
  value_mm INTEGER NOT NULL CHECK (value_mm > 0),
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
) STRICT;
CREATE INDEX weight_by_date ON body_weight(measured_on);
CREATE INDEX measure_by_kind ON body_measure(kind, measured_on);

-- Histórico: o que já aconteceu não é reescrito.
CREATE TRIGGER fixed_lineage BEFORE UPDATE OF id, root_id, parent_revision_id ON exercise
BEGIN SELECT RAISE(ABORT, 'Origem imutável'); END;
CREATE TRIGGER fixed_revision BEFORE UPDATE ON revision
BEGIN SELECT RAISE(ABORT, 'Crie outra revisão'); END;
CREATE TRIGGER keep_revision BEFORE DELETE ON revision
BEGIN SELECT RAISE(ABORT, 'Preserve o histórico'); END;
CREATE TRIGGER fixed_option BEFORE UPDATE ON option
BEGIN SELECT RAISE(ABORT, 'Crie outra versão da opção'); END;
CREATE TRIGGER fixed_choice BEFORE UPDATE ON revision_choice
BEGIN SELECT RAISE(ABORT, 'Crie outra revisão'); END;
CREATE TRIGGER keep_choice BEFORE DELETE ON revision_choice
BEGIN SELECT RAISE(ABORT, 'Preserve o histórico'); END;
CREATE TRIGGER fixed_equipment BEFORE UPDATE ON revision_equipment
BEGIN SELECT RAISE(ABORT, 'Crie outra revisão'); END;
CREATE TRIGGER keep_equipment BEFORE DELETE ON revision_equipment
BEGIN SELECT RAISE(ABORT, 'Preserve o histórico'); END;
CREATE TRIGGER fixed_muscle BEFORE UPDATE ON revision_muscle
BEGIN SELECT RAISE(ABORT, 'Crie outra revisão'); END;
CREATE TRIGGER keep_muscle BEFORE DELETE ON revision_muscle
BEGIN SELECT RAISE(ABORT, 'Preserve o histórico'); END;
CREATE TRIGGER fixed_goal BEFORE UPDATE ON goal
BEGIN SELECT RAISE(ABORT, 'Crie outra meta'); END;
CREATE TRIGGER keep_goal BEFORE DELETE ON goal
BEGIN SELECT RAISE(ABORT, 'Preserve o histórico'); END;

CREATE TRIGGER trained_configuration BEFORE INSERT ON revision
WHEN EXISTS (SELECT 1 FROM entry WHERE exercise_id = NEW.exercise_id)
 AND NEW.signature <> (SELECT signature FROM exercise WHERE id = NEW.exercise_id)
BEGIN SELECT RAISE(ABORT, 'Exercício com histórico. Crie uma variação'); END;

CREATE TRIGGER trained_exercise BEFORE UPDATE OF movement, signature ON exercise
WHEN (NEW.movement <> OLD.movement OR NEW.signature <> OLD.signature)
 AND EXISTS (SELECT 1 FROM entry WHERE exercise_id = OLD.id)
BEGIN SELECT RAISE(ABORT, 'Exercício com histórico. Crie uma variação'); END;

CREATE TRIGGER fixed_day BEFORE UPDATE OF id, started_at, local_date ON workout
BEGIN SELECT RAISE(ABORT, 'Início do treino imutável'); END;
CREATE TRIGGER fixed_workout BEFORE UPDATE OF finished_at ON workout WHEN OLD.finished_at IS NOT NULL
BEGIN SELECT RAISE(ABORT, 'Treino encerrado'); END;
CREATE TRIGGER open_entry BEFORE INSERT ON entry
WHEN (SELECT finished_at FROM workout WHERE id = NEW.workout_id) IS NOT NULL
BEGIN SELECT RAISE(ABORT, 'Treino encerrado'); END;
CREATE TRIGGER fixed_entry BEFORE UPDATE ON entry
BEGIN SELECT RAISE(ABORT, 'Registro imutável'); END;
CREATE TRIGGER open_set BEFORE INSERT ON workout_set
WHEN (SELECT w.finished_at FROM entry e JOIN workout w ON w.id = e.workout_id
      WHERE e.id = NEW.entry_id) IS NOT NULL
BEGIN SELECT RAISE(ABORT, 'Treino encerrado'); END;
CREATE TRIGGER fixed_set BEFORE UPDATE ON workout_set
BEGIN SELECT RAISE(ABORT, 'Série imutável'); END;
CREATE TRIGGER fixed_version BEFORE UPDATE ON set_version
BEGIN SELECT RAISE(ABORT, 'Crie outra versão da série'); END;
CREATE TRIGGER keep_version BEFORE DELETE ON set_version
WHEN (SELECT w.finished_at FROM workout_set s JOIN entry e ON e.id = s.entry_id
      JOIN workout w ON w.id = e.workout_id WHERE s.id = OLD.set_id) IS NOT NULL
BEGIN SELECT RAISE(ABORT, 'Preserve o valor original'); END;

CREATE TRIGGER valid_version BEFORE INSERT ON set_version
WHEN NOT EXISTS (
  SELECT 1 FROM workout_set s JOIN entry e ON e.id = s.entry_id
  JOIN revision r ON r.id = e.revision_id
  WHERE s.id = NEW.set_id
  AND (r.laterality = 'unilateral' OR (NEW.amount IS NOT NULL AND NEW.amount_right IS NULL
       AND NEW.weight_right_g IS NULL AND NEW.band_right_id IS NULL))
  AND CASE r.resistance
    WHEN 'corpo' THEN NEW.weight_g IS NULL AND NEW.band_id IS NULL
    WHEN 'elastico' THEN NEW.weight_g IS NULL AND (NEW.band_id IS NOT NULL OR NEW.kind = 'aquecimento')
    ELSE NEW.band_id IS NULL AND (NEW.weight_g IS NOT NULL OR NEW.kind = 'aquecimento')
  END
  AND CASE WHEN r.harder_height IS NULL THEN NEW.height_cm IS NULL
    ELSE NEW.height_cm IS NOT NULL OR NEW.kind = 'aquecimento' END
)
BEGIN SELECT RAISE(ABORT, 'Série incompatível com o exercício'); END;

PRAGMA user_version = 1;
```

</details>

O banco garante o que não pode acontecer em nenhum caminho. O Kotlin cuida do que precisa de contexto ou de uma mensagem melhor: aplicabilidade das opções, cálculo da assinatura, avaliação da meta e conferência antes de confirmar. O esquema ainda não inclui os vínculos de alternativa entre exercícios, já demonstrados no [estudo de herança](../estudos/heranca/README.md).

## Camada de dados no Android

O modelo usa tabelas `STRICT`, que exigem [SQLite 3.37](https://www.sqlite.org/stricttables.html). O SQLite do sistema é [3.32 no Android 12 e 13 e só passa de 3.37 no Android 14](https://developer.android.com/reference/android/database/sqlite/package-summary). Por isso, a proposta é embarcar o SQLite com o [`BundledSQLiteDriver`](https://developer.android.com/kotlin/multiplatform/sqlite), recomendado pelo Google e compatível com Room. O custo é um APK maior.

O Room cria tabelas a partir de anotações, que não geram `STRICT`, `CHECK` nem gatilhos. A proposta é criar o arquivo com o SQL do projeto e usar o Room para consultas. **Esse é o maior risco técnico** e deve ser o primeiro experimento da construção. Se o Room recusar o esquema, a alternativa é usar o driver diretamente, sem Room.

- Em cada conexão: `foreign_keys=ON`, `journal_mode=WAL` e `synchronous=FULL`. No modo WAL, `NORMAL` pode perder as últimas séries em uma queda de energia.
- Uma transação por série. A tela só mostra “salva” depois do commit.
- Exportar com `VACUUM INTO`, que gera um arquivo consistente. Copiar só o `.db` com o aplicativo aberto pode perder o que está no WAL.
- Ao restaurar, tratar o arquivo como não confiável: conferir `application_id`, `user_version`, se as tabelas e os gatilhos são exatamente os esperados, `integrity_check` e `foreign_key_check`. Só então guardar como perfil novo.
- Antes de migrar um perfil, fazer uma cópia. Se a migração falhar, voltar a ela.

### Cópia opcional na conta Google

O Android inclui os bancos na [cópia automática](https://developer.android.com/identity/data/autobackup) por padrão. A proposta para a opção começar desligada:

1. Os bancos ficam sempre fora da cópia. As regras incluem somente a pasta `copia/`, que começa vazia.
2. A escolha é de cada perfil, porque os dados são de cada pessoa. Ao ligar, o aplicativo gera na pasta um arquivo com `VACUUM INTO` e o atualiza ao encerrar um treino ou mudar uma medida.
3. Ao desligar, o aplicativo apaga o arquivo. A documentação não garante quando a cópia antiga sai da conta, e a tela precisa dizer isso.
4. Depois de reinstalar, o aplicativo encontra o arquivo e oferece restaurar como perfil novo, com as mesmas conferências de um arquivo importado. O PIN não vai junto.

A cópia só é enviada para a nuvem quando houver criptografia do aparelho, com `disableIfNoEncryptionCapabilities` no Android 12 ou mais novo e `clientSideEncryption` nos anteriores. O Android roda a cópia no máximo uma vez por dia, com o aparelho parado e em Wi-Fi, e pode nunca rodar. O limite é de 25 MB por aplicativo, somando todos os perfis, e passar dele interrompe as cópias. Por isso ela não substitui a exportação, e a tela deve mostrar quando a última exportação foi feita.

A transferência direta entre celulares segue regras separadas. Usar a mesma pasta nos dois casos mantém uma única escolha, mas isso precisa ser testado em aparelhos reais.

## API FastAPI

### Papel

A API publica o catálogo: movimentos, dimensões, opções e exercícios-base. O aplicativo já vem com um catálogo embarcado, então a API é uma atualização opcional.

**Catálogo e perfis:** o catálogo fica compartilhado no aparelho, só para consulta. Quando a pessoa começa a usar um exercício, ele é copiado para o perfil dela. Se aprovada, esta proposta responde à pendência de [Perfil e métricas](PERFIL.md) sem encher cada perfil com exercícios nunca usados.

### Contrato

| Método e caminho | Resposta | Cache |
| --- | --- | --- |
| `GET /v1/catalogo?formato=1` | Manifesto da versão mais recente naquele formato | `ETag`, 1 hora. Aceita `If-None-Match` e responde 304 |
| `GET /v1/catalogo/versoes/{versao}` | Pacote completo e imutável | 1 ano, `immutable` |
| `GET /saude` | Estado do serviço e versão carregada | Sem cache |

```json
{
  "versao": 7,
  "formato": 1,
  "publicado_em": "2026-12-27T12:00:00Z",
  "url": "/v1/catalogo/versoes/7",
  "sha256": "9f2c…",
  "bytes": 182344
}
```

```json
{
  "versao": 7,
  "formato": 1,
  "dimensoes": [{"id": "maos", "nome": "Posição das mãos"}],
  "opcoes": [{
    "id": "maos.diamante", "versao": 1, "dimensao": "maos", "nome": "Diamante",
    "movimentos": ["flexao"], "altura_mais_dificil": null, "retirada": false
  }],
  "exercicios": [{
    "id": "flexao-tradicional", "versao": 2, "nome": "Flexão tradicional",
    "movimento": "flexao", "modalidade": "calistenia", "medida": "reps",
    "resistencia": "corpo", "lateralidade": "bilateral",
    "opcoes": [], "equipamentos": [],
    "musculos": [{"nome": "peitoral", "papel": "principal"}],
    "instrucoes": "…", "retirado": false
  }]
}
```

- **Altura:** `altura_mais_dificil` vale `subir`, `descer` ou nulo. Pés elevados usam `subir` e mãos elevadas usam `descer`.
- **IDs estáveis:** um ID nunca muda de significado nem é reutilizado. Um item que sai é marcado como retirado, não apagado.
- **Compatibilidade:** campos novos e opcionais mantêm o formato. Remover ou mudar o sentido de um campo cria outro número de formato, e o anterior continua no ar enquanto houver aplicativo que o use.
- **Erros:** `application/problem+json`, com 404 para versão inexistente e 422 para parâmetro inválido.
- **Publicação:** não existe endpoint de escrita. Os arquivos ficam no repositório, e um comando valida e gera o pacote. Os modelos Pydantic recusam ID repetido, referência inexistente e opção usada em movimento não permitido.

### Atualização no aplicativo

1. Verificar no máximo uma vez por semana, com rede disponível e fora do treino.
2. Baixar para um arquivo temporário e conferir tamanho, `sha256`, formato e referências.
3. Trocar o catálogo ativo de uma só vez e manter o anterior.
4. Em qualquer falha, continuar com o atual e tentar mais tarde, com espera crescente. Não mostrar erro durante o treino.

O `sha256` detecta arquivo corrompido, mas não protege contra um servidor invadido. HTTPS basta para a primeira versão. Uma assinatura com chave embarcada no aplicativo cobre o segundo caso, se a distribuição ficar pública.

### Operação

O pacote é carregado na memória ao iniciar, então a API não precisa de banco, fila nem cache externo. Uma instância pequena atende: mil aparelhos verificando uma vez por semana somam cerca de mil consultas por semana. Se ela cair, só a atualização do catálogo espera. Monitorar disponibilidade e respostas 5xx é suficiente, sem registrar dados que identifiquem a pessoa.

### Vale ter uma API agora?

| Opção | Vantagem | Custo |
| --- | --- | --- |
| Só o catálogo embarcado | Nada para hospedar | Catálogo novo exige versão nova do aplicativo |
| Arquivos estáticos com o mesmo contrato | Quase sem operação | Sem lógica no servidor |
| FastAPI | Contrato validado, espaço para crescer e tecnologia já escolhida | Hospedar, atualizar e monitorar |

Como a API entrega apenas arquivos fixos, ela não é necessária para o primeiro uso. **Recomendação:** construir o aplicativo com o catálogo embarcado e fazer a FastAPI depois do registro de treinos. O contrato acima permite começar com arquivos estáticos e trocar para a FastAPI sem mudar o formato do pacote.

## O que rever se o produto crescer

| Sinal | O que muda |
| --- | --- |
| Usar o mesmo perfil em dois aparelhos | IDs globais, registro de mudanças, conta e regra de conflito. É outro projeto, não uma extensão desta API |
| Cópia na nuvem por servidor próprio | Enviar o arquivo já cifrado no aparelho, com a chave fora do servidor |
| Catálogo editado por outras pessoas | Banco no servidor, autenticação e revisão antes de publicar |
| Dados sensíveis em aparelho compartilhado | Cifrar o arquivo do perfil. O PIN atual não faz isso |

IDs numéricos simples bastam hoje, porque cada perfil é um arquivo isolado. Se a sincronização entrar no escopo, uma migração acrescenta os globais.

## O que foi verificado

Em 27 de dezembro de 2026, no computador, com o SQL deste documento e dados fictícios:

- 63 cenários deram o resultado esperado, entre gravações aceitas e recusadas. Eles cobrem parte dos exemplos aprovados: lados, isometria com resistência, tentativa zero, correções, equivalência, sugestão desatualizada, recusa de sugestão e remoção de treino.
- Com 41.600 séries, cerca de dez anos de uso, o arquivo ficou com 4,9 MB. A busca do último treino de um exercício levou menos de 1 ms e o histórico completo dele, cerca de 11 ms. Um celular será mais lento.
- A cópia com `VACUUM INTO` manteve a versão e passou na verificação de integridade.

Não foram testados: Android, Room, queda de energia, restauração de arquivo adulterado, cópia da conta Google e os contratos da API. O cálculo do avanço é do Kotlin e ainda não existe.

## Ordem sugerida para a construção

1. Experimento com Room, SQLite embarcado e este esquema, em aparelho real.
2. Regras de avanço em Kotlin puro, com os exemplos de [evolução](EVOLUCAO.md), [registro](REGISTRO.md) e [composição](COMPOSICAO.md) como testes.
3. Cadastro e composição, com o catálogo embarcado.
4. Registro do treino, incluindo encerramento forçado no meio da gravação.
5. Exportar e restaurar, antes de confiar dados reais ao aplicativo.
6. FastAPI e atualização do catálogo.

## Pendente

- Aprovar o papel e os contratos da FastAPI, incluindo o catálogo compartilhado no aparelho.
- Confirmar em aparelho real o Room com este esquema e o mecanismo da cópia na conta Google.
- Desenhar a opção de cópia, a remoção de treino e a correção de medidas, e trocar o texto da tela que diz que tudo fica só no aparelho.
- Definir como descartar um treino aberto por engano.
- Escolher a hospedagem da API quando ela entrar em construção.
