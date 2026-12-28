-- Banco de um perfil do Topo, versão 1. Regras em docs/ARQUITETURA.md.
-- Execute dentro de uma transação. Em toda conexão, antes de qualquer gravação:
--   PRAGMA foreign_keys = ON;
--   PRAGMA recursive_triggers = ON;  -- sem ele, INSERT OR REPLACE reescreve o histórico
--   PRAGMA journal_mode = WAL;
--   PRAGMA synchronous = FULL;
-- Exige SQLite 3.37 ou superior, por causa das tabelas STRICT.
PRAGMA application_id = 1416589423;

CREATE TABLE profile (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  name TEXT NOT NULL CHECK (length(trim(name)) > 0),
  height_mm INTEGER CHECK (height_mm > 0),
  born_on TEXT CHECK (born_on IS date(born_on)),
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
  local_date TEXT NOT NULL CHECK (local_date IS date(local_date)),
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
  measured_on TEXT NOT NULL CHECK (measured_on IS date(measured_on)),
  weight_g INTEGER NOT NULL CHECK (weight_g > 0),
  workout_id INTEGER UNIQUE REFERENCES workout(id),
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
) STRICT;
CREATE TABLE body_measure (
  id INTEGER PRIMARY KEY,
  measured_on TEXT NOT NULL CHECK (measured_on IS date(measured_on)),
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

-- A origem de uma variação pertence à mesma família, e a raiz não tem origem.
CREATE TRIGGER valid_family BEFORE INSERT ON exercise
WHEN NEW.root_id IS NOT NULL AND NOT EXISTS (
  SELECT 1 FROM revision r JOIN exercise e ON e.id = r.exercise_id
  WHERE r.id = NEW.parent_revision_id AND coalesce(e.root_id, e.id) = NEW.root_id)
BEGIN SELECT RAISE(ABORT, 'Origem fora da família'); END;

-- A assinatura do exercício é sempre a da revisão atual.
CREATE TRIGGER first_signature BEFORE INSERT ON revision
WHEN EXISTS (SELECT 1 FROM exercise WHERE id = NEW.exercise_id
  AND current_revision_id = NEW.id AND signature <> NEW.signature)
BEGIN SELECT RAISE(ABORT, 'Assinatura diferente da revisão atual'); END;
CREATE TRIGGER current_signature BEFORE UPDATE OF current_revision_id, signature ON exercise
WHEN NEW.signature <> (SELECT signature FROM revision WHERE id = NEW.current_revision_id)
BEGIN SELECT RAISE(ABORT, 'Assinatura diferente da revisão atual'); END;

-- A meta usa a resistência e a altura que o exercício tem.
CREATE TRIGGER valid_goal BEFORE INSERT ON goal
WHEN NOT EXISTS (
  SELECT 1 FROM exercise e JOIN revision r ON r.id = e.current_revision_id
  WHERE e.id = NEW.exercise_id
  AND CASE r.resistance
    WHEN 'corpo' THEN NEW.weight_g IS NULL AND NEW.band_id IS NULL
    WHEN 'elastico' THEN NEW.band_id IS NOT NULL
    ELSE NEW.weight_g IS NOT NULL
  END
  AND (r.harder_height IS NULL) = (NEW.height_cm IS NULL)
)
BEGIN SELECT RAISE(ABORT, 'Meta incompatível com o exercício'); END;

-- O registro começa com a revisão e a meta que valem naquele momento.
CREATE TRIGGER current_entry BEFORE INSERT ON entry
WHEN NEW.revision_id <> (SELECT current_revision_id FROM exercise WHERE id = NEW.exercise_id)
  OR NEW.goal_id IS NOT (SELECT max(id) FROM goal WHERE exercise_id = NEW.exercise_id)
BEGIN SELECT RAISE(ABORT, 'Revisão ou meta desatualizada'); END;

CREATE TRIGGER valid_refusal BEFORE INSERT ON suggestion_refusal
WHEN NEW.goal_id IS NOT (SELECT goal_id FROM entry WHERE id = NEW.entry_id)
BEGIN SELECT RAISE(ABORT, 'A recusa usa a meta daquele treino'); END;

PRAGMA user_version = 1;
