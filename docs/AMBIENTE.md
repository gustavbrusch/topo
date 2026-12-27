# Preparação do ambiente • Topo

Diretório de trabalho no Windows — `E:\Projects\treino-local`.

A etapa atual cobre ferramentas, dependências e decisões de arquitetura. Não há servidor FastAPI do aplicativo, projeto Android, telas ou nova migração nesta etapa. O laboratório TypeScript existente continua separado.

## Verificação local

Abra o PowerShell no diretório do projeto e execute o diagnóstico.

```powershell
Set-Location -LiteralPath 'E:\Projects\treino-local'
.\verificar-ambiente.ps1
```

O diagnóstico procura a pasta .venv do projeto, valida as dependências do Python, verifica Android Studio, Java, Kotlin e procura o SDK. O código de saída 0 indica ferramentas localizadas e 2 indica pendência. Nenhum serviço é iniciado e nenhum aplicativo é compilado.

## Resultado da preparação nesta máquina

| Ferramenta | Situação |
| --- | --- |
| Python 3.12.16 | Ambiente virtual em `.venv` |
| FastAPI 0.169.0, Pydantic 2.14.4 e Uvicorn 0.58.0 | Importações verificadas |
| pytest 9.2.0 e HTTPX 0.28.1 | Importações verificadas |
| SQLite 3.55.0 | Disponível no Python local. A versão do dispositivo será verificada separadamente. |
| Android Studio, JBR 25.0.4.1 e Kotlin/JVM 2.4.0 | Localizados. Java e compilador responderam às consultas de versão. |
| Android SDK | Pendente nos locais verificados. Não foram aceitas licenças ou baixadas imagens de emulador. |

Essas versões descrevem o ambiente local. As versões do Gradle, do Android Gradle Plugin e do Kotlin do projeto móvel deverão ser compatibilizadas quando o projeto for criado. Não há necessidade de Gradle global nesta etapa.

## Pendência para Android

Se já existir um SDK em uma pasta personalizada, informe a pasta raiz com `-SdkPath`. O diagnóstico também reconhece ANDROID_HOME, ANDROID_SDK_ROOT e o caminho local convencional.

No [SDK Manager do Android Studio](https://developer.android.com/studio/intro/update), acesse **Tools > SDK Manager**. Se a instalação abrir o assistente inicial, a seleção dos componentes pode aparecer ali. Selecione uma plataforma Android estável, Android SDK Build-Tools e Android SDK Platform-Tools. Confira o local escolhido e revise os termos apresentados antes de aceitar. Execute o diagnóstico outra vez. Emulador e imagem de sistema podem ser escolhidos depois, conforme o aparelho de testes.

## Python isolado

Configure o interpretador do editor como `.venv\Scripts\python.exe`. Usar o executável diretamente dispensa ativação no terminal. As dependências diretas e transitivas estão fixadas em `requirements-dev.lock`. O comando abaixo apenas verifica consistência.

```powershell
.\.venv\Scripts\python.exe -m pip check
```

Esta máquina usa o Python 3.12 fornecido pelo ambiente do Codex como base da .venv. Uma atualização que mude a pasta do interpretador pode exigir recriar a .venv. Para preparar outra cópia no Windows com Python 3.12 disponível pelo inicializador py, use uma pasta de projeto sem .venv existente.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.lock
.\verificar-ambiente.ps1
```

A pasta .venv é local e não acompanha o pacote. Não compartilhar bancos pessoais, chaves de assinatura ou configurações privadas. Não foram alteradas as variáveis permanentes de ambiente do Windows.

## Quando a construção for solicitada

O cliente Kotlin deverá abrir o diário local mesmo em modo avião. Uma proposta é empregar Jetpack Compose para interface e Room sobre SQLite. FastAPI poderá oferecer um catálogo versionado. A indisponibilidade da API não deve impedir o registro de uma série. Consulte [Composição de exercícios](COMPOSICAO.md) para exemplos e critérios de aceite.
