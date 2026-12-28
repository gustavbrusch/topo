import sqlite3
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[2]


def abrir(esquema: str) -> sqlite3.Connection:
    """Banco descartável em memória, com os PRAGMAs exigidos em toda conexão."""
    con = sqlite3.connect(":memory:", isolation_level=None)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    con.execute("PRAGMA recursive_triggers = ON")
    sql = (RAIZ / "db" / esquema / "001.sql").read_text(encoding="utf-8")
    con.executescript(f"BEGIN;\n{sql}\nCOMMIT;")
    return con


class Perfil:
    """Atalhos para montar dados fictícios. Só insere; quem valida é o banco."""

    def __init__(self):
        self.con = abrir("perfil")
        self.con.execute("INSERT INTO profile(id, name) VALUES (1, 'Rafa')")

    def inserir(self, tabela: str, **campos) -> int:
        colunas = ", ".join(campos)
        marcas = ", ".join("?" * len(campos))
        return self.con.execute(
            f"INSERT INTO {tabela}({colunas}) VALUES ({marcas})", tuple(campos.values())
        ).lastrowid

    def valor(self, sql: str, *args):
        linha = self.con.execute(sql, args).fetchone()
        return linha[0] if linha else None

    def exercicio(self, nome, *, assinatura=None, raiz=None, origem=None, movimento="m", **revisao):
        assinatura = assinatura or nome
        novo = self.valor("SELECT coalesce(max(id), 0) + 1 FROM exercise")
        rev = self.valor("SELECT coalesce(max(id), 0) + 1 FROM revision")
        campos = dict(modality="calistenia", unit="reps", resistance="corpo", laterality="bilateral")
        self.con.execute("BEGIN")
        try:
            self.inserir("exercise", id=novo, root_id=raiz, parent_revision_id=origem,
                         current_revision_id=rev, movement=movimento, name_key=nome.lower(),
                         signature=assinatura)
            self.inserir("revision", id=rev, exercise_id=novo, name=nome, signature=assinatura,
                         **{**campos, **revisao})
            self.con.execute("COMMIT")
        except sqlite3.Error:
            self.con.execute("ROLLBACK")
            raise
        return novo

    def revisao(self, exercicio):
        return self.valor("SELECT current_revision_id FROM exercise WHERE id = ?", exercicio)

    def meta_atual(self, exercicio):
        return self.valor("SELECT max(id) FROM goal WHERE exercise_id = ?", exercicio)

    def meta(self, exercicio, **campos):
        padrao = dict(sets=3, low=8, high=12, advance_by="exercicio", origin="manual", reason="teste",
                      previous_id=self.meta_atual(exercicio))
        return self.inserir("goal", exercise_id=exercicio, **{**padrao, **campos})

    def treino(self, dia="2026-12-27"):
        return self.inserir("workout", local_date=dia)

    def encerrar(self, treino):
        self.con.execute("UPDATE workout SET finished_at = CURRENT_TIMESTAMP WHERE id = ?", (treino,))

    def registro(self, treino, exercicio, **campos):
        padrao = dict(revision_id=self.revisao(exercicio), goal_id=self.meta_atual(exercicio))
        return self.inserir("entry", workout_id=treino, exercise_id=exercicio, **{**padrao, **campos})

    def serie(self, registro, **versao):
        posicao = self.valor("SELECT count(*) + 1 FROM workout_set WHERE entry_id = ?", registro)
        self.con.execute("BEGIN")
        try:
            serie = self.inserir("workout_set", entry_id=registro, position=posicao)
            self.versao(serie, **versao)
            self.con.execute("COMMIT")
        except sqlite3.Error:
            self.con.execute("ROLLBACK")
            raise
        return serie

    def versao(self, serie, **campos):
        return self.inserir("set_version", set_id=serie, **{**dict(kind="trabalho", form="boa"), **campos})


@pytest.fixture
def p():
    perfil = Perfil()
    yield perfil
    perfil.con.close()


@pytest.fixture
def aparelho():
    con = abrir("aparelho")
    yield con
    con.close()
