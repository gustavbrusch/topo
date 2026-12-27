-- Execute dentro de uma transação com foreign_keys ativado na conexão.
CREATE TABLE exercise (
  id INTEGER PRIMARY KEY,
  parent_revision_id INTEGER REFERENCES revision(id),
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
) STRICT;

CREATE TABLE revision (
  id INTEGER PRIMARY KEY,
  exercise_id INTEGER NOT NULL REFERENCES exercise(id),
  name TEXT NOT NULL CHECK (length(trim(name)) > 0),
  modality TEXT NOT NULL CHECK (modality IN ('musculacao','calistenia')),
  metric TEXT NOT NULL CHECK (metric IN ('reps','carga','assistida','tempo')),
  equipment TEXT NOT NULL CHECK (length(trim(equipment)) > 0),
  instructions TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
) STRICT;

CREATE INDEX revision_history ON revision(exercise_id, id DESC);
CREATE INDEX exercise_children ON exercise(parent_revision_id);
CREATE VIEW catalog AS
SELECT e.id, r.id AS revision_id, e.parent_revision_id, p.exercise_id AS parent_id,
       r.name, r.modality, r.metric, r.equipment, r.instructions
FROM exercise e JOIN revision r ON r.id = (
  SELECT max(id) FROM revision WHERE exercise_id = e.id
) LEFT JOIN revision p ON p.id = e.parent_revision_id;

CREATE TRIGGER fixed_lineage BEFORE UPDATE ON exercise BEGIN
  SELECT RAISE(ABORT,'Origem imutável');
END;
CREATE TRIGGER fixed_revision BEFORE UPDATE ON revision BEGIN
  SELECT RAISE(ABORT,'Crie outra revisão');
END;
CREATE TRIGGER keep_revision BEFORE DELETE ON revision BEGIN
  SELECT RAISE(ABORT,'Preserve o histórico');
END;
CREATE TRIGGER known_parent BEFORE INSERT ON exercise
WHEN NEW.parent_revision_id IS NOT NULL AND NOT EXISTS
  (SELECT 1 FROM revision WHERE id = NEW.parent_revision_id)
BEGIN SELECT RAISE(ABORT,'Origem inexistente'); END;

CREATE TABLE workout (
  id INTEGER PRIMARY KEY,
  started_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  finished_at TEXT,
  body_g INTEGER CHECK (body_g > 0)
) STRICT;

CREATE TABLE entry (
  id INTEGER PRIMARY KEY,
  workout_id INTEGER NOT NULL REFERENCES workout(id),
  revision_id INTEGER NOT NULL REFERENCES revision(id),
  setup TEXT NOT NULL DEFAULT '',
  UNIQUE(workout_id, revision_id)
) STRICT;
CREATE INDEX entry_history ON entry(revision_id,workout_id DESC);

CREATE TABLE workout_set (
  entry_id INTEGER NOT NULL REFERENCES entry(id),
  position INTEGER NOT NULL CHECK (position > 0),
  reps INTEGER CHECK (reps > 0),
  seconds INTEGER CHECK (seconds > 0),
  added_g INTEGER CHECK (added_g > 0),
  band TEXT CHECK (length(trim(band)) > 0),
  assistance_g INTEGER CHECK (assistance_g > 0),
  form TEXT NOT NULL DEFAULT 'nao_avaliada'
    CHECK (form IN ('boa','parcial','nao_avaliada')),
  PRIMARY KEY(entry_id, position),
  CHECK ((reps IS NULL) <> (seconds IS NULL)),
  CHECK ((added_g IS NOT NULL) + (band IS NOT NULL) + (assistance_g IS NOT NULL) <= 1)
) STRICT;

CREATE TRIGGER validate_set BEFORE INSERT ON workout_set BEGIN
  SELECT CASE WHEN NOT EXISTS (
    SELECT 1 FROM entry e JOIN revision r ON r.id=e.revision_id
    JOIN workout w ON w.id=e.workout_id
    WHERE e.id=NEW.entry_id AND w.finished_at IS NULL AND
    CASE r.metric
      WHEN 'tempo' THEN NEW.seconds IS NOT NULL AND NEW.added_g IS NULL AND NEW.band IS NULL AND NEW.assistance_g IS NULL
      WHEN 'reps' THEN NEW.reps IS NOT NULL AND NEW.added_g IS NULL AND NEW.band IS NULL AND NEW.assistance_g IS NULL
      WHEN 'carga' THEN NEW.reps IS NOT NULL AND NEW.added_g IS NOT NULL
      WHEN 'assistida' THEN NEW.reps IS NOT NULL AND (NEW.band IS NOT NULL OR NEW.assistance_g IS NOT NULL)
    END
  ) THEN RAISE(ABORT,'Série incompatível ou sessão encerrada') END;
END;

CREATE TRIGGER open_entry BEFORE INSERT ON entry WHEN
  (SELECT finished_at FROM workout WHERE id=NEW.workout_id) IS NOT NULL
BEGIN SELECT RAISE(ABORT,'Sessão encerrada'); END;
CREATE TRIGGER fixed_entry BEFORE UPDATE ON entry BEGIN
  SELECT RAISE(ABORT,'Registro imutável');
END;
CREATE TRIGGER fixed_set BEFORE UPDATE ON workout_set BEGIN
  SELECT RAISE(ABORT,'Série imutável');
END;
CREATE TRIGGER keep_set BEFORE DELETE ON workout_set
WHEN (SELECT finished_at FROM workout w JOIN entry e ON e.workout_id=w.id
      WHERE e.id=OLD.entry_id) IS NOT NULL
BEGIN SELECT RAISE(ABORT,'Sessão encerrada'); END;
CREATE TRIGGER fixed_workout BEFORE UPDATE ON workout WHEN OLD.finished_at IS NOT NULL
BEGIN SELECT RAISE(ABORT,'Sessão encerrada'); END;

-- Um objetivo é o total de repetições ou segundos em uma execução da variação.
CREATE TABLE goal (
  id INTEGER PRIMARY KEY,
  revision_id INTEGER NOT NULL REFERENCES revision(id),
  total INTEGER NOT NULL CHECK (total > 0),
  origin TEXT NOT NULL CHECK (origin IN ('manual','aceita')),
  reason TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
) STRICT;
CREATE INDEX goals_by_revision ON goal(revision_id,id DESC);
PRAGMA user_version = 1;
