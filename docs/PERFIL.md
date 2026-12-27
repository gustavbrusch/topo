# Perfil e métricas • especificação

**Estado** — especificação aprovada pelo usuário em 27 de dezembro de 2026, incluindo as regras complementares. Os itens em Pendente continuam em aberto. As telas estão desenhadas em [design/topo.penpot](../design/topo.penpot). Nada foi implementado.

## O que foi decidido pelo usuário

- O aplicativo identifica a pessoa por **perfis no aparelho**, com PIN opcional. Não há login, conta nem servidor.
- O perfil guarda **peso corporal** e **medidas do corpo**, com data, além de **altura e nascimento**.
- O aplicativo mostra um **resumo dos treinos**, calculado do histórico.

## Regras complementares

1. Cada perfil tem os próprios exercícios, metas, treinos e medidas.
2. O perfil fica aberto até a pessoa sair, inclusive depois de fechar o aplicativo. Se o PIN estiver ligado, ele é pedido ao abrir o aplicativo e ao trocar de perfil.
3. O PIN evita entradas por engano e não criptografa o banco. Quem o esquece confirma com o bloqueio do celular e cria outro.
4. Só o nome é obrigatório. Altura e nascimento não entram nas sugestões.
5. Pesos ficam em gramas e medidas em milímetros, ambos inteiros. Cada registro guarda a data e não substitui o anterior.
6. O peso informado ao encerrar o treino é opcional e também entra no histórico de peso.
7. O resumo conta treinos encerrados, topos completados e avanços aceitos. Ele não é digitado nem gravado como total.
8. A cópia exporta um perfil inteiro com a versão do esquema. Restaurar cria um perfil novo e não apaga nada.
9. Excluir um perfil apaga os dados dele, pede confirmação e oferece exportar uma cópia antes.

## Efeito no banco

O [modelo SQLite v1](SQLITE.md) não tem perfil. A implementação exigirá uma migração numerada que crie o perfil e as medidas, ligue exercícios e treinos ao perfil e atribua os registros existentes a um primeiro perfil. As metas pertencem ao perfil por meio do exercício.

## Pendente

- Definir se o catálogo inicial é copiado para cada perfil ou compartilhado entre eles.
- Definir quantas tentativas de PIN são aceitas.
- Desenhar a confirmação de exclusão, os erros de PIN e os erros de restauração.
