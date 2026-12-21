import json

import pytest

from posts import curso


@pytest.fixture
def aulas(tmp_path):
    pasta = tmp_path / "3 - Exemplo"
    pasta.mkdir()
    for n, nome, definicao in [(1, "Limitação de Chamadas em Agentes", "Evita repetições sem fim."),
                               (2, "Autenticação via JWT", "Token assinado.")]:
        e = {"tema_uma_linha": nome, "conceitos": [{"nome": nome, "definicao": definicao}],
             "ferramentas": [{"nome": "Fastify", "para_que_serve": "x"}]}
        (pasta / f"{n:02d}.json").write_text(json.dumps({"hash": "h", "extracao": e}))
    return curso.carregar(tmp_path)


def test_topico_ignora_acento_e_flexao(aulas):
    achados = curso.por_topico(aulas, "limitar chamadas de um agente")
    assert [a.numero for a, _ in achados] == [1]


def test_topico_sem_relacao_nao_retorna_nada(aulas):
    assert curso.por_topico(aulas, "receita de bolo") == []


def test_aula_por_numero_e_modulo_sem_resumo(aulas):
    assert curso.por_aula(aulas, 3, 2).tema == "Autenticação via JWT"
    with pytest.raises(SystemExit, match="ainda não tem resumo"):
        curso.por_aula(aulas, 1, 2)


def test_termos_separa_sigla():
    assert curso.termos(["Model Context Protocol (MCP)"]) == ["model context protocol", "mcp"]
