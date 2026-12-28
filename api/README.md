# API do catálogo • Topo

Distribui o catálogo de exercícios em pacotes versionados. É só leitura: não recebe treinos, medidas nem perfis e não tem login nem banco. O contrato está em [Arquitetura de dados e API](../docs/ARQUITETURA.md).

| Caminho | Resposta |
| --- | --- |
| `GET /v1/catalogo?formato=1` | Manifesto da versão mais recente, com endereço, tamanho e `sha256` do pacote |
| `GET /v1/catalogo/versoes/{versao}` | Pacote completo e imutável |
| `GET /saude` | Estado do serviço |
| `GET /docs` | Página para experimentar a API |

## Rodar no Windows

Na raiz do projeto, no PowerShell:

```powershell
.\.venv\Scripts\python.exe -m uvicorn --factory topo_api.app:criar_app --app-dir api --no-access-log
```

Abra <http://127.0.0.1:8000/docs>. O `--no-access-log` evita guardar o endereço IP de quem consulta. A página `/docs` carrega arquivos da internet; os outros caminhos não.

## Testar

```powershell
.\.venv\Scripts\python.exe -m pytest tests/banco api/tests
```

## Mudar o catálogo

1. Edite os arquivos de `catalogo/fontes`. Ao mudar um exercício ou uma opção, aumente a `versao` dele. Para tirar um item, marque `retirado` ou `retirada` como `true`, sem apagar.
2. A partir da pasta `api`, confira e depois publique:

```powershell
..\.venv\Scripts\python.exe -m topo_api.publicar
..\.venv\Scripts\python.exe -m topo_api.publicar --gravar
```

3. Reinicie a API, que carrega os pacotes ao iniciar.

Não edite `catalogo/pacotes`. A API confere o `sha256` e não inicia se um pacote tiver sido alterado.

## Organização

- `topo_api/modelos.py`: contrato e validações do pacote
- `topo_api/catalogo.py`: leitura e conferência dos pacotes
- `topo_api/publicar.py`: geração de uma nova versão
- `topo_api/app.py`: endpoints, cache e erros
