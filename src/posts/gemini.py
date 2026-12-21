"""Chamada ao Gemini com saída estruturada, retentativa e cache.

Adaptado do Projeto 1. O cache guarda cada resposta pelo hash do pedido: se a
cota acabar na terceira chamada, a próxima execução não repete as duas primeiras.
"""

from __future__ import annotations

import hashlib
import logging
import time

from google import genai
from google.genai import errors, types

from posts import config

log = logging.getLogger(__name__)
_cliente: genai.Client | None = None


def _com_retentativa(func, tentativas: int = 5):
    espera = 10
    for n in range(1, tentativas + 1):
        try:
            return func()
        except errors.APIError as e:
            if e.code not in (429, 500, 503) or n == tentativas:
                raise
            log.warning("Gemini respondeu %s; nova tentativa em %ss", e.code, espera)
            time.sleep(espera)
            espera = min(espera * 2, 60)


def _chamar(prompt: str, sistema: str, schema, temperatura: float) -> str:
    global _cliente
    if _cliente is None:
        _cliente = genai.Client(api_key=config.gemini_api_key())
    resp = _com_retentativa(lambda: _cliente.models.generate_content(
        model=config.MODELO_LLM,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=sistema, temperature=temperatura,
            response_mime_type="application/json", response_schema=schema),
    ))
    return resp.text or ""


def gerar_json(prompt: str, sistema: str, schema, temperatura: float = 0.2, refazer: bool = False):
    chave = "\0".join([config.MODELO_LLM, str(temperatura), sistema, prompt,
                       str(schema.model_json_schema())])
    arq = config.DIR_CACHE / f"{hashlib.sha256(chave.encode()).hexdigest()[:24]}.json"
    if arq.exists() and not refazer:
        log.info("%s: resposta do cache", schema.__name__)
        return schema.model_validate_json(arq.read_text(encoding="utf-8"))
    log.info("%s: chamando o Gemini", schema.__name__)
    obj = schema.model_validate_json(_chamar(prompt, sistema, schema, temperatura))
    arq.parent.mkdir(parents=True, exist_ok=True)
    arq.write_text(obj.model_dump_json(indent=1), encoding="utf-8")
    return obj
