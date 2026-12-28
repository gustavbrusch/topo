"""Leitura dos pacotes publicados. Tudo é conferido e carregado ao iniciar."""

import hashlib
from dataclasses import dataclass
from pathlib import Path

from .modelos import Manifesto, Pacote

PASTA = Path(__file__).resolve().parents[1] / "catalogo"


class CatalogoInvalido(Exception):
    pass


@dataclass(frozen=True)
class Publicado:
    manifesto: Manifesto
    corpo: bytes


def carregar(pasta: Path) -> dict[int, Publicado]:
    """Devolve os pacotes por versão. Recusa pacote sem manifesto, alterado ou fora do contrato."""
    pacotes = {}
    for arquivo in sorted(pasta.glob("*.json")):
        if arquivo.name.endswith(".manifesto.json"):
            if not arquivo.with_name(arquivo.name.replace(".manifesto", "")).exists():
                raise CatalogoInvalido(f"{arquivo.name}: falta o pacote")
            continue
        try:
            corpo = arquivo.read_bytes()
            manifesto = Manifesto.model_validate_json(arquivo.with_suffix(".manifesto.json").read_bytes())
            pacote = Pacote.model_validate_json(corpo)
        except (OSError, ValueError) as erro:
            raise CatalogoInvalido(f"{arquivo.name}: {erro}") from erro
        if (len(corpo), hashlib.sha256(corpo).hexdigest()) != (manifesto.bytes, manifesto.sha256):
            raise CatalogoInvalido(f"{arquivo.name}: o conteúdo não corresponde ao manifesto")
        if not arquivo.stem == str(pacote.versao) == str(manifesto.versao) or pacote.formato != manifesto.formato:
            raise CatalogoInvalido(f"{arquivo.name}: versão ou formato diferente do manifesto")
        pacotes[pacote.versao] = Publicado(manifesto, corpo)
    return pacotes
