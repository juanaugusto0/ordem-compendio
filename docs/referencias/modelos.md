# Modelos de formatação

Padrões das páginas do compêndio. Toda entrada nova deve seguir o modelo do seu
tipo.

## Regras gerais

- Cada página de tipo começa com uma **lista clicável** de todos os itens, na
  mesma ordem das seções, mostrando nome, categoria e espaços ocupados.
- Cada página de tipo é dividida em subseções: `##` para o tipo do livro
  (por exemplo, "Armas táticas — corpo a corpo") e `###` para a categoria de
  requisição (`Categoria 0`, `Categoria I`...).
- Cada item é um título `####` com o nome exato da fonte e um link de volta
  para a lista.
- A lista do topo é a tabela principal: mostra nome, categoria e espaços (e os
  dados de combate, no caso das armas) e leva ao item.
- A primeira linha do item é sempre a etiqueta de fonte:
  `` `FONTE · p. PÁGINA` ``, usando o ponto médio `·` entre obra e página.
- Depois da etiqueta vem a **descrição transcrita do livro**, sem resumir, sem
  reescrever e mantendo a grafia original, inclusive acentos e pontuação.
- A tabela de dados vem depois da descrição, quando o tipo usa tabela.
- Seção `**Regras.**` não é usada, exceto em equipamento geral e apenas quando a
  própria fonte separa a descrição do efeito mecânico.
- Homebrew usa a etiqueta `HB` e, se for adaptação, a linha `Adaptado de:` ao
  final.
- Nomes de arquivo em minúsculas, com hífens e sem acento.

## Arma

```markdown
### Nome da arma

`OPRPG · p. 00`

Descrição transcrita do livro.

| Dano | Crítico | Alcance | Tipo | Espaços |
|:--:|:--:|:--:|:--:|:--:|
| 2d6 | 19 | Médio | C | 2 |
```

Subseções usadas em armas: `Armas simples`, `Armas táticas` e `Armas pesadas`,
cada uma com corpo a corpo (leves, uma mão, duas mãos), disparo ou fogo.
As munições ficam no fim da página de armas, no mesmo formato.

## Proteção

```markdown
### Nome da proteção

`OPRPG · p. 00`

Descrição transcrita do livro.

| Defesa | Categoria | Espaços |
|:--:|:--:|:--:|
| +5 | I | 2 |
```

## Equipamento geral

```markdown
### Nome do equipamento

`OPRPG · p. 00`

Descrição transcrita do livro.

| Espaços |
|:--:|
| 1 |
```

Subseções: `Acessórios`, `Explosivos` e `Itens operacionais`. Quando a fonte
traz o efeito separado da descrição (como nas fichas dos Arquivos Secretos),
acrescente:

```markdown
**Regras.** Apenas o efeito mecânico, transcrito.
```

## Item paranormal

```markdown
### Nome do item

`AS 3 · p. 000`

Descrição completa transcrita do livro, sem tabela embaixo do item: os dados
ficam na lista do topo da página.
```

## Item amaldiçoado

```markdown
## Maldições para armas — Sangue

### Nome da maldição

`OPRPG · pp. 145-146`

Descrição completa transcrita do livro.

Sem tabela embaixo do item: aplicação e custo ficam na lista do topo.

## Itens amaldiçoados especiais

### Nome do item

`OPRPG · p. 147`

Descrição completa transcrita do livro.

Sem tabela embaixo do item: elemento, categoria e espaços ficam na lista do topo.
```

## Adicionar uma página de tipo

1. Crie o arquivo em `docs/itens/` com o nome do tipo.
2. Adicione a linha na tabela da página [Itens](../itens/index.md).
3. Registre a mudança em [Modificações](../modificacoes.md).