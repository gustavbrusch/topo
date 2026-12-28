import json
import shutil
import sys
from datetime import UTC, datetime
from pathlib import Path

import pytest

API = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(API))

from topo_api.publicar import publicar  # noqa: E402

DATA = datetime(2026, 12, 27, 12, tzinfo=UTC)


class Oficina:
    """Cópia descartável do catálogo, para editar as fontes e publicar versões fictícias."""

    def __init__(self, pasta: Path):
        self.pasta = pasta
        shutil.copytree(API / "catalogo" / "fontes", pasta / "fontes")
        (pasta / "pacotes").mkdir()

    def editar(self, nome, funcao):
        arquivo = self.pasta / "fontes" / f"{nome}.json"
        dados = json.loads(arquivo.read_text(encoding="utf-8"))
        funcao(dados)
        arquivo.write_text(json.dumps(dados), encoding="utf-8")

    def publicar(self, gravar=True):
        return publicar(self.pasta, DATA, gravar)


@pytest.fixture
def oficina(tmp_path):
    return Oficina(tmp_path)
