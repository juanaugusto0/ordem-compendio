# Descrições dos itens

Arquivo de entrada do compêndio. Você cola aqui o texto de cada item; o script
`ferramentas/importar_descricoes.py` leva cada descrição para a página certa.

<!--
COMO PREENCHER

1. Cada item começa com "## " seguido do nome EXATO como aparece no compêndio.
   Ex.: "## Garra do Harpia", "## Proteção leve", "## Balas curtas".
   Nome diferente = erro na importação (o script mostra o nome parecido).

2. O texto vem logo abaixo, em Markdown normal. Uma linha em branco separa
   parágrafos.

3. Não use títulos (#, ##, ###) dentro do texto do item — quebra a estrutura da
   página. Para destacar algo, use **negrito**.

4. Não comece linha com "|" — o script interpreta como tabela.

5. O texto entra entre a etiqueta de fonte e a tabela de dados do item. Rodando
   o script de novo, o que está aqui substitui o que estiver na página.

6. Pode deixar itens de fora. Para ver quantos faltam:

     python ferramentas/importar_descricoes.py --check --relatorio

7. Para checar sem gravar nada:

     python ferramentas/importar_descricoes.py --check

EXEMPLO (apague este comentário quando começar):

## Nome do item de exemplo

Um parágrafo de descrição do item.

Outro parágrafo, se houver.
-->

## Substitua pelo nome do primeiro item

Cole aqui o texto desse item.
