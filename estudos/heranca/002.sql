-- Experimento sobre o esquema 001. A conexão do estudo é sempre em memória.
ALTER TABLE revision ADD COLUMN movement TEXT CHECK(length(trim(movement))>0);
ALTER TABLE revision ADD COLUMN grip TEXT CHECK(length(trim(grip))>0);
ALTER TABLE revision ADD COLUMN amplitude TEXT CHECK(length(trim(amplitude))>0);
ALTER TABLE revision ADD COLUMN laterality TEXT CHECK(laterality IN ('bilateral','unilateral','alternada'));

-- A lista inteira é copiada ou substituída na criação de cada revisão.
CREATE TABLE revision_muscle (
  revision_id INTEGER NOT NULL REFERENCES revision(id),
  muscle TEXT NOT NULL CHECK(length(trim(muscle))>0),
  role TEXT NOT NULL CHECK(role IN ('principal','secundario','estabilizador')),
  PRIMARY KEY(revision_id,muscle)
) STRICT;
CREATE INDEX muscle_lookup ON revision_muscle(muscle,role,revision_id);
CREATE TRIGGER immutable_muscle BEFORE UPDATE ON revision_muscle BEGIN
  SELECT RAISE(ABORT,'Crie outra revisão');
END;
CREATE TRIGGER keep_muscle BEFORE DELETE ON revision_muscle BEGIN
  SELECT RAISE(ABORT,'Preserve o histórico');
END;

-- Um par simétrico é armazenado só na ordem menor ID, maior ID.
CREATE TABLE exercise_link (
  source INTEGER NOT NULL REFERENCES exercise(id),
  target INTEGER NOT NULL REFERENCES exercise(id),
  kind TEXT NOT NULL CHECK(kind IN ('progressao','alternativa')),
  context TEXT NOT NULL CHECK(length(trim(context))>0),
  PRIMARY KEY(source,target,kind,context),
  CHECK(source<>target),
  CHECK(kind<>'alternativa' OR source<target)
) STRICT;
CREATE INDEX outgoing ON exercise_link(context,kind,source,target);
CREATE INDEX incoming ON exercise_link(context,kind,target,source);
CREATE TRIGGER immutable_link BEFORE UPDATE ON exercise_link BEGIN
  SELECT RAISE(ABORT,'Remova e recrie o vínculo');
END;
CREATE TRIGGER progression_dag BEFORE INSERT ON exercise_link
WHEN NEW.kind='progressao' BEGIN
  SELECT RAISE(ABORT,'Ciclo na trilha de progressão') WHERE EXISTS (
    WITH RECURSIVE reachable(id) AS (
      SELECT NEW.target
      UNION
      SELECT l.target FROM exercise_link l JOIN reachable r ON r.id=l.source
       WHERE l.kind='progressao' AND l.context=NEW.context
    )
    SELECT 1 FROM reachable WHERE id=NEW.source
  );
END;

CREATE VIEW neighbors AS
 SELECT source,target,kind,context FROM exercise_link
 UNION ALL
 SELECT target,source,CASE kind WHEN 'progressao' THEN 'regressao' ELSE 'alternativa' END,context
 FROM exercise_link;
PRAGMA user_version=2;
