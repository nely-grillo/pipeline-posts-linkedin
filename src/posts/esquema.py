"""Formato das respostas do Gemini e do post.json."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class Preparacao(BaseModel):
    """Chamada 1: do assunto da aula para o dia a dia."""
    ideia: str = Field(description="o tema como substantivo neutro, em até 6 palavras, sem tecnologia nem julgamento; "
                                   'ex.: "fila de espera", "senha de acesso"')
    problema: str = Field(description="problema concreto do dia a dia, em 1 ou 2 frases simples, sem jargão")
    outro_lado: str = Field(description="a situação de quem usa o serviço normalmente, encontra essa regra ou mecanismo "
                                        "e precisa se adaptar, em 1 frase simples")
    aplicacoes: list[str] = Field(description="2 a 4 situações comuns em que a ideia ajuda, sem jargão")
    termos_busca: list[str] = Field(description="8 a 12 termos de 1 ou 2 palavras que apareceriam em código, "
                                                "README ou commits, em português e inglês")


class Avaliacao(BaseModel):
    evidencia: str = Field(description="id da evidência, ex.: E3")
    o_que_mostra: str = Field(description="1 frase: o que o trecho faz de fato")
    relacao: Literal["direta", "outro_lado", "nenhuma"] = Field(
        description="direta: cria ou aplica o mecanismo do tema; outro_lado: se adapta a esse mecanismo quando ele "
                    "existe em outro serviço; nenhuma: não trata do tema")
    o_que_foi_feito: str = Field(description="se houver relação: 1 ou 2 frases simples com o problema e como foi "
                                             'resolvido, só com o que o trecho mostra; senão, ""')


class Confirmacao(BaseModel):
    """Chamada 2: o modelo avalia cada evidência, em vez de só listar as boas."""
    avaliacoes: list[Avaliacao] = Field(description="uma por evidência, na mesma ordem")


class TextoIdioma(BaseModel):
    """O post vem em partes; as quebras de linha são do Python, para o formato nunca variar."""
    abertura: str = Field(description="problema do dia a dia, em 1 frase ou pergunta")
    apontamentos: list[str] = Field(description="2 ou 3 ideias curtas, sem marcador no início")
    exemplo: str = Field(description="1 ou 2 frases com o que foi feito (ou a aplicação possível) e onde mais serve")
    fechamento: str = Field(description="1 pergunta e o convite para comentar e compartilhar")
    legenda: str
    hashtags: list[str]
    exemplos_usados: list[str] = Field(description="ids dos exemplos citados no post")

    @property
    def post(self) -> str:
        pontos = "\n".join(f"→ {a.strip().lstrip('→-• ')}" for a in self.apontamentos)
        return "\n\n".join([self.abertura.strip(), pontos, self.exemplo.strip(), self.fechamento.strip()])


class Imagem(BaseModel):
    prompt: str = Field(description="em inglês, sem pedir texto, letras ou código na imagem")
    texto_alternativo: str = Field(description="descrição da imagem em português, para acessibilidade")


class Redacao(BaseModel):
    """Chamada 3: o post."""
    pt: TextoIdioma
    en: TextoIdioma
    imagem: Imagem


class Exemplo(BaseModel):
    id: str
    o_que_foi_feito: str
    origem: Literal["repositorio", "experiencia"]
    repositorio: str | None = None
    arquivo: str | None = None
    linha: int | None = None


class Post(BaseModel):
    entrada: dict
    gerado_em: str
    modelo_texto: str
    problema: str
    exemplos: list[Exemplo]
    pt: TextoIdioma
    en: TextoIdioma
    imagem: Imagem
    avisos: list[str]
