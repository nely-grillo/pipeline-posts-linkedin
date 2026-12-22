"""Configuração lida do .env."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parents[2]
load_dotenv(RAIZ / ".env")

DIR_REPOS = RAIZ / "dados" / "repos"


def github_usuario() -> str:
    valor = os.getenv("GITHUB_USUARIO", "").strip()
    if not valor:
        raise SystemExit("Variável GITHUB_USUARIO não definida no .env (veja .env.example).")
    return valor


def dir_extracoes() -> Path:
    tutor = Path(os.getenv("TUTOR_DIR", "").strip() or "../tutor-curso-ingenharia-ia")
    return (RAIZ / tutor).resolve() / "data" / "extracoes"


MODELO_LLM = os.getenv("MODELO_LLM", "").strip() or "gemini-3.5-flash-lite"
DIR_CACHE = RAIZ / "dados" / "cache"
DIR_SAIDAS = RAIZ / "saidas"
ARQ_REPOS_IA = RAIZ / "repositorios_ia.txt"
ARQ_ESTILO = RAIZ / "estilo.md"
ARQ_EXPERIENCIAS = RAIZ / "experiencias.md"


def repos_ia() -> set[str]:
    linhas = (l.strip() for l in ARQ_REPOS_IA.read_text(encoding="utf-8").splitlines())
    return {l for l in linhas if l and not l.startswith("#")}


def gemini_api_key() -> str:
    valor = os.getenv("GEMINI_API_KEY", "").strip()
    if not valor:
        raise SystemExit("Variável GEMINI_API_KEY não definida no .env (veja .env.example).")
    return valor
