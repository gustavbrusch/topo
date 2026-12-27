---
name: especificar
description: Cria ou revisa uma especificação em docs/ do projeto Topo e registra a aprovação do usuário. Use quando pedirem para especificar, definir regras, documentar uma funcionalidade ou aprovar uma especificação, sem mexer em código.
---

# Especificar uma funcionalidade

1. Leia as especificações relacionadas em `docs/` e confira o **Estado** de cada uma. Uma regra aprovada só muda se o usuário pedir. Se a nova regra conflitar com uma aprovada, mostre o conflito antes de escrever.
2. Decida com o usuário o que muda o comportamento. Pergunte uma coisa por vez, com um exemplo de treino e uma recomendação.
3. Escreva `docs/NOME.md` nesta ordem:
   - `# Título • especificação`
   - `**Estado** — ` com a data, o que foi aprovado e a frase `Nada foi implementado.` enquanto for verdade
   - o que o usuário decidiu
   - regras complementares propostas por você, identificadas como propostas
   - exemplos com números e casos de recusa
   - efeito no banco
   - `## Pendente`
4. Atualize o mapa em `README.md`, a lista de leitura em `AGENTS.md` e os trechos de `docs/PRODUTO.md` que mudaram.
5. Termine pedindo a aprovação das regras propostas.

## Aprovação

Só marque como aprovada depois que o usuário aprovar. Use `especificação aprovada pelo usuário em <data por extenso>`, retire a palavra "propostas" do que foi aprovado e mantenha a lista de pendências.

## Limites

Esta skill muda apenas documentos. Não crie código, migração, tela, endpoint ou projeto Gradle.
