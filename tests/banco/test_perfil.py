"""Exemplos de docs/REGISTRO.md, COMPOSICAO.md, EVOLUCAO.md e PERFIL.md que cabem ao banco."""
import sqlite3

import pytest


def recusa(texto):
    return pytest.raises(sqlite3.IntegrityError, match=texto)


@pytest.fixture
def supino(p):
    ex = p.exercicio("Supino reto", modality="musculacao", resistance="carga")
    p.meta(ex, weight_g=60000, advance_by="resistencia", step_g=2500)
    return ex


@pytest.fixture
def remada(p):
    return p.exercicio("Remada unilateral", resistance="carga", laterality="unilateral")


# Séries

def test_isometria_com_carga_ou_elastico(p):
    e1 = p.inserir("band", name="E1", name_key="e1", rank=1)
    t = p.treino()
    prancha = p.registro(t, p.exercicio("Prancha com carga", unit="segundos", resistance="carga"))
    lever = p.registro(t, p.exercicio("Front lever", unit="segundos", resistance="elastico"))
    p.serie(prancha, amount=30, weight_g=10000)
    p.serie(lever, amount=10, band_id=e1)
    with recusa("incompatível"):
        p.serie(prancha, amount=30, weight_g=10000, band_id=e1)
    with recusa("incompatível"):
        p.serie(lever, amount=10, weight_g=5000)


def test_aquecimento_dispensa_carga_e_trabalho_exige(p):
    r = p.registro(p.treino(), p.exercicio("Barra com cinto", resistance="carga"))
    p.serie(r, amount=5, kind="aquecimento")
    with recusa("incompatível"):
        p.serie(r, amount=5)


def test_dois_lados_em_uma_serie(p, remada):
    r = p.registro(p.treino(), remada)
    p.serie(r, amount=12, amount_right=10, weight_g=20000)
    p.serie(r, amount=12, amount_right=12, weight_g=20000, weight_right_g=18000)
    p.serie(r, amount=12, weight_g=20000)
    p.serie(r, amount_right=12, weight_g=20000)
    assert p.valor("SELECT count(*) FROM current_set WHERE entry_id = ?", r) == 4


def test_lado_direito_so_em_unilateral(p, supino):
    r = p.registro(p.treino(), supino)
    with recusa("incompatível"):
        p.serie(r, amount=12, amount_right=12, weight_g=60000)


def test_zero_e_tentativa_e_vazio_nao(p):
    r = p.registro(p.treino(), p.exercicio("Muscle-up"))
    p.serie(r, amount=0)
    with pytest.raises(sqlite3.IntegrityError):
        p.serie(r)
    with pytest.raises(sqlite3.IntegrityError):
        p.serie(r, amount=-1)


def test_altura_so_em_apoio_elevado(p):
    t = p.treino()
    declinada = p.registro(t, p.exercicio("Flexão declinada", harder_height="subir"))
    comum = p.registro(t, p.exercicio("Flexão tradicional"))
    p.serie(declinada, amount=12, height_cm=30)
    p.serie(declinada, amount=12, height_cm=45)
    with recusa("incompatível"):
        p.serie(declinada, amount=12)
    with recusa("incompatível"):
        p.serie(comum, amount=12, height_cm=30)


# Correções

def test_treino_aberto_corrige_sem_marca(p, supino):
    s = p.serie(p.registro(p.treino(), supino), amount=21, weight_g=60000)
    p.con.execute("DELETE FROM set_version WHERE set_id = ?", (s,))
    p.versao(s, amount=12, weight_g=60000)
    assert p.valor("SELECT group_concat(amount) FROM set_version WHERE set_id = ?", s) == "12"


def test_treino_encerrado_guarda_o_original(p, supino):
    t = p.treino()
    r = p.registro(t, supino)
    s = p.serie(r, amount=21, weight_g=60000)
    p.encerrar(t)
    p.versao(s, amount=12, weight_g=60000)
    assert p.valor("SELECT amount FROM current_set WHERE entry_id = ?", r) == 12
    assert p.valor("SELECT amount FROM set_version WHERE set_id = ? ORDER BY id LIMIT 1", s) == 21
    with recusa("valor original"):
        p.con.execute("DELETE FROM set_version WHERE set_id = ?", (s,))
    with recusa("outra versão"):
        p.con.execute("UPDATE set_version SET amount = 1")


def test_remover_e_recuperar_serie(p, supino):
    t = p.treino()
    r = p.registro(t, supino)
    s = p.serie(r, amount=12, weight_g=60000)
    p.encerrar(t)
    p.versao(s, amount=12, weight_g=60000, removed=1)
    assert p.valor("SELECT count(*) FROM current_set WHERE entry_id = ?", r) == 0
    p.versao(s, amount=12, weight_g=60000)
    assert p.valor("SELECT count(*) FROM current_set WHERE entry_id = ?", r) == 1


def test_falha_na_correcao_conserva_o_valor(p, supino):
    t = p.treino()
    r = p.registro(t, supino)
    s = p.serie(r, amount=12, weight_g=60000)
    p.encerrar(t)
    with recusa("incompatível"):
        p.versao(s, amount=10)
    assert p.valor("SELECT amount FROM current_set WHERE entry_id = ?", r) == 12


# Treino

def test_so_um_treino_aberto(p):
    t = p.treino()
    with pytest.raises(sqlite3.IntegrityError):
        p.treino()
    p.encerrar(t)
    p.treino()


def test_treino_encerrado_nao_recebe_nada_nem_reabre(p, supino):
    t = p.treino()
    r = p.registro(t, supino)
    p.encerrar(t)
    with recusa("encerrado"):
        p.serie(r, amount=12, weight_g=60000)
    with recusa("encerrado"):
        p.registro(t, p.exercicio("Barra fixa"))
    with recusa("encerrado"):
        p.con.execute("UPDATE workout SET finished_at = NULL")


def test_dia_do_inicio_nao_muda(p):
    p.treino("2026-12-27")
    with recusa("imutável"):
        p.con.execute("UPDATE workout SET local_date = '2026-12-28'")


@pytest.mark.parametrize("dia", ["27/12/2026", "2026-02-30", "2026-12-27T23:30", "now", ""])
def test_data_invalida(p, dia):
    with pytest.raises(sqlite3.DatabaseError):
        p.treino(dia)


def test_remover_e_recuperar_treino(p, supino):
    t = p.treino()
    remover = "UPDATE workout SET removed_at = CURRENT_TIMESTAMP"
    with pytest.raises(sqlite3.IntegrityError):
        p.con.execute(remover)
    assert p.valor("SELECT count(*) FROM counted_workout") == 0
    p.encerrar(t)
    assert p.valor("SELECT count(*) FROM counted_workout") == 1
    p.inserir("body_weight", measured_on="2026-12-27", weight_g=78400, workout_id=t)
    p.con.execute(remover)
    assert p.valor("SELECT count(*) FROM counted_workout") == 0
    assert p.valor("SELECT count(*) FROM body_weight") == 1
    p.con.execute("UPDATE workout SET removed_at = NULL")
    assert p.valor("SELECT count(*) FROM counted_workout") == 1


def test_mesmo_exercicio_uma_vez_por_treino(p, supino):
    t = p.treino()
    p.registro(t, supino)
    with pytest.raises(sqlite3.IntegrityError):
        p.registro(t, supino)


# Cadastro e composição

def nova_revisao(p, ex, assinatura):
    """Edita o exercício como o aplicativo fará: revisão nova e ponteiro na mesma transação."""
    p.con.execute("BEGIN")
    try:
        rev = p.inserir("revision", exercise_id=ex, name="Editado", modality="calistenia", unit="reps",
                        resistance="corpo", laterality="bilateral", signature=assinatura)
        p.con.execute("UPDATE exercise SET current_revision_id = ?, signature = ? WHERE id = ?",
                      (rev, assinatura, ex))
        p.con.execute("COMMIT")
    except sqlite3.Error:
        p.con.execute("ROLLBACK")
        raise
    return rev


def test_corrigir_texto_durante_o_treino_mantem_meta_e_revisao(p):
    ex = p.exercicio("Barra fixa", assinatura="a")
    meta = p.meta(ex)
    r = p.registro(p.treino(), ex)
    antiga = p.revisao(ex)
    nova = nova_revisao(p, ex, "a")
    p.serie(r, amount=12)
    assert p.valor("SELECT revision_id FROM entry WHERE id = ?", r) == antiga != nova
    assert p.meta_atual(ex) == meta


def test_caracteristica_muda_so_sem_historico(p):
    ex = p.exercicio("Barra fixa", assinatura="pronada")
    nova_revisao(p, ex, "supinada")
    p.registro(p.treino(), ex)
    with recusa("Crie uma variação"):
        nova_revisao(p, ex, "neutra")


def test_exercicio_treinado_nao_volta_para_configuracao_antiga(p):
    ex = p.exercicio("Barra fixa", assinatura="pronada")
    primeira = p.revisao(ex)
    nova_revisao(p, ex, "supinada")
    p.registro(p.treino(), ex)
    with recusa("Assinatura"):
        p.con.execute("UPDATE exercise SET current_revision_id = ? WHERE id = ?", (primeira, ex))


def test_variacao_igual_na_familia_e_recusada(p):
    base = p.exercicio("Flexão tradicional", assinatura="base")
    rev = p.revisao(base)
    filha = p.exercicio("Diamante", assinatura="diamante", raiz=base, origem=rev)
    with pytest.raises(sqlite3.IntegrityError):
        p.exercicio("Outro nome", assinatura="diamante", raiz=base, origem=p.revisao(filha))
    with pytest.raises(sqlite3.IntegrityError):
        p.exercicio("Igual à base", assinatura="base", raiz=base, origem=rev)
    p.exercicio("Outra família", assinatura="diamante")
    assert p.valor("SELECT count(*) FROM revision") == 3


def test_origem_fora_da_familia(p):
    a, b = p.exercicio("Flexão"), p.exercicio("Barra")
    filha = p.exercicio("Flexão diamante", raiz=a, origem=p.revisao(a))
    with recusa("fora da família"):
        p.exercicio("Mista", raiz=a, origem=p.revisao(b))
    with recusa("fora da família"):
        p.exercicio("Raiz errada", raiz=filha, origem=p.revisao(filha))


def test_variacao_nasce_sem_meta_nem_historico(p):
    base = p.exercicio("Barra fixa")
    p.meta(base)
    p.registro(p.treino(), base)
    filha = p.exercicio("Barra com cinto", resistance="carga", raiz=base, origem=p.revisao(base))
    assert p.meta_atual(filha) is None
    assert p.valor("SELECT count(*) FROM entry WHERE exercise_id = ?", filha) == 0


def test_escolha_por_dimensao(p):
    ex = p.exercicio("Flexão diamante")
    p.inserir("option", id="maos.diamante", version=1, dimension="maos", label="Diamante")
    escolha = dict(revision_id=p.revisao(ex), option_id="maos.diamante", option_version=1)
    with pytest.raises(sqlite3.IntegrityError):
        p.inserir("revision_choice", dimension="apoio", intent="escolhida", **escolha)
    p.inserir("revision_choice", dimension="maos", intent="escolhida", **escolha)
    with pytest.raises(sqlite3.IntegrityError):
        p.inserir("revision_choice", dimension="maos", intent="herdada", **escolha)
    p.inserir("revision_choice", revision_id=p.revisao(ex), dimension="apoio", intent="limpa")
    with recusa("versão da opção"):
        p.con.execute("UPDATE option SET label = 'Outro'")


def test_renomear_elastico_preserva_historico(p):
    e1 = p.inserir("band", name="E1", name_key="e1", rank=1)
    r = p.registro(p.treino(), p.exercicio("Barra assistida", resistance="elastico"))
    p.serie(r, amount=8, band_id=e1)
    p.con.execute("UPDATE band SET name = 'Vermelho', name_key = 'vermelho'")
    assert p.valor("SELECT band_id FROM current_set WHERE entry_id = ?", r) == e1


# Metas e sugestões

def test_meta_combina_com_o_exercicio(p, supino):
    declinada = p.exercicio("Flexão declinada", harder_height="subir")
    barra = p.exercicio("Barra fixa")
    p.meta(declinada, height_cm=30, step_cm=15, advance_by="altura")
    for ex, campos in [(supino, {}), (barra, dict(weight_g=5000)), (barra, dict(height_cm=30)), (declinada, {})]:
        with recusa("Meta incompatível"):
            p.meta(ex, **campos)
    with pytest.raises(sqlite3.IntegrityError):
        p.meta(barra, advance_by="resistencia")
    with pytest.raises(sqlite3.IntegrityError):
        p.meta(barra, low=12, high=8)


def test_sugestao_desatualizada_nao_sobrescreve(p, supino):
    aberta = p.meta_atual(supino)
    t = p.treino()
    r = p.registro(t, supino)
    p.encerrar(t)
    p.meta(supino, weight_g=65000, advance_by="resistencia", step_g=2500)
    with recusa("UNIQUE"):
        p.meta(supino, weight_g=62500, advance_by="resistencia", step_g=2500, origin="aceita",
               source_entry_id=r, previous_id=aberta)


def test_meta_de_outro_exercicio_nao_entra_na_cadeia(p, supino):
    barra = p.exercicio("Barra fixa")
    with recusa("FOREIGN KEY"):
        p.meta(barra, previous_id=p.meta_atual(supino))


def test_registro_guarda_a_meta_do_dia(p, supino):
    antiga = p.meta_atual(supino)
    t = p.treino()
    r = p.registro(t, supino)
    p.encerrar(t)
    p.meta(supino, low=10, high=15, weight_g=60000)
    assert p.valor("SELECT goal_id FROM entry WHERE id = ?", r) == antiga
    with recusa("desatualizada"):
        p.registro(p.treino(), supino, goal_id=antiga)
    with recusa("desatualizada"):
        p.registro(p.valor("SELECT max(id) FROM workout"), supino, goal_id=None)


def test_recusa_usa_a_meta_do_treino(p, supino):
    t = p.treino()
    r = p.registro(t, supino)
    p.encerrar(t)
    meta = p.meta_atual(supino)
    p.inserir("suggestion_refusal", goal_id=meta, entry_id=r)
    nova = p.meta(supino, weight_g=62500)
    with recusa("daquele treino"):
        p.inserir("suggestion_refusal", goal_id=nova, entry_id=r)


# Perfil e proteção do histórico

def test_medida_errada_pode_ser_corrigida_e_apagada(p):
    p.inserir("body_measure", measured_on="2026-12-27", kind="cintura", value_mm=8200)
    p.con.execute("UPDATE body_measure SET value_mm = 820")
    p.con.execute("DELETE FROM body_measure")


@pytest.mark.parametrize("tabela", ["revision", "goal"])
def test_historico_nao_e_apagado_nem_substituido(p, supino, tabela):
    with recusa("Preserve"):
        p.con.execute(f"DELETE FROM {tabela}")
    with recusa("Preserve"):
        p.con.execute(f"INSERT OR REPLACE INTO {tabela} SELECT * FROM {tabela}")


def test_copia_completa(p, supino, tmp_path):
    p.serie(p.registro(p.treino(), supino), amount=12, weight_g=60000)
    destino = tmp_path / "copia.db"
    p.con.execute("VACUUM INTO ?", (str(destino),))
    copia = sqlite3.connect(destino)
    try:
        assert copia.execute("PRAGMA application_id").fetchone() == (1416589423,)
        assert copia.execute("PRAGMA user_version").fetchone() == (1,)
        assert copia.execute("PRAGMA integrity_check").fetchone() == ("ok",)
        assert copia.execute("PRAGMA foreign_key_check").fetchall() == []
        assert copia.execute("SELECT amount FROM current_set").fetchall() == [(12,)]
    finally:
        copia.close()
