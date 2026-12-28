"""API do catálogo do Topo: só leitura, sem login, sem banco e sem dados pessoais."""

import hashlib
from http import HTTPStatus
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, Header, HTTPException, Query, Request, Response
from fastapi import Path as Caminho
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as ErroHTTP

from .catalogo import PASTA, CatalogoInvalido, carregar
from .modelos import Manifesto, Pacote, Problema, Saude

UMA_HORA = "public, max-age=3600"
UM_ANO = "public, max-age=31536000, immutable"
IfNoneMatch = Annotated[str | None, Header()]


def problema(status: int, detalhe: str, headers: dict | None = None) -> Response:
    corpo = Problema(title=HTTPStatus(status).phrase, status=status, detail=detalhe)
    return Response(corpo.model_dump_json(), status, {**(headers or {}), "Cache-Control": "no-store"},
                    media_type="application/problem+json")


def com_etag(corpo: bytes, cache: str, if_none_match: str | None) -> Response:
    etag = f'"{hashlib.sha256(corpo).hexdigest()}"'
    headers = {"ETag": etag, "Cache-Control": cache}
    pedidos = {p.strip().removeprefix("W/") for p in (if_none_match or "").split(",")}
    if etag in pedidos or "*" in pedidos:
        return Response(status_code=304, headers=headers)
    return Response(corpo, headers=headers, media_type="application/json")


def _erros(*status: int) -> dict:
    esquema = {"schema": Problema.model_json_schema()}
    return {s: {"description": HTTPStatus(s).phrase, "content": {"application/problem+json": esquema}}
            for s in status}


NAO_MUDOU = {304: {"description": "Não mudou desde o ETag enviado"}}


def criar_app(pasta: Path = PASTA / "pacotes") -> FastAPI:
    pacotes = carregar(pasta)
    if not pacotes:
        raise CatalogoInvalido(f"Nenhum pacote publicado em {pasta}")
    recentes: dict[int, Manifesto] = {}
    for versao in sorted(pacotes):
        recentes[pacotes[versao].manifesto.formato] = pacotes[versao].manifesto

    app = FastAPI(title="Topo • catálogo", version="1.0.0",
                  description="Distribui o catálogo de exercícios. Não recebe treinos, medidas nem perfis.")

    @app.exception_handler(ErroHTTP)
    async def erro_http(_: Request, erro: ErroHTTP):
        return problema(erro.status_code, str(erro.detail), erro.headers)

    @app.exception_handler(RequestValidationError)
    async def erro_parametro(_: Request, erro: RequestValidationError):
        campos = sorted({str(e["loc"][-1]) for e in erro.errors()})
        return problema(422, f"Parâmetro inválido: {', '.join(campos)}")

    @app.exception_handler(Exception)
    async def erro_interno(_: Request, __: Exception):
        return problema(500, "Falha interna")

    @app.get("/v1/catalogo", response_model=Manifesto, responses={**NAO_MUDOU, **_erros(404, 422)},
             summary="Manifesto da versão mais recente no formato pedido")
    async def manifesto(formato: Annotated[int, Query(ge=1)] = 1, if_none_match: IfNoneMatch = None):
        if formato not in recentes:
            raise HTTPException(404, f"Não há catálogo no formato {formato}")
        return com_etag(recentes[formato].model_dump_json().encode("utf-8"), UMA_HORA, if_none_match)

    @app.get("/v1/catalogo/versoes/{versao}", response_model=Pacote, responses={**NAO_MUDOU, **_erros(404, 422)},
             summary="Pacote completo e imutável")
    async def pacote(versao: Annotated[int, Caminho(ge=1)], if_none_match: IfNoneMatch = None):
        if versao not in pacotes:
            raise HTTPException(404, f"Não existe a versão {versao}")
        return com_etag(pacotes[versao].corpo, UM_ANO, if_none_match)

    @app.get("/saude", response_model=Saude, summary="Estado do serviço")
    async def saude(response: Response):
        response.headers["Cache-Control"] = "no-store"
        return Saude(versao_catalogo=max(pacotes))

    return app
