import pytest

from topo_api.catalogo import PASTA, CatalogoInvalido, carregar
from topo_api.publicar import conferir_continuidade, montar
from topo_api.modelos import Pacote


def test_fontes_do_repositorio_estao_publicadas():
    publicados = carregar(PASTA / "pacotes")
    ultimo = Pacote.model_validate_json(publicados[max(publicados)].corpo)
    novo = montar(PASTA / "fontes", ultimo.versao)
    conferir_continuidade(ultimo, novo)
    assert novo == ultimo, "Rode python -m topo_api.publicar --gravar"


def test_conferir_nao_grava(oficina):
    assert oficina.publicar(gravar=False).versao == 1
    assert list((oficina.pasta / "pacotes").iterdir()) == []


def test_publicar_sem_mudanca_nao_cria_versao(oficina):
    assert oficina.publicar().versao == 1
    assert oficina.publicar() is None


def _opcao(campo, valor):
    return "opcoes", lambda d: d[0].update({campo: valor})


def _exercicio(campo, valor):
    return "exercicios", lambda d: d[0].update({campo: valor})


@pytest.mark.parametrize("edicao, mensagem", [
    (("exercicios", lambda d: d.append(d[0])), "ID repetido"),
    (_exercicio("nome", " barra  FIXA"), "nome repetido"),
    (_exercicio("opcoes", ["maos.inventada"]), "opção inexistente"),
    (_exercicio("opcoes", ["pegada.pronada"]), "não vale para o movimento"),
    (_exercicio("opcoes", ["maos.diamante", "maos.abertas"]), "mais de uma opção em maos"),
    (_opcao("dimensao", "pes"), "dimensão inexistente"),
    (_opcao("movimentos", ["flexoa"]), "nenhum exercício usa o movimento"),
    (_opcao("retirada", True), "usa a opção retirada"),
    (_exercicio("resistencia", "ima"), "resistencia"),
    (_exercicio("campo_novo", 1), "campo_novo"),
])
def test_fonte_invalida(oficina, edicao, mensagem):
    oficina.editar(*edicao)
    with pytest.raises(ValueError, match=mensagem):
        oficina.publicar()
    assert list((oficina.pasta / "pacotes").iterdir()) == []


def test_item_publicado_nao_some(oficina):
    oficina.publicar()
    oficina.editar("exercicios", lambda d: d.pop(9))
    with pytest.raises(CatalogoInvalido, match="Marque como retirado"):
        oficina.publicar()


def test_mudanca_exige_nova_versao_do_item(oficina):
    oficina.publicar()
    oficina.editar(*_exercicio("instrucoes", "Outro texto"))
    with pytest.raises(CatalogoInvalido, match="Use a versão 2"):
        oficina.publicar()
    oficina.editar(*_exercicio("versao", 2))
    assert oficina.publicar().versao == 2
    assert set(carregar(oficina.pasta / "pacotes")) == {1, 2}


def test_pacote_alterado_e_recusado(oficina):
    oficina.publicar()
    arquivo = oficina.pasta / "pacotes" / "1.json"
    arquivo.write_bytes(arquivo.read_bytes() + b"\r\n")
    with pytest.raises(CatalogoInvalido, match="não corresponde ao manifesto"):
        carregar(oficina.pasta / "pacotes")


def test_pacote_ou_manifesto_faltando(oficina):
    oficina.publicar()
    pacotes = oficina.pasta / "pacotes"
    (pacotes / "1.json").rename(pacotes / "guardado")
    with pytest.raises(CatalogoInvalido, match="falta o pacote"):
        carregar(pacotes)
    (pacotes / "guardado").rename(pacotes / "1.json")
    (pacotes / "1.manifesto.json").unlink()
    with pytest.raises(CatalogoInvalido):
        carregar(pacotes)
