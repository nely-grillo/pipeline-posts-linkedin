import json
import subprocess

from posts import repositorios as rp


TODOS = {"a", "b", "c", "vazio"}


def _repo(raiz, nome, arquivos, commit="inicial", publico=True):
    pasta = raiz / nome
    lista = raiz / rp.LISTA
    nomes = json.loads(lista.read_text()) if lista.exists() else []
    lista.write_text(json.dumps(nomes + [nome] * publico))
    pasta.mkdir(parents=True)
    git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false"]
    subprocess.run(["git", "init", "-q"], cwd=pasta, check=True)
    for arq, texto in arquivos.items():
        (pasta / arq).write_text(texto)
    if arquivos:
        subprocess.run([*git, "add", "."], cwd=pasta, check=True)
        subprocess.run([*git, "commit", "-qm", commit], cwd=pasta, check=True)
    return pasta


def test_acha_variacoes_e_informa_a_linha(tmp_path):
    _repo(tmp_path, "a", {"api.py": "import x\nrate_limiting = 5\n"})
    [r] = rp.buscar(tmp_path, ["Rate Limiting"], TODOS)
    assert (r.evidencias[0].arquivo, r.evidencias[0].linha) == ("api.py", 2)


def test_so_palavra_inteira(tmp_path):
    _repo(tmp_path, "a", {"x.py": "mcpherson = 1\n"})
    assert rp.buscar(tmp_path, ["mcp"], TODOS) == []


def test_ignora_nao_versionado_e_citacao_de_aula(tmp_path):
    pasta = _repo(tmp_path, "a", {"README.md": 'Aula 01, ~min 3 (19:51): "function calling é..."\n'})
    (pasta / ".env").write_text("function calling")
    (pasta / "solto.py").write_text("function calling")
    assert rp.buscar(tmp_path, ["function calling"], TODOS) == []


def test_busca_em_commits_e_aceita_repo_vazio(tmp_path):
    _repo(tmp_path, "a", {"x.py": "1\n"}, commit="Salva quando a cota acaba")
    _repo(tmp_path, "vazio", {})
    [r] = rp.buscar(tmp_path, ["cota"], TODOS)
    assert r.evidencias[0].arquivo.startswith("commit ")


def test_termo_raro_pesa_mais(tmp_path):
    _repo(tmp_path, "a", {"x.py": "agente\n"})
    _repo(tmp_path, "b", {"x.py": "agente\n"})
    _repo(tmp_path, "c", {"x.py": "embedding\n"})
    assert rp.buscar(tmp_path, ["agente", "embedding"], TODOS)[0].repositorio == "c"


def test_varias_palavras_em_qualquer_ordem_mas_todas_na_linha(tmp_path):
    _repo(tmp_path, "a", {"x.py": "# limite de chamadas por minuto\n"})
    _repo(tmp_path, "b", {"x.py": "chamadas = 1\nlimite = 2\n"})
    assert [r.repositorio for r in rp.buscar(tmp_path, ["limitar chamadas"], TODOS)] == ["a"]


def test_repo_que_deixou_de_ser_publico_nao_e_usado(tmp_path):
    _repo(tmp_path, "a", {"x.py": "agente\n"}, publico=False)
    assert rp.buscar(tmp_path, ["agente"], TODOS) == []


def test_numero_e_sigla_nao_casam_com_prefixo(tmp_path):
    _repo(tmp_path, "a", {"x.css": "context: 700px\n"})
    assert rp.buscar(tmp_path, ["Context 7"], TODOS) == []


def test_repo_publico_fora_da_lista_de_ia_nao_e_usado(tmp_path):
    _repo(tmp_path, "a", {"x.py": "token\n"})
    _repo(tmp_path, "cardapio", {"x.py": "token\n"})
    assert [r.repositorio for r in rp.buscar(tmp_path, ["token"], TODOS)] == ["a"]
