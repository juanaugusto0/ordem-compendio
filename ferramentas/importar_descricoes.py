#!/usr/bin/env python3
"""Leva as descricoes escritas em descricoes/itens.md para as paginas do compendio.

O arquivo de entrada tem um bloco por item, no formato:

    ## Nome do item

    Texto da descricao.

O script localiza o item pelo nome, insere o texto entre a etiqueta de fonte e a
tabela de dados e valida o resultado. Sem `--check` ele grava; com `--check` so
relata o que faria.
"""

from __future__ import annotations

import argparse
import difflib
import html
import re
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PAGINAS = RAIZ / "docs" / "itens"
ENTRADA_PADRAO = RAIZ / "descricoes" / "itens.md"
RELATORIO = RAIZ / "docs" / "referencias" / "cobertura.md"

CABECALHO = re.compile(r"^(?P<nivel>#{2,4}) \[(?P<nome>[^\]]+)\]\(#[^)]*\)\s*$")
# Titulo em HTML: usado nas habilidades de trilha para nao poluir o indice lateral.
CABECALHO_HTML = re.compile(r'^<h4 id="(?P<id>[^"]+)"><a href="#[^"]*">(?P<nome>.+?)</a></h4>\s*$')
HTML_NO_TEXTO = re.compile(r"^<h[1-6][ >]", re.I)


def titulo_do_bloco(linha: str) -> tuple[int, str] | None:
    achado = CABECALHO.match(linha)
    if achado:
        return len(achado.group("nivel")), achado.group("nome")
    achado = CABECALHO_HTML.match(linha)
    if achado:
        return 4, html.unescape(achado.group("nome"))
    return None
FONTE = re.compile(r"^`[^`]+`\s*$")
CATEGORIA = re.compile(r"^### Categoria (?P<cat>0|I{1,3}V?)\s*$")
TITULO = re.compile(r"^#{1,6} ")
TABELA = re.compile(r"^\|")

# Blocos que, por natureza do material, nao tem texto de descricao e por isso nao
# contam como pendencia. Chave: (pagina sem extensao, nome do bloco em chave()).
# Ex.: a trilha Maledictologo comeca direto no NEX no AS 1, sem paragrafo de apresentacao.
SEM_DESCRICAO_NO_LIVRO: set[tuple[str, str]] = {
    ("ocultista", "maledictologo"),
}


def sem_acento(texto: str) -> str:
    decomposto = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in decomposto if not unicodedata.combining(c))


def chave(nome: str) -> str:
    return re.sub(r"\s+", " ", sem_acento(nome)).strip().casefold()


def ler_pagina(caminho: Path) -> list[str]:
    return caminho.read_text(encoding="utf-8").replace("\r\n", "\n").split("\n")


def remover_comentarios(texto: str) -> str:
    """Apaga blocos <!-- --> mantendo a numeracao das linhas."""

    def troca(achado: re.Match) -> str:
        return "\n" * achado.group(0).count("\n")

    return re.sub(r"<!--.*?-->", troca, texto, flags=re.S)


def ler_entradas(caminho: Path) -> list[dict]:
    if not caminho.exists():
        raise SystemExit(f"arquivo nao encontrado: {caminho}")
    entradas: list[dict] = []
    atual: dict | None = None
    conteudo = remover_comentarios(caminho.read_text(encoding="utf-8").replace("\r\n", "\n"))
    for numero, linha in enumerate(conteudo.split("\n"), start=1):
        titulo = re.match(r"^(#{1,4})\s+(.+)$", linha)
        if titulo:
            if len(titulo.group(1)) == 1:
                atual = None  # titulo de secao: so separa, nao e item
            else:
                atual = {"nome": titulo.group(2).strip(), "linha": numero, "corpo": []}
                entradas.append(atual)
        elif atual is not None:
            atual["corpo"].append(linha)
    for entrada in entradas:
        entrada["texto"] = "\n".join(entrada.pop("corpo")).strip("\n")
    return entradas


def faixa_do_bloco(linhas: list[str], inicio: int) -> tuple[int, int | None]:
    """Devolve (fim do bloco, indice da etiqueta de fonte)."""
    fim = len(linhas)
    for i in range(inicio + 1, len(linhas)):
        if linhas[i].startswith("#") or CABECALHO_HTML.match(linhas[i]):
            fim = i
            break
    fonte = next((i for i in range(inicio + 1, fim) if FONTE.match(linhas[i])), None)
    return fim, fonte


def indexar(pasta: Path) -> dict[str, list[dict]]:
    indice: dict[str, list[dict]] = {}
    indice["_pasta"] = pasta.resolve().relative_to(RAIZ).as_posix()
    for pagina in sorted(pasta.glob("*.md")):
        if pagina.name == "index.md":
            continue
        linhas = ler_pagina(pagina)
        categoria = ""
        for i, linha in enumerate(linhas):
            checagem = CATEGORIA.match(linha)
            if checagem:
                categoria = checagem.group("cat")
                continue
            titulo = titulo_do_bloco(linha)
            if linha.startswith("## ") and not titulo:
                categoria = ""
                continue
            if not titulo:
                continue
            nivel, nome_bloco = titulo
            fim, fonte = faixa_do_bloco(linhas, i)
            if fonte is None:
                continue  # modificacoes e aprimoramentos nao sao itens
            indice.setdefault(chave(nome_bloco), []).append(
                {
                    "nome": nome_bloco,
                    "pagina": pagina,
                    "inicio": i,
                    "fim": fim,
                    "fonte": fonte,
                    "categoria": categoria,
                    "nivel": nivel,
                }
            )
    return indice


def validar_texto(nome: str, texto: str) -> list[str]:
    problemas = []
    if not texto.strip():
        problemas.append("descricao vazia")
        return problemas
    for linha in texto.split("\n"):
        if TITULO.match(linha):
            problemas.append(f'linha com titulo markdown ("{linha.strip()[:40]}"); use **negrito**')
        if TABELA.match(linha.strip()):
            problemas.append(f'linha comecando com "|" ("{linha.strip()[:40]}"); o script le como tabela')
        if HTML_NO_TEXTO.match(linha.strip()):
            problemas.append("linha com titulo em HTML; deixe o titulo apenas no cabecalho do bloco")
    if len(texto.strip()) < 20:
        problemas.append(f"texto muito curto ({len(texto.strip())} caracteres); confira se colou tudo")
    return problemas


def sugerir(identificador: str, indice: dict[str, list[dict]]) -> str:
    palavras = {p for p in identificador.split() if len(p) >= 3}
    candidatos = []
    for chave_item in indice:
        if chave_item.startswith("_"):
            continue
        palavras_item = {p for p in chave_item.split() if len(p) >= 3}
        proporcao = difflib.SequenceMatcher(None, identificador, chave_item).ratio()
        if proporcao >= 0.7 or (palavras & palavras_item):
            candidatos.append((proporcao, chave_item))
    candidatos.sort(reverse=True)
    return ", ".join(f'"{indice[c][0]["nome"]}"' for _, c in candidatos[:3])


def localizar(linhas: list[str], nome: str) -> tuple[int, int, int] | None:
    """Acha o bloco pelo nome no estado atual do arquivo.

    Devolve (inicio do bloco, fim do bloco, linha da fonte).
    """
    alvo = chave(nome)
    for i, linha in enumerate(linhas):
        titulo = titulo_do_bloco(linha)
        if not titulo or chave(titulo[1]) != alvo:
            continue
        fim, fonte = faixa_do_bloco(linhas, i)
        if fonte is None:
            return None
        return i, fim, fonte
    return None


def gravar(pagina: Path, nome: str, texto: str) -> str:
    """Insere ou substitui a descricao e devolve 'novo' ou 'atualizado'."""
    linhas = ler_pagina(pagina)
    local = localizar(linhas, nome)
    if local is None:
        raise SystemExit(f'"{nome}": bloco nao encontrado em {pagina.name}')
    inicio_bloco, fim, fonte = local

    depois_da_fonte = fonte + 1
    fim_texto = fim
    for i in range(depois_da_fonte, fim):
        if TABELA.match(linhas[i]):
            fim_texto = i
            break
    atual = [l for l in linhas[depois_da_fonte:fim_texto] if l.strip()]
    acao = "atualizado" if atual else "novo"

    resto = linhas[fim_texto:]
    if resto and not resto[0].strip():
        resto = resto[1:]
    novas = linhas[:depois_da_fonte] + [""] + texto.split("\n") + [""] + resto
    pagina.write_text("\n".join(novas), encoding="utf-8", newline="\n")
    return acao


def gerar_relatorio(indice: dict[str, list[dict]], entrada: Path, titulo: str) -> str:
    itens = sorted(
        (registro for nome, registros in indice.items() if not nome.startswith("_") for registro in registros),
        key=lambda d: (d["pagina"].stem, d["inicio"]),
    )
    faltando = []
    sem_texto_livro = []
    linhas = [
        titulo,
        "",
        "Gerado por `ferramentas/importar_descricoes.py`. Não edite à mão.",
        "",
        f"Preencha as descrições em `{entrada.resolve().relative_to(RAIZ).as_posix()}` e rode:",
        "",
        "```text",
        "python ferramentas/importar_descricoes.py "
        f"--paginas {indice['_pasta']} --arquivo {entrada.resolve().relative_to(RAIZ).as_posix()} --relatorio CAMINHO",
        "```",
        "",
    ]
    total = len(itens)
    prontos = 0
    pagina_atual = None
    tabela: list[str] = []
    for item in itens:
        linhas_pagina = ler_pagina(item["pagina"])
        fim, _ = faixa_do_bloco(linhas_pagina, item["inicio"])
        inicio_texto = item["fonte"] + 1
        for i in range(inicio_texto, fim):
            if TABELA.match(linhas_pagina[i]):
                fim = i
                break
        trecho = [
            l
            for l in linhas_pagina[inicio_texto:fim]
            if l.strip() and not l.strip().startswith("<!--")
        ]
        tem = bool(trecho) and not any(TABELA.match(l) for l in trecho)
        excecao = (item["pagina"].stem, chave(item["nome"])) in SEM_DESCRICAO_NO_LIVRO
        if tem:
            prontos += 1
        elif excecao:
            sem_texto_livro.append(item["nome"])
        else:
            faltando.append(item["nome"])
        if pagina_atual != item["pagina"].stem:
            pagina_atual = item["pagina"].stem
            titulo = f"## {pagina_atual}"
            tabela.extend(["", titulo, "", "| Item | Categoria | Descrição |", "|:--|:--:|:--:|"])
        if tem:
            estado = "sim"
        elif excecao:
            estado = "sem texto no livro"
        else:
            estado = "falta"
        tabela.append(f"| {item['nome']} | {item['categoria'] or '—'} | {estado} |")

    if sem_texto_livro:
        linhas.append(f"**{prontos + len(sem_texto_livro)} de {total} itens cobertos** "
                      f"({prontos} com descrição + {len(sem_texto_livro)} sem texto no livro).")
    else:
        linhas.append(f"**{prontos} de {total} itens com descrição.**")
    linhas.append("")
    if faltando:
        linhas.append(f"Faltam {len(faltando)}.")
    else:
        linhas.append("Nenhum item pendente.")
    linhas.extend(tabela)
    return "\n".join(linhas) + "\n"


def principal() -> int:
    parser = argparse.ArgumentParser(description="Importa descricoes para as paginas do compendio.")
    parser.add_argument("--arquivo", type=Path, default=ENTRADA_PADRAO, help="arquivo de entrada")
    parser.add_argument("--paginas", type=Path, default=PAGINAS, help="pasta com as paginas alvo")
    parser.add_argument("--check", action="store_true", help="valida sem gravar")
    parser.add_argument("--relatorio", type=Path, default=None, help="caminho do relatorio de cobertura")
    parser.add_argument("--titulo", default="Cobertura das descrições", help="titulo do relatorio")
    args = parser.parse_args()

    entradas = ler_entradas(args.arquivo)
    indice = indexar(args.paginas)
    if not entradas:
        raise SystemExit("nenhum item encontrado no arquivo (cada item comeca com '## Nome')")

    erros: list[str] = []
    vazios = 0
    vistos: dict[str, int] = {}
    aplicados: list[tuple[str, str]] = []

    for entrada in entradas:
        nome = entrada["nome"]
        linha = entrada["linha"]
        identificador = chave(nome)
        if identificador == chave("Substitua pelo nome do primeiro item"):
            continue
        if identificador in vistos:
            erros.append(f'linha {linha}: "{nome}" aparece de novo (ja na linha {vistos[identificador]})')
            continue
        vistos[identificador] = linha

        nome_base = nome.rsplit("@", 1)[0].strip() if "@" in nome else nome
        registros = indice.get(chave(nome_base), [])
        if registros and len(registros) > 1 and "@" in nome:
            alvo = nome.rsplit("@", 1)[1].strip().lower()
            filtrados = [r for r in registros if r["pagina"].stem == alvo]
            if filtrados:
                registros = filtrados
        if not registros:
            sugestao = sugerir(identificador, indice)
            erros.append(
                f'linha {linha}: "{nome}" nao existe em {indice["_pasta"]}/'
                + (f" — parecido com: {sugestao}" if sugestao else "")
            )
            continue
        if len(registros) > 1:
            # bloco de item usa ####; notas de secao (homebrew, modificacoes) usam ###
            especificos = [r for r in registros if r["nivel"] == 4]
            if len(especificos) == 1:
                registros = especificos
        if len(registros) > 1:
            locais = ", ".join(f"{r['pagina'].stem}:{r['inicio'] + 1}" for r in registros)
            paginas = ", ".join(sorted({r["pagina"].stem for r in registros}))
            erros.append(f'linha {linha}: "{nome}" existe em mais de um lugar ({locais}); '
                         f'use "{nome} @pagina" com uma destas: {paginas}')
            continue

        if not entrada["texto"].strip():
            if any((r["pagina"].stem, chave(r["nome"])) in SEM_DESCRICAO_NO_LIVRO for r in registros):
                continue  # sem texto por natureza do material: nao conta como pendencia
            vazios += 1
            continue
        problemas = validar_texto(nome, entrada["texto"])
        if problemas:
            for problema in problemas:
                erros.append(f'linha {linha}: "{nome}" — {problema}')
            continue

        if args.check:
            aplicados.append((nome, "ok"))
        else:
            limpo = nome.rsplit("@", 1)[0].strip() if "@" in nome else nome
            aplicados.append((limpo, gravar(registros[0]["pagina"], registros[0]["nome"], entrada["texto"])))

    for nome, acao in aplicados:
        print(f"  {acao:<11} {nome}")
    if erros:
        print(f"\n{len(erros)} problema(s):")
        for erro in erros:
            print(f"  - {erro}")

    if args.relatorio and not args.check:
        args.relatorio.parent.mkdir(parents=True, exist_ok=True)
        args.relatorio.write_text(
            gerar_relatorio(indexar(args.paginas), args.arquivo, args.titulo), encoding="utf-8", newline="\n"
        )
        print(f"\nrelatorio: {args.relatorio.resolve().relative_to(RAIZ)}")

    print()
    print(f"{len(aplicados)} item(ns) {'validado(s)' if args.check else 'gravado(s)'}, "
          f"{vazios} em branco, {len(erros)} erro(s).")
    if not args.check:
        print("Rode: python -m zensical build --strict")
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(principal())
