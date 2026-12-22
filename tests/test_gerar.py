import json

from posts import config, gemini, gerar
from posts.esquema import Avaliacao, Confirmacao, Imagem, Preparacao, Redacao, TextoIdioma
from tests.test_repositorios import _repo


def test_fluxo_sem_rede(tmp_path, monkeypatch):
    repos = tmp_path / "repos"
    repos.mkdir()
    _repo(repos, "a", {"x.py": "def f():\n    pass  # espera quando a cota acaba\n"})
    monkeypatch.setattr(config, "DIR_REPOS", repos)
    monkeypatch.setattr(config, "ARQ_EXPERIENCIAS", tmp_path / "nao-existe.md")
    monkeypatch.setattr(config, "repos_ia", lambda: {"a"})
    pedidos = {}
    texto = TextoIdioma(abertura="palavra " * 60, apontamentos=["é", "b"], exemplo="",
                        fechamento="comente comment compartilhe share", legenda="l",
                        hashtags=["a", "b", "c"], exemplos_usados=["E1"])
    respostas = {
        Preparacao: Preparacao(ideia="i", problema="p", outro_lado="o", aplicacoes=["x"], termos_busca=["cota"]),
        # E7 não existe: precisa ser descartado
        Confirmacao: Confirmacao(avaliacoes=[
            Avaliacao(evidencia="E1", o_que_mostra="", relacao="outro_lado", o_que_foi_feito="espera"),
            Avaliacao(evidencia="E7", o_que_mostra="", relacao="direta", o_que_foi_feito="inventado")]),
        Redacao: Redacao(pt=texto, en=texto, imagem=Imagem(prompt="i", texto_alternativo="t")),
    }

    def falso(prompt, sistema, schema, *a):
        pedidos[schema] = prompt
        return respostas[schema]

    monkeypatch.setattr(gemini, "gerar_json", falso)
    p = gerar.gerar({}, "assunto", "MATERIAL DA AULA", ["nada"], "")
    assert [(e.id, e.repositorio, e.arquivo, e.linha) for e in p.exemplos] == [("E1", "a", "x.py", 2)]
    assert p.avisos == []
    assert "MATERIAL DA AULA" in pedidos[Preparacao] and "MATERIAL DA AULA" not in pedidos[Redacao]
    monkeypatch.setattr(config, "DIR_SAIDAS", tmp_path / "saidas")
    assert json.loads((gerar.salvar(p, "Olá, mundo") / "post.json").read_text())["exemplos"][0]["id"] == "E1"


def test_cache_evita_segunda_chamada(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DIR_CACHE", tmp_path)
    chamadas = []
    monkeypatch.setattr(gemini, "_chamar", lambda *a: chamadas.append(1) or '{"avaliacoes": []}')
    for refazer in (False, False, True):
        gemini.gerar_json("p", "s", Confirmacao, refazer=refazer)
    assert len(chamadas) == 2
