# Topo

Diário de treino para Android que reúne musculação e calistenia, funciona sem internet e mostra quando é hora de avançar. O nome vem do topo da faixa de repetições: quando todas as séries chegam lá, o aplicativo sugere o próximo passo.

![Quatro telas do Topo: início, registro da barra assistida, remada com os dois lados e aviso de topo completo com sugestão de 62,5 kg](docs/imagens/treino.png)

> **Estado do projeto:** em construção. As regras, as telas e o banco de dados estão definidos, e a API do catálogo funciona no computador. O aplicativo Android ainda não foi construído, então não há APK para instalar.

## Como funciona

Cada exercício tem uma meta em séries e faixa, como 3 × 8–12 com 60 kg, e um próximo passo escolhido por você.

| No treino | O que o Topo sugere |
| --- | --- |
| Supino 3 × 8–12 com 60 kg. Fez 12, 12, 12 | Subir para 62,5 kg e voltar a mirar 8 ou mais |
| Mesmo supino. Fez 12, 12, 10 | Manter 60 kg |
| Barra assistida 3 × 5–8 com 20 kg de ajuda. Fez 8, 8, 8 | Reduzir a ajuda para 15 kg |
| Prancha 3 × 20–40 s. Fez 40, 40, 40 | Passar para a próxima variação |

Os valores são ilustrativos, não recomendações de treino. A sugestão sempre explica o motivo e só vale depois que você confirma.

## O que está planejado

- **Variações sem repetir cadastro.** Uma flexão com pés elevados, mãos em diamante e carga nasce da flexão tradicional em uma única etapa.
- **Registro fiel ao treino.** Carga, elástico, contrapeso, isometria, séries de aquecimento e os dois lados em exercícios unilaterais.
- **Histórico preservado.** Editar um exercício não reescreve treinos antigos, e uma correção mantém o valor original.
- **Perfis no aparelho.** Várias pessoas podem usar o mesmo celular, com PIN opcional, sem conta nem login.
- **Peso, medidas e resumo dos treinos**, sem que o peso corporal bloqueie um avanço.
- **Dados locais em SQLite**, com cópia para exportar e restaurar.

![Quatro telas do Topo: perfil com resumo de oito semanas, gráfico de peso e medidas, registro de medidas e dados do perfil](docs/imagens/perfil.png)

## Tecnologia

| Parte | Escolha | Situação |
| --- | --- | --- |
| Aplicativo | Kotlin no Android, com SQLite no aparelho | A construir |
| Banco do aplicativo | SQLite, um arquivo por perfil | Esquema pronto e testado no computador |
| Backend | Python com FastAPI, para distribuir um catálogo opcional | Funcionando no computador, sem hospedagem |
| Laboratório | TypeScript no Node.js 24, com SQLite | Funcionando, com 17 testes |
| Design | Penpot, com marca, componentes e 22 telas | Pronto para importar |

O registro do treino não depende do servidor. Jetpack Compose e Room são propostas para a etapa móvel.

## Experimente o laboratório

É preciso ter o Node.js 24 ou superior. Não há pacotes para instalar.

```sh
git clone https://github.com/gustavbrusch/topo.git
cd topo
node scripts/demo.ts
node --test tests/harness.test.ts estudos/heranca/modelo.test.ts
```

A demonstração usa dados fictícios em memória. O [guia do laboratório](docs/LABORATORIO.md) traz o menu interativo e um roteiro passo a passo.

Para navegar pelas telas, importe [design/topo.penpot](design/topo.penpot) no [Penpot](https://penpot.app) e abra o modo de visualização. O arquivo inclui também uma versão clara anterior. Ele é uma cópia de 27 de dezembro de 2026 e não acompanha edições feitas no Penpot.

## Documentação

**Regras aprovadas**
- [Regra de evolução](docs/EVOLUCAO.md): quando avançar carga, altura ou exercício
- [Registro de séries](docs/REGISTRO.md): lados, isometria, tentativas e correções
- [Composição de exercícios](docs/COMPOSICAO.md): como combinar características em uma variação
- [Perfil e métricas](docs/PERFIL.md): perfis, medidas e cópia dos dados

**Projeto e dados**
- [Produto e roteiro](docs/PRODUTO.md): decisões e próximas entregas
- [Arquitetura de dados e API](docs/ARQUITETURA.md): decisões, modelo e contratos
- [API do catálogo](api/README.md): como rodar, testar e publicar
- [Banco do perfil](db/perfil/001.sql) e [banco do aparelho](db/aparelho/001.sql), usados pelo aplicativo
- [Modelo SQLite](docs/SQLITE.md) e [migração inicial](db/001.sql) do laboratório
- [Cadastro e derivação](docs/DERIVACAO.md) e o [estudo de herança](estudos/heranca/README.md)

**Desenvolvimento**
- [Ambiente e ferramentas](docs/AMBIENTE.md): preparação no Windows e diagnóstico
- [Guia de manutenção](AGENTS.md): contratos do projeto e configuração do Claude Code

## Próximos passos

1. Cadastro no Android, com busca e criação de variações
2. Registro do treino, com recuperação após fechar o aplicativo
3. Exportação e restauração dos dados
4. Metas por faixa e sugestões de avanço

## Licença

Ainda não há licença definida. O código está visível para consulta, mas isso não concede permissão de uso, cópia ou distribuição.
