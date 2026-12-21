"""Localiza uma aula ou um tópico nas extrações do Projeto 1 (só leitura, sem IA).

Usamos data/extracoes/<módulo>/<aula>.json porque ali cada aula já está
separada em conceitos e ferramentas. Só existem extrações dos módulos em que
o comando `resumir` do Projeto 1 já rodou.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

from posts.texto import palavras, radical


@dataclass
class Aula:
    modulo: str
    numero: int
    tema: str
    conceitos: list[dict]
    ferramentas: list[str]
    texto: str = ""  # extração inteira, para checar cópias


def _textos(valor) -> list[str]:
    if isinstance(valor, str):
        return [valor]
    itens = valor.values() if isinstance(valor, dict) else valor if isinstance(valor, list) else []
    return [t for i in itens for t in _textos(i)]


def carregar(raiz: Path) -> list[Aula]:
    aulas = []
    for arq in sorted(raiz.glob("*/*.json")):
        e = json.loads(arq.read_text(encoding="utf-8"))["extracao"]
        aulas.append(Aula(arq.parent.name, int(arq.stem), e["tema_uma_linha"], e["conceitos"],
                          [f["nome"] for f in e["ferramentas"]],
                          "\n".join(_textos(e))))
    if not aulas:
        raise SystemExit(f"Nenhuma extração encontrada em {raiz}. Rode `resumir` no Projeto 1.")
    return aulas


def _numero_modulo(nome: str) -> int | None:
    m = re.match(r"\s*(\d+)", nome)
    return int(m.group(1)) if m else None


def por_aula(aulas: list[Aula], modulo: int, numero: int) -> Aula:
    do_modulo = [a for a in aulas if _numero_modulo(a.modulo) == modulo]
    if not do_modulo:
        raise SystemExit(f"O módulo {modulo} ainda não tem resumo. Rode `resumir` no Projeto 1.")
    for a in do_modulo:
        if a.numero == numero:
            return a
    raise SystemExit(f"A aula {numero} não existe no resumo do módulo {modulo}.")


def por_topico(aulas: list[Aula], topico: str, limite: int = 3) -> list[tuple[Aula, dict]]:
    """Conceitos mais próximos do tópico. Exige ao menos metade das palavras em comum.

    Palavra no nome do conceito vale 1; só na definição, 0,5.
    """
    alvo = {radical(p) for p in palavras(topico)}
    if not alvo:
        return []
    notas = []
    for a in aulas:
        for c in a.conceitos:
            nome = {radical(p) for p in palavras(c["nome"])}
            definicao = {radical(p) for p in palavras(c["definicao"])}
            nota = sum(1 if r in nome else 0.5 if r in definicao else 0 for r in alvo) / len(alvo)
            if nota >= 0.5:
                notas.append((nota, a, c))
    notas.sort(key=lambda n: -n[0])
    return [(a, c) for _, a, c in notas[:limite]]


def termos(nomes: list[str]) -> list[str]:
    """Nomes viram termos de busca: "Model Context Protocol (MCP)" vira dois termos."""
    saida: dict[str, None] = {}
    for nome in nomes:
        dentro = re.findall(r"\(([^)]*)\)", nome)
        fora = re.sub(r"\([^)]*\)", " ", nome)
        for parte in [fora, *(p for d in dentro for p in re.split(r"[/,]", d))]:
            parte = " ".join(parte.split())
            if len(parte) > 1:
                saida.setdefault(parte.lower(), None)
    return list(saida)
