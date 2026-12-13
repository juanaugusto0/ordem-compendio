# Modelos de formatação

Padrões usados nas páginas do compêndio. Servem para que qualquer entrada nova
fique igual às existentes, sem precisar decidir formato a cada item.

## Regras gerais

- Uma página por tipo de item; cada item é um título `##` (ou `###` quando a
  página tem grupos).
- A primeira linha depois do título é sempre a etiqueta, no formato
  `` `FONTE · p. PÁGINA` · `Tipo` · `Categoria X` · `N espaços` ``.
- A etiqueta é separada por `·` (ponto médio), sem espaço antes ou depois.
- A tabela vem depois da etiqueta e tem cabeçalho com alinhamento ao centro.
- A descrição original vai em **Descrição.** logo abaixo da tabela.
- **Regras.** só aparece quando existe efeito que não cabe na tabela. Use lista
  com marcadores quando forem vários efeitos.
- Homebrew recebe a etiqueta de fonte `HB` e, se for adaptação de outro item,
  uma linha `Adaptado de:` no fim das regras.
- Nomes de arquivo em minúsculas, com hífens e sem acento.

## Item de arma

```markdown
## Nome da arma

`OPRPG · p. 00` · `Arma tática` · `Categoria I` · `2 espaços`

| Dano | Crítico | Alcance | Tipo | Empunhadura |
|:--:|:--:|:--:|:--:|:--:|
| 2d6 | 19 | Médio | Corte (C) | Duas mãos |

**Descrição.** Texto original da fonte.

**Regras.** Efeitos que não cabem na tabela.
```

## Item de proteção

```markdown
## Nome da proteção

`OPRPG · p. 00` · `Proteção leve` · `Categoria I` · `2 espaços`

| Defesa | Penalidade em testes |
|:--:|:--:|
| +5 | — |

**Descrição.** Texto original da fonte.
```

## Item de munição

```markdown
## Nome da munição

`OPRPG · p. 00` · `Munição` · `Categoria I` · `1 espaço`

| Armas compatíveis | Duração |
|:--|:--|
| Armas de fogo de duas mãos | Uma cena |

**Descrição.** Texto original da fonte.
```

## Item de equipamento geral

```markdown
## Nome do equipamento

`OPRPG · p. 00` · `Acessório` · `Categoria I` · `1 espaço`

| Uso | Ação |
|:--|:--|
| +2 em uma perícia | Empunhar |

**Descrição.** Texto original da fonte.
```

Para explosivos, troque a tabela por:

```markdown
| Alcance | Raio | Dano | Resistência |
|:--|:--:|:--|:--|
| Médio (arremesso) | 6 m | 8d6 de perfuração | Reflexos DT Agi reduz à metade |
```

## Item paranormal

```markdown
## Nome do item

`AS 03 · p. 000` · `Item paranormal` · `Categoria III` · `1 espaço`

| Elemento | Ativação | Custo |
|:--:|:--|:--|
| Sangue | Ação padrão | 2 PE |

**Descrição.** Texto original da fonte.

**Regras.** Efeito do item.
```

## Maldição

```markdown
### Nome da maldição

`OPRPG · p. 000` · `Maldição de arma` · `Sangue` · `+I categoria`

| Aplicável a | Custo de categoria | Efeito |
|:--|:--:|:--|
| Armas | Primeira +II, seguintes +I | Resumo do efeito |

**Descrição.** Texto original da fonte.
```

## Item amaldiçoado especial

```markdown
### Nome do item

`OPRPG · p. 000` · `Item amaldiçoado especial` · `Morte` · `Categoria II` · `1 espaço`

| Ativação | Custo | Preço da maldição |
|:--|:--:|:--|
| Ação padrão | 2 PE | Descrição do preço |

**Descrição.** Texto original da fonte.
```

## Adicionar uma página de tipo nova

1. Crie o arquivo em `docs/itens/` com o nome do tipo.
2. Adicione a linha na tabela da página [Itens](../itens/index.md).
3. Registre a mudança em [Modificações](../modificacoes.md).