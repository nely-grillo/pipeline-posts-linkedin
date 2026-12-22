"""Clona os repositórios públicos da conta e procura termos neles (sem IA).

A lista vem da API pública do GitHub, sem chave, então repositórios novos
entram sozinhos. A busca é local: lê só arquivos versionados e commits.
"""

from __future__ import annotations

import json
import logging
import math
import os
import re
import subprocess
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

from posts.texto import normalizar, palavras

log = logging.getLogger(__name__)

EXTENSOES = {".py", ".ipynb", ".js", ".ts", ".tsx", ".jsx", ".mjs", ".sh", ".md", ".txt", ".toml",
             ".yml", ".yaml", ".html", ".css", ".sql", ".r", ".pl", ".f90", ".f", ".for", ".java", ".go"}
IGNORAR = re.compile(r"(^|/)(node_modules|vendor|dist|build|\.venv|venv)/|\.min\.|(^|/)(package-lock\.json|requirements[^/]*\.txt|robots\.txt)$")
LISTA = "publicos.json"
TAMANHO_MAX = 300_000  # bytes; acima disso costuma ser dado ou arquivo gerado
# Citações de aula (ex.: 'Aula 01, ~min 3 (19:51): "..."') não podem ir para o post.
CITACAO_AULA = re.compile(r"\baula \d+.*~\s*min", re.IGNORECASE)


@dataclass
class Evidencia:
    arquivo: str  # caminho no repositório, ou "commit <hash>"
    linha: int    # 0 para commits
    termo: str
    trecho: str


@dataclass
class Resultado:
    repositorio: str
    nota: float = 0.0
    evidencias: list[Evidencia] = field(default_factory=list)

    @property
    def termos(self) -> list[str]:
        return sorted({e.termo for e in self.evidencias})


def listar(usuario: str) -> list[dict]:
    repos: list[dict] = []
    pagina = 1
    while True:
        url = f"https://api.github.com/users/{usuario}/repos?per_page=100&page={pagina}"
        req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
                                                   "User-Agent": "pipeline-posts"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            lote = json.load(resp)
        repos += [r for r in lote if not r["fork"] and not r["private"]]
        if len(lote) < 100:
            return repos
        pagina += 1


def _git(*args: str, cwd: Path | None = None) -> str:
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, errors="replace",
                       env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    if r.returncode:
        raise RuntimeError(r.stderr.strip() or f"git {args[0]} falhou")
    return r.stdout


def atualizar(usuario: str, destino: Path) -> list[str]:
    """Clona o que falta e atualiza o resto. Falha em um repositório não para os outros."""
    destino.mkdir(parents=True, exist_ok=True)
    repos = listar(usuario)
    # A busca só usa esta lista: um repositório que virou privado ou foi apagado
    # sai dos posts, mesmo que a cópia local ainda exista.
    (destino / LISTA).write_text(json.dumps([r["name"] for r in repos]), encoding="utf-8")
    prontos = []
    for r in repos:
        nome, pasta = r["name"], destino / r["name"]
        try:
            if pasta.exists():
                _git("pull", "--ff-only", "--quiet", cwd=pasta)
            else:
                _git("clone", "--quiet", r["clone_url"], str(pasta))
            prontos.append(nome)
        except RuntimeError as e:
            log.warning("%s: não atualizado (%s)", nome, e)
    return prontos


def _padrao(termo: str) -> re.Pattern:
    """Uma palavra: palavra inteira. Várias: todas na mesma linha, em qualquer ordem e flexão.

    Assim "limitar chamadas" acha "limite de chamadas", e "rate limiting" acha rate_limit.
    """
    partes = palavras(termo)
    if len(partes) < 2:
        return re.compile(rf"(?<![a-z0-9]){re.escape(''.join(partes))}s?(?![a-z0-9])")
    # Radical de 5 letras: um pouco mais solto que o do curso, porque exige todas as palavras.
    # Palavras de até 3 letras precisam ser iguais ("ip" não pode achar "ipsum").
    return re.compile("".join(
        rf"(?=.*(?<![a-z0-9]){re.escape(p[:5])}{'(?![a-z0-9])' if len(p) <= 3 else ''})" for p in partes))


def _linhas(pasta: Path):
    """Gera (arquivo, número da linha, texto) dos arquivos versionados e dos commits."""
    for nome in _git("ls-files", "-z", cwd=pasta).split("\0"):
        arq = pasta / nome
        if (not nome or IGNORAR.search(nome) or arq.suffix.lower() not in EXTENSOES
                or arq.is_symlink() or not arq.is_file() or arq.stat().st_size > TAMANHO_MAX):
            continue
        for n, linha in enumerate(arq.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            yield nome, n, linha
    try:
        commits = _git("log", "--format=%h%x09%s", cwd=pasta)
    except RuntimeError:  # repositório ainda sem commits
        return
    for c in commits.splitlines():
        h, _, assunto = c.partition("\t")
        yield f"commit {h}", 0, assunto


def buscar(raiz: Path, termos: list[str], permitidos: set[str], por_termo: int = 5) -> list[Resultado]:
    """Repositórios com evidências, do mais ao menos relacionado.

    Só entram os públicos que estão em `permitidos` (projetos de IA).

    Termos raros pesam mais: se todos os repositórios têm a palavra, ela diz pouco.
    """
    padroes = {t: _padrao(t) for t in termos if palavras(t)}
    resultados = []
    publicos = json.loads((raiz / LISTA).read_text(encoding="utf-8"))
    pastas = [raiz / n for n in sorted(permitidos & set(publicos)) if (raiz / n / ".git").exists()]
    for pasta in pastas:
        res, contagem = Resultado(pasta.name), dict.fromkeys(padroes, 0)
        for arquivo, n, linha in _linhas(pasta):
            if CITACAO_AULA.search(linha):
                continue
            norm = normalizar(linha)
            for t, p in padroes.items():
                if contagem[t] < por_termo and p.search(norm):
                    contagem[t] += 1
                    res.evidencias.append(Evidencia(arquivo, n, t, linha.strip()[:200]))
        if res.evidencias:
            resultados.append(res)
    for r in resultados:
        for t in r.termos:
            com_termo = sum(t in x.termos for x in resultados)
            r.nota += math.log(1 + len(pastas) / com_termo)
    return sorted(resultados, key=lambda r: -r.nota)
