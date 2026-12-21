from posts.esquema import Exemplo, Imagem, Redacao, TextoIdioma
from posts.validar import validar

EX = [Exemplo(id="E1", o_que_foi_feito="salva a cada 50 textos", origem="repositorio")]


def _texto(corpo, **k):
    return TextoIdioma(abertura=corpo, apontamentos=["é", "b"], exemplo="", fechamento="", **k)


def _red(pt, usados=("E1",)):
    en = "word " * 60 + "comment and share"
    tags = ["a", "b", "c"]
    return Redacao(pt=_texto(pt, legenda="l", hashtags=tags, exemplos_usados=list(usados)),
                   en=_texto(en, legenda="l", hashtags=tags, exemplos_usados=["E1"]),
                   imagem=Imagem(prompt="p", texto_alternativo="t"))


BOM = "palavra " * 60 + "comente e compartilhe"


def test_post_bom_nao_tem_aviso():
    assert validar(_red(BOM), EX, "outra coisa", "50") == []


def test_acusa_tamanho_fechamento_e_exemplo_inventado():
    avisos = " ".join(validar(_red("curto", ["E9"]), EX, "", ""))
    assert "palavras" in avisos and "convite" in avisos and "E9" in avisos


def test_acusa_jargao_e_falta_de_acentos():
    r = _red(BOM + " API")
    r.pt.apontamentos = ["a", "b"]
    avisos = " ".join(validar(r, EX, "", ""))
    assert "api" in avisos and "acentos" in avisos


def test_post_montado_em_blocos():
    t = TextoIdioma(abertura="A", apontamentos=["→ um", "dois"], exemplo="E", fechamento="F",
                    legenda="", hashtags=[], exemplos_usados=[])
    assert t.post == "A\n\n→ um\n→ dois\n\nE\n\nF"


def test_acusa_numero_sem_origem():
    assert any("99" in a for a in validar(_red(BOM + " 99"), EX, "", "50"))


def test_acusa_copia_do_resumo_mesmo_com_outra_pontuacao():
    fonte = "O limite de requisições protege a API contra uso abusivo sempre."
    copia = " o limite, de requisições protege a api contra uso"
    assert any("resumo" in a for a in validar(_red(BOM + copia), EX, fonte, ""))
