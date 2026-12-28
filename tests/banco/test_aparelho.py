import sqlite3

import pytest

INSERIR = "INSERT INTO profile(file, name) VALUES (?, 'Rafa')"


def test_versao_e_identidade(aparelho):
    assert aparelho.execute("PRAGMA application_id").fetchone()[0] == int.from_bytes(b"TopA", "big")
    assert aparelho.execute("PRAGMA user_version").fetchone()[0] == 1


def test_copia_google_comeca_desligada(aparelho):
    aparelho.execute(INSERIR, ("perfil-1.db",))
    assert aparelho.execute("SELECT google_copy, pin_hash FROM profile").fetchone()[:] == (0, None)


@pytest.mark.parametrize("arquivo", ["../perfil-1.db", "perfil-/../x.db", "perfil-\\x.db", "aparelho.db", "perfil-.db"])
def test_arquivo_fora_da_pasta(aparelho, arquivo):
    with pytest.raises(sqlite3.IntegrityError):
        aparelho.execute(INSERIR, (arquivo,))


def test_pin_incompleto(aparelho):
    aparelho.execute(INSERIR, ("perfil-1.db",))
    with pytest.raises(sqlite3.IntegrityError):
        aparelho.execute("UPDATE profile SET pin_hash = x'01'")
    aparelho.execute("UPDATE profile SET pin_hash = x'01', pin_salt = x'02', pin_iterations = 1")


def test_excluir_perfil_fecha_a_sessao_e_nao_reaproveita_id(aparelho):
    aparelho.execute(INSERIR, ("perfil-1.db",))
    aparelho.execute("INSERT INTO open_profile VALUES (1, 1)")
    aparelho.execute("DELETE FROM profile")
    assert aparelho.execute("SELECT count(*) FROM open_profile").fetchone()[0] == 0
    assert aparelho.execute(INSERIR, ("perfil-2.db",)).lastrowid == 2
