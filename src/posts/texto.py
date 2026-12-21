"""Normalização de texto usada nas buscas (sem acento, sem caixa)."""

from __future__ import annotations

import re
import unicodedata

VAZIAS = set(
    "a o as os um uma uns umas de do da dos das em no na nos nas por para com sem e ou que como "
    "se ao aos entre sobre usar uso the of to in for and with".split()
)


def normalizar(texto: str) -> str:
    decomposto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in decomposto if not unicodedata.combining(c))


def palavras(texto: str) -> list[str]:
    return [p for p in re.findall(r"[a-z0-9]+", normalizar(texto)) if p not in VAZIAS and (len(p) > 1 or p.isdigit())]


def radical(palavra: str) -> str:
    """Radical grosseiro: aproxima "limitar" de "limitação" e "agente" de "agentes"."""
    return palavra[:6]
