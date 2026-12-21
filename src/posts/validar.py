"""Checagens sem IA. Cada problema vira um aviso; nada é corrigido em silêncio."""

from __future__ import annotations

import re

from posts.esquema import Exemplo, Redacao, TextoIdioma
from posts.texto import normalizar

MIN_PALAVRAS, MAX_PALAVRAS = 60, 100
# Termos que quem não é da área não entende; a lista pode crescer.
JARGAO = {"api", "apis", "ip", "endpoint", "endpoints", "token", "tokens", "backend", "middleware", "deploy",
          "framework", "jwt", "embedding", "embeddings", "chunk", "chunks", "requisicoes", "requisicao"}
SEQUENCIA = 8  # palavras seguidas iguais às do resumo
MAX_PROMPT_IMAGEM = 2048  # limite do FLUX.1 schnell
FECHAMENTO = {"pt": ("coment", "compartilh"), "en": ("comment", "share")}


def _tokens(texto: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", normalizar(texto))


def contar_palavras(texto: str) -> int:
    return len(re.findall(r"\w+(?:[-'’]\w+)*", texto))


def trechos_copiados(texto: str, fonte: str, n: int = SEQUENCIA) -> list[str]:
    def seqs(t):
        p = _tokens(t)
        return [" ".join(p[i:i + n]) for i in range(len(p) - n + 1)]
    da_fonte = set(seqs(fonte))
    return [s for s in seqs(texto) if s in da_fonte]


def _idioma(nome: str, t: TextoIdioma, exemplos: list[Exemplo], fonte: str, base: str) -> list[str]:
    avisos = []
    n = contar_palavras(t.post)
    if not MIN_PALAVRAS <= n <= MAX_PALAVRAS:
        avisos.append(f"{nome}: o post tem {n} palavras (esperado: {MIN_PALAVRAS} a {MAX_PALAVRAS})")
    faltam = [r for r in FECHAMENTO[nome] if r not in normalizar(t.post)]
    if faltam:
        avisos.append(f"{nome}: falta o convite para comentar e compartilhar")
    if not 3 <= len(t.hashtags) <= 5 or "#" in t.post:
        avisos.append(f"{nome}: use de 3 a 5 hashtags, só no campo próprio")
    if jargao := sorted(JARGAO & set(_tokens(f"{t.post} {t.legenda}"))):
        avisos.append(f"{nome}: troque por palavras comuns: {', '.join(jargao)}")
    if not 2 <= len(t.apontamentos) <= 3:
        avisos.append(f"{nome}: use 2 ou 3 apontamentos")
    ids = {e.id for e in exemplos}
    if invalidos := [i for i in t.exemplos_usados if i not in ids]:
        avisos.append(f"{nome}: exemplos inexistentes: {', '.join(invalidos)}")
    if exemplos and not t.exemplos_usados:
        avisos.append(f"{nome}: há exemplo confirmado, mas o post não usou nenhum")
    texto = f"{t.post}\n{t.legenda}"
    if novos := sorted(set(re.findall(r"\d+", texto)) - set(re.findall(r"\d+", base))):
        avisos.append(f"{nome}: números sem origem nos exemplos: {', '.join(novos)}")
    if copias := trechos_copiados(texto, fonte):
        avisos.append(f"{nome}: trecho igual ao do resumo: \"{copias[0]}\"")
    return avisos


def validar(r: Redacao, exemplos: list[Exemplo], fonte_curso: str, base: str) -> list[str]:
    """`fonte_curso`: extração da aula. `base`: textos enviados à redação (origem dos números)."""
    avisos = _idioma("pt", r.pt, exemplos, fonte_curso, base)
    if normalizar(r.pt.post) == r.pt.post.lower():
        avisos.append("pt: o texto está sem acentos")
    avisos += _idioma("en", r.en, exemplos, fonte_curso, base)
    if len(r.imagem.prompt) > MAX_PROMPT_IMAGEM:
        avisos.append(f"imagem: prompt com mais de {MAX_PROMPT_IMAGEM} caracteres")
    return avisos
