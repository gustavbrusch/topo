"""Contrato do catálogo, formato 1. Descrito em docs/ARQUITETURA.md."""

from collections import Counter
from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

FORMATO = 1

Id = Annotated[str, StringConstraints(pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$")]
IdOpcao = Annotated[str, StringConstraints(pattern=r"^[a-z0-9]+(-[a-z0-9]+)*\.[a-z0-9]+(-[a-z0-9]+)*$")]
Texto = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Positivo = Annotated[int, Field(ge=1)]


class Modelo(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Dimensao(Modelo):
    id: Id
    nome: Texto


class Opcao(Modelo):
    id: IdOpcao
    versao: Positivo
    dimensao: Id
    nome: Texto
    movimentos: Annotated[list[Id], Field(min_length=1)]
    altura_mais_dificil: Literal["subir", "descer"] | None = None
    retirada: bool = False


class Musculo(Modelo):
    nome: Texto
    papel: Literal["principal", "secundario", "estabilizador"]


class Exercicio(Modelo):
    id: Id
    versao: Positivo
    nome: Texto
    movimento: Id
    modalidade: Literal["musculacao", "calistenia"]
    medida: Literal["reps", "segundos"]
    resistencia: Literal["corpo", "carga", "elastico", "contrapeso"]
    lateralidade: Literal["bilateral", "unilateral", "alternada"]
    opcoes: list[IdOpcao] = []
    equipamentos: list[Texto] = []
    musculos: Annotated[list[Musculo], Field(min_length=1)]
    instrucoes: Texto
    retirado: bool = False


def _repetidos(valores) -> list[str]:
    return sorted(v for v, n in Counter(valores).items() if n > 1)


class Pacote(Modelo):
    versao: Positivo
    formato: Literal[1]
    dimensoes: list[Dimensao]
    opcoes: list[Opcao]
    exercicios: Annotated[list[Exercicio], Field(min_length=1)]

    @model_validator(mode="after")
    def _conferir_referencias(self):
        erros: list[str] = []
        for nome in ("dimensoes", "opcoes", "exercicios"):
            erros += [f"{nome}: ID repetido {i}" for i in _repetidos(x.id for x in getattr(self, nome))]
        nomes = _repetidos(" ".join(e.nome.casefold().split()) for e in self.exercicios)
        erros += [f"exercicios: nome repetido {n}" for n in nomes]

        dimensoes = {d.id for d in self.dimensoes}
        opcoes = {o.id: o for o in self.opcoes}
        movimentos = {e.movimento for e in self.exercicios}

        for o in self.opcoes:
            if o.dimensao not in dimensoes:
                erros.append(f"{o.id}: dimensão inexistente {o.dimensao}")
            if o.id.split(".")[0] != o.dimensao:
                erros.append(f"{o.id}: o ID deve começar pela dimensão {o.dimensao}")
            erros += [f"{o.id}: movimento repetido {m}" for m in _repetidos(o.movimentos)]
            erros += [f"{o.id}: nenhum exercício usa o movimento {m}" for m in o.movimentos if m not in movimentos]

        for e in self.exercicios:
            erros += [f"{e.id}: equipamento repetido {x}" for x in _repetidos(x.casefold() for x in e.equipamentos)]
            erros += [f"{e.id}: músculo repetido {x}" for x in _repetidos(m.nome.casefold() for m in e.musculos)]
            usadas = [opcoes[i] for i in e.opcoes if i in opcoes]
            erros += [f"{e.id}: opção inexistente {i}" for i in e.opcoes if i not in opcoes]
            erros += [f"{e.id}: mais de uma opção em {d}" for d in _repetidos(o.dimensao for o in usadas)]
            if sum(o.altura_mais_dificil is not None for o in usadas) > 1:
                erros.append(f"{e.id}: mais de uma opção define a altura")
            for o in usadas:
                if e.movimento not in o.movimentos:
                    erros.append(f"{e.id}: {o.id} não vale para o movimento {e.movimento}")
                if o.retirada and not e.retirado:
                    erros.append(f"{e.id}: usa a opção retirada {o.id}")
        if erros:
            raise ValueError("; ".join(erros))
        return self


class Manifesto(Modelo):
    versao: Positivo
    formato: Positivo
    publicado_em: datetime
    url: str
    sha256: Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{64}$")]
    bytes: Positivo


class Saude(Modelo):
    estado: Literal["ok"] = "ok"
    versao_catalogo: int


class Problema(Modelo):
    """RFC 9457, application/problem+json."""

    type: str = "about:blank"
    title: str
    status: int
    detail: str
