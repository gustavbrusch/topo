import hashlib

import pytest
from fastapi.testclient import TestClient

from topo_api.app import criar_app
from topo_api.catalogo import CatalogoInvalido


@pytest.fixture
def cliente(oficina):
    oficina.publicar()
    oficina.editar("exercicios", lambda d: d[0].update(versao=2, instrucoes="Texto revisto"))
    oficina.publicar()
    return TestClient(criar_app(oficina.pasta / "pacotes"), raise_server_exceptions=False)


def test_manifesto_aponta_para_o_pacote_mais_recente(cliente):
    r = cliente.get("/v1/catalogo", params={"formato": 1})
    m = r.json()
    assert r.status_code == 200
    assert (m["versao"], m["formato"], m["publicado_em"]) == (2, 1, "2026-12-27T12:00:00Z")
    assert r.headers["cache-control"] == "public, max-age=3600"
    pacote = cliente.get(m["url"])
    assert len(pacote.content) == m["bytes"]
    assert hashlib.sha256(pacote.content).hexdigest() == m["sha256"]
    assert pacote.headers["cache-control"] == "public, max-age=31536000, immutable"
    assert pacote.json()["exercicios"][0]["instrucoes"] == "Texto revisto"


def test_versao_antiga_continua_no_ar(cliente):
    r = cliente.get("/v1/catalogo/versoes/1")
    assert r.status_code == 200
    assert r.json()["exercicios"][0]["versao"] == 1


@pytest.mark.parametrize("url", ["/v1/catalogo", "/v1/catalogo/versoes/1"])
def test_etag(cliente, url):
    etag = cliente.get(url).headers["etag"]
    for enviado in (etag, f"W/{etag}", f'"outro", {etag}', "*"):
        r = cliente.get(url, headers={"If-None-Match": enviado})
        assert (r.status_code, r.content, r.headers["etag"]) == (304, b"", etag)
        assert "cache-control" in r.headers
    assert cliente.get(url, headers={"If-None-Match": '"outro"'}).status_code == 200


@pytest.mark.parametrize("url, status", [
    ("/v1/catalogo?formato=2", 404),
    ("/v1/catalogo?formato=0", 422),
    ("/v1/catalogo?formato=abc", 422),
    ("/v1/catalogo/versoes/99", 404),
    ("/v1/catalogo/versoes/0", 422),
    ("/v1/catalogo/versoes/abc", 422),
    ("/nada", 404),
])
def test_erros_em_problem_json(cliente, url, status):
    r = cliente.get(url)
    assert r.status_code == r.json()["status"] == status
    assert r.headers["content-type"] == "application/problem+json"
    assert r.headers["cache-control"] == "no-store"


def test_api_nao_aceita_escrita(cliente):
    r = cliente.post("/v1/catalogo", json={})
    assert r.status_code == 405
    assert r.headers["allow"] == "GET"
    metodos = {m for rota in cliente.get("/openapi.json").json()["paths"].values() for m in rota}
    assert metodos == {"get"}


def test_saude(cliente):
    r = cliente.get("/saude")
    assert r.json() == {"estado": "ok", "versao_catalogo": 2}
    assert r.headers["cache-control"] == "no-store"


def test_nao_inicia_sem_pacote(tmp_path):
    with pytest.raises(CatalogoInvalido, match="Nenhum pacote"):
        criar_app(tmp_path)
