"""Valida as fontes e gera o próximo pacote do catálogo.

    python -m topo_api.publicar              # só confere
    python -m topo_api.publicar --gravar     # grava pacotes/N.json e o manifesto
"""

import argparse
import hashlib
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

from .catalogo import PASTA, CatalogoInvalido, carregar
from .modelos import FORMATO, Manifesto, Pacote


def montar(fontes: Path, versao: int) -> Pacote:
    partes = {nome: json.loads((fontes / f"{nome}.json").read_text(encoding="utf-8"))
              for nome in ("dimensoes", "opcoes", "exercicios")}
    return Pacote(versao=versao, formato=FORMATO, **partes)


def conferir_continuidade(anterior: Pacote, novo: Pacote) -> None:
    """IDs publicados não somem, e mudar um item exige aumentar a versão dele."""
    erros = []
    atuais = {d.id for d in novo.dimensoes}
    erros += [f"dimensão {d.id} sumiu" for d in anterior.dimensoes if d.id not in atuais]
    for nome, marca in (("opcoes", "retirada"), ("exercicios", "retirado")):
        itens = {i.id: i for i in getattr(novo, nome)}
        for velho in getattr(anterior, nome):
            item = itens.get(velho.id)
            if item is None:
                erros.append(f"{velho.id} sumiu. Marque como {marca}")
            elif item.versao < velho.versao or (item.versao == velho.versao and item != velho):
                erros.append(f"{velho.id} mudou. Use a versão {velho.versao + 1} ou maior")
    if erros:
        raise CatalogoInvalido("; ".join(erros))


def publicar(pasta: Path, agora: datetime, gravar: bool) -> Manifesto | None:
    """Devolve o manifesto da nova versão ou None se nada mudou."""
    destino = pasta / "pacotes"
    publicados = carregar(destino)
    novo = montar(pasta / "fontes", max(publicados, default=0) + 1)
    if publicados:
        anterior = Pacote.model_validate_json(publicados[max(publicados)].corpo)
        conferir_continuidade(anterior, novo)
        if novo.model_copy(update={"versao": anterior.versao}) == anterior:
            return None
    corpo = novo.model_dump_json().encode("utf-8")
    manifesto = Manifesto(
        versao=novo.versao, formato=novo.formato, publicado_em=agora.replace(microsecond=0),
        url=f"/v1/catalogo/versoes/{novo.versao}",
        sha256=hashlib.sha256(corpo).hexdigest(), bytes=len(corpo),
    )
    if gravar:
        destino.mkdir(exist_ok=True)
        # "x" recusa sobrescrever: um pacote publicado é imutável.
        with (destino / f"{novo.versao}.json").open("xb") as f:
            f.write(corpo)
        with (destino / f"{novo.versao}.manifesto.json").open("xb") as f:
            f.write(manifesto.model_dump_json(indent=2).encode("utf-8") + b"\n")
    return manifesto


def main() -> int:
    opcoes = argparse.ArgumentParser(description="Valida e publica o catálogo do Topo.")
    opcoes.add_argument("--gravar", action="store_true", help="grava o pacote; sem isto, só confere")
    gravar = opcoes.parse_args().gravar
    try:
        manifesto = publicar(PASTA, datetime.now(UTC), gravar)
    except (CatalogoInvalido, ValueError, OSError) as erro:
        print(f"Catálogo recusado: {erro}", file=sys.stderr)
        return 1
    if manifesto is None:
        print("Nada mudou desde a última versão.")
    else:
        print(f"Versão {manifesto.versao} {'gravada' if gravar else 'válida, ainda não gravada'}: "
              f"{manifesto.bytes} bytes, sha256 {manifesto.sha256}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
