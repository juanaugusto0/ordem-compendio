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
import re
import sys
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PAGINAS = RAIZ / "docs" / "itens"
ENTRADA_PADRAO = RAIZ / "descricoes" / "itens.md"
RELATORIO = RAIZ / "docs" / "referencias" / "cobertura.md"

CABECALHO = re.compile(r"^#### \[(?P<nome>[^\]]+)\]\(#[^)]*\)\s*$")
FONTE = re.compile(r"^`[^`]+`\s*$")
CATEGORIA = re.compile(r"^### Categoria (?P<cat>0|I{1,3}V?)\s*$")
TITULO = re.compile(r"^#{1,6} ")
TABELA = re.compile(r"^\|")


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
        if linha.startswith("## "):
            atual = {"nome": linha[3:].strip(), "linha": numero, "corpo": []}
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
        if linhas[i].startswith("#"):
            fim = i
            break
    fonte = next((i for i in range(inicio + 1, fim) if FONTE.match(linhas[i])), None)
    return fim, fonte


def indexar() -> dict[str, list[dict]]:
    indice: dict[str, list[dict]] = {}
    for pagina in sorted(PAGINAS.glob("*.md")):
        if pagina.name == "index.md":
            continue
        linhas = ler_pagina(pagina)
        categoria = ""
        for i, linha in enumerate(linhas):
            checagem = CATEGORIA.match(linha)
            if checagem:
                categoria = checagem.group("cat")
                continue
            if linha.startswith("## "):
                categoria = ""
                continue
            achado = CABECALHO.match(linha)
            if not achado:
                continue
            fim, fonte = faixa_do_bloco(linhas, i)
            if fonte is None:
                continue  # modificacoes e aprimoramentos nao sao itens
            indice.setdefault(chave(achado.group("nome")), []).append(
                {
                    "nome": achado.group("nome"),
                    "pagina": pagina,
                    "inicio": i,
                    "fim": fim,
                    "fonte": fonte,
                    "categoria": categoria,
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
    if len(texto.strip()) < 20:
        problemas.append(f"texto muito curto ({len(texto.strip())} caracteres); confira se colou tudo")
    return problemas


def sugerir(identificador: str, indice: dict[str, list[dict]]) -> str:
    palavras = {p for p in identificador.split() if len(p) >= 3}
    candidatos = []
    for chave_item in indice:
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
        achado = CABECALHO.match(linha)
        if not achado or chave(achado.group("nome")) != alvo:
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


def gerar_relatorio(indice: dict[str, list[dict]]) -> str:
    itens = sorted(
        (registro[0] for registro in indice.values()),
        key=lambda d: (d["pagina"].stem, d["inicio"]),
    )
    faltando = []
    linhas = [
        "# Cobertura das descrições",
        "",
        "Gerado por `ferramentas/importar_descricoes.py`. Não edite à mão.",
        "",
        "Preencha as descrições em `descricoes/itens.md` e rode:",
        "",
        "```text",
        "python ferramentas/importar_descricoes.py --relatorio",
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
        trecho = [l for l in linhas_pagina[inicio_texto:fim] if l.strip()]
        tem = bool(trecho) and not any(TABELA.match(l) for l in trecho)
        if tem:
            prontos += 1
        else:
            faltando.append(item["nome"])
        if pagina_atual != item["pagina"].stem:
            pagina_atual = item["pagina"].stem
            titulo = f"## {pagina_atual}"
            tabela.extend(["", titulo, "", "| Item | Categoria | Descrição |", "|:--|:--:|:--:|"])
        tabela.append(f"| {item['nome']} | {item['categoria'] or '—'} | {'sim' if tem else 'falta'} |")

    linhas.append(f"**{prontos} de {total} itens com descrição.**")
    linhas.append("")
    if faltando:
        linhas.append(f"Faltam {len(faltando)}.")
    else:
        linhas.append("Nenhum item pendente.")
    linhas.extend(tabela)
    return "\n".join(linhas) + "\n"


def principal() -> int:
    parser = argparse.ArgumentParser(description="Importa as descricoes dos itens.")
    parser.add_argument("--arquivo", type=Path, default=ENTRADA_PADRAO, help="arquivo de entrada")
    parser.add_argument("--check", action="store_true", help="valida sem gravar")
    parser.add_argument("--relatorio", action="store_true", help="grava docs/referencias/cobertura.md")
    args = parser.parse_args()

    entradas = ler_entradas(args.arquivo)
    indice = indexar()
    if not entradas:
        raise SystemExit("nenhum item encontrado no arquivo (cada item comeca com '## Nome')")

    erros: list[str] = []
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

        registros = indice.get(identificador, [])
        if not registros:
            sugestao = sugerir(identificador, indice)
            erros.append(
                f'linha {linha}: item "{nome}" nao existe em docs/itens/'
                + (f" — parecido com: {sugestao}" if sugestao else "")
            )
            continue
        if len(registros) > 1:
            locais = ", ".join(f"{r['pagina'].stem}:{r['inicio'] + 1}" for r in registros)
            erros.append(f'linha {linha}: "{nome}" existe em mais de um lugar ({locais})')
            continue

        problemas = validar_texto(nome, entrada["texto"])
        if problemas:
            for problema in problemas:
                erros.append(f'linha {linha}: "{nome}" — {problema}')
            continue

        if args.check:
            aplicados.append((nome, "ok"))
        else:
            aplicados.append((nome, gravar(registros[0]["pagina"], registros[0]["nome"], entrada["texto"])))

    for nome, acao in aplicados:
        print(f"  {acao:<11} {nome}")
    if erros:
        print(f"\n{len(erros)} problema(s):")
        for erro in erros:
            print(f"  - {erro}")

    if args.relatorio and not args.check:
        RELATORIO.parent.mkdir(parents=True, exist_ok=True)
        RELATORIO.write_text(gerar_relatorio(indexar()), encoding="utf-8", newline="\n")
        print(f"\nrelatorio: {RELATORIO.relative_to(RAIZ)}")

    print()
    print(f"{len(aplicados)} item(ns) {'validado(s)' if args.check else 'gravado(s)'}, {len(erros)} erro(s).")
    if not args.check:
        print("Rode: python -m zensical build --strict")
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(principal())
