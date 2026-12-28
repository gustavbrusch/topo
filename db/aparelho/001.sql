-- Banco do aparelho, versão 1: lista de perfis e o que não viaja na cópia de um perfil.
-- Execute dentro de uma transação, com foreign_keys e recursive_triggers ativados na conexão.
PRAGMA application_id = 1416589377;

CREATE TABLE profile (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  -- Só o nome do arquivo, sem pasta.
  file TEXT NOT NULL UNIQUE CHECK (file GLOB 'perfil-?*.db' AND file NOT GLOB '*[/\]*'),
  -- Cópia do nome guardado no arquivo do perfil, para mostrar a lista sem abrir cada um.
  name TEXT NOT NULL CHECK (length(trim(name)) > 0),
  -- Verificação do PIN, nunca o PIN.
  pin_hash BLOB,
  pin_salt BLOB,
  pin_iterations INTEGER CHECK (pin_iterations > 0),
  google_copy INTEGER NOT NULL DEFAULT 0 CHECK (google_copy IN (0,1)),
  last_export_at TEXT,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CHECK ((pin_hash IS NULL) = (pin_salt IS NULL) AND (pin_hash IS NULL) = (pin_iterations IS NULL))
) STRICT;

-- O perfil fica aberto até a pessoa sair, inclusive depois de fechar o aplicativo.
CREATE TABLE open_profile (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  profile_id INTEGER NOT NULL REFERENCES profile(id) ON DELETE CASCADE
) STRICT;

PRAGMA user_version = 1;
