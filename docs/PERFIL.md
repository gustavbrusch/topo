# Perfil e métricas • especificação

**Estado** — especificação aprovada pelo usuário em 27 de dezembro de 2026, incluindo as regras complementares e os ajustes da [arquitetura de dados](ARQUITETURA.md), aprovados no mesmo dia. Os itens em Pendente continuam em aberto. As telas estão desenhadas em [design/topo.penpot](../design/topo.penpot). Em 28 de dezembro de 2026 foi implementado só o que cabe ao banco. O aplicativo ainda não existe.

## O que foi decidido pelo usuário

- O aplicativo identifica a pessoa por **perfis no aparelho**, com PIN opcional. Não há login, conta nem servidor.
- O perfil guarda **peso corporal** e **medidas do corpo**, com data, além de **altura e nascimento**.
- A **cópia na conta Google** é opcional e começa desligada.
- Peso ou medida digitada errada pode ser **corrigida ou apagada** direto, sem guardar o original.
- O aplicativo mostra um **resumo dos treinos**, calculado do histórico.

## Regras complementares

1. Cada perfil tem os próprios exercícios, metas, treinos e medidas.
2. O perfil fica aberto até a pessoa sair, inclusive depois de fechar o aplicativo. Se o PIN estiver ligado, ele é pedido ao abrir o aplicativo e ao trocar de perfil.
3. O PIN evita entradas por engano e não criptografa o banco. Quem o esquece confirma com o bloqueio do celular e cria outro.
4. Só o nome é obrigatório. Altura e nascimento não entram nas sugestões.
5. Pesos ficam em gramas e medidas em milímetros, ambos inteiros. Cada registro guarda a data, e um registro novo não substitui o anterior. Corrigir ou apagar um registro errado é uma ação separada.
6. O peso informado ao encerrar o treino é opcional e também entra no histórico de peso. Ele continua lá se o treino for removido e pode ser apagado separadamente.
7. O resumo conta treinos encerrados, topos completados e avanços aceitos. Ele não é digitado nem gravado como total. O topo é avaliado pela meta que valia no treino, e o treino conta no dia em que começou, pelo horário do celular. Treinos removidos ficam fora.
8. A cópia exporta um perfil inteiro com a versão do esquema. Restaurar cria um perfil novo e não apaga nada.
9. Excluir um perfil apaga os dados dele, pede confirmação e oferece exportar uma cópia antes.

## Efeito no banco

Cada perfil tem o próprio arquivo SQLite, com um esquema novo criado para o Android. Exportar, restaurar e excluir são operações sobre esse arquivo. Um banco separado guarda a lista de perfis e a verificação do PIN, que não acompanha a cópia.

O [modelo SQLite v1](SQLITE.md) não tem perfil e continua só no laboratório. Se for preciso aproveitar dados dele, a saída é um importador. O modelo está em [Arquitetura de dados e API](ARQUITETURA.md).

## Pendente

- Definir se o catálogo inicial é copiado para cada perfil ou compartilhado entre eles.
- Definir quantas tentativas de PIN são aceitas.
- Desenhar a opção de cópia na conta Google e a correção de medidas, e trocar o texto da tela que diz que tudo fica só no aparelho.
- Desenhar a confirmação de exclusão, os erros de PIN e os erros de restauração.
