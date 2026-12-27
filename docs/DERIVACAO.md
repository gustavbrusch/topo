# Cadastro de exercícios derivados

Para variações que combinam várias características, consulte a [especificação de composição](COMPOSICAO.md). Ela preserva uma única origem e acrescenta escolhas independentes.

## Três ações diferentes

| Intenção | Ação | Resultado |
| --- | --- | --- |
| Usar o mesmo movimento de ontem | Selecionar na lista | Mantém o ID e o histórico. |
| Corrigir o texto do cadastro | Editar no serviço | Mantém o ID e cria uma revisão. |
| Acompanhar outra variação separadamente | Derivar | Gera outro ID com vínculo à revisão de origem. |

Exemplo de família de puxadas

```text
Barra fixa                         reps
├── Barra com elástico             assistida
├── Barra com cinto                carga
└── Barra supinada                 reps
    └── Barra supinada com cinto   carga
```

A árvore indica de onde o cadastro veio. Uma progressão de treino pode ir de barra assistida para barra livre, no sentido inverso ao cadastro. O futuro mapa de habilidades precisa de relações próprias com critérios de avanço.

## Contrato do formulário

1. Localizar o exercício-base e escolher “Criar variação”.
2. Mostrar o nome e a revisão de origem. Exigir outro nome. Preencher modalidade, medida, equipamento e instruções com os campos da versão selecionada.
3. Permitir substituir qualquer um desses campos. Conferir instruções copiadas quando a medida ou equipamento mudar.
4. Mostrar uma prévia das diferenças e salvar a nova identidade e a primeira revisão na mesma transação. O menu de laboratório já solicita os campos em sequência. A prévia visual fica para Android.
5. Abrir a variação com histórico e metas vazios. Ao editar o pai depois, conservar os valores copiados no filho.

## Cenários de aceitação

- **Academia**. Derivar “Supino inclinado” de “Supino reto” preserva a medida de carga e permite trocar o equipamento. Os totais permanecem separados.
- **Calistenia**. Derivar “Barra assistida” de “Barra fixa” troca o tipo de entrada. Aceitar repetições com elástico E1 ou contrapeso em kg. Rejeitar ambos simultaneamente.
- **Equipamento**. Trocar E1 por E2 entre sessões da mesma variação mantém o histórico e suspende a comparação automática entre elas. Usar nomes estáveis para os elásticos.
- **Revisão**. Corrigir uma instrução do pai após o treino mantém o texto histórico e a origem da variação. Por cautela, a regra atual começa outra sequência de comparação a cada revisão.
- **Falha**. Nome vazio, nome duplicado após normalização ou origem inexistente precisam deixar o total de exercícios inalterado.

## Decisões para validar com uso pessoal

Testar se mudanças de pegada justificam outra variação, se uma simples correção de texto deveria preservar as sugestões e se equipamento e instruções precisam ser campos estruturados. Por enquanto, uma diferença que exige histórico próprio justifica derivar. Mudanças de carga por série cabem na mesma variação.
