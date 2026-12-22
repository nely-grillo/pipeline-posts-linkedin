"""Linha de comando.

  python -m posts atualizar
  python -m posts buscar "limitar chamadas de um agente"
  python -m posts buscar --modulo 3 --aula 7 --termos "retry,cota"
  python -m posts gerar --modulo 3 --aula 19 --nota "usei isso quando..."
"""

from __future__ import annotations

import argparse
import logging

from posts import config, curso, gerar, repositorios


def _localizar(args) -> tuple[str, list[dict], list[str], list[curso.Aula]]:
    """Assunto, conceitos, nomes para busca e aulas de origem."""
    aulas = curso.carregar(config.dir_extracoes())
    if args.aula is not None:
        a = curso.por_aula(aulas, args.modulo, args.aula)
        return a.tema, a.conceitos, [c["nome"] for c in a.conceitos] + a.ferramentas, [a]
    achados = curso.por_topico(aulas, args.topico)
    if not achados:
        print("Nenhum conceito do curso combina com esse tópico.")
    return (args.topico, [c for _, c in achados], [args.topico] + [c["nome"] for _, c in achados],
            [a for a, _ in achados])


def _exigir_repos() -> None:
    if not (config.DIR_REPOS / repositorios.LISTA).exists():
        raise SystemExit("Rode antes: python -m posts atualizar")


def _buscar(args) -> None:
    assunto, conceitos, nomes, _ = _localizar(args)
    print(f"Assunto: {assunto}\nConceitos: {', '.join(c['nome'] for c in conceitos) or '-'}")
    termos = curso.termos(nomes + (args.termos.split(",") if args.termos else []))
    print("Termos:", ", ".join(termos), "\n")
    resultados = repositorios.buscar(config.DIR_REPOS, termos, config.repos_ia())
    if not resultados:
        print("Nenhum repositório menciona esses termos.")
    for r in resultados:
        print(f"{r.repositorio} (nota {r.nota:.1f}): {', '.join(r.termos)}")
        for e in r.evidencias[: args.max]:
            local = f"{e.arquivo}:{e.linha}" if e.linha else e.arquivo
            print(f"  {local}  [{e.termo}] {e.trecho[:110]}")


def _gerar(args) -> None:
    assunto, conceitos, nomes, origem = _localizar(args)
    entrada = {"tipo": "aula" if args.aula is not None else "topico", "modulo": args.modulo,
               "aula": args.aula, "topico": args.topico}
    material = "\n".join(f"- {c['nome']}: {c['por_que_importa']}" for c in conceitos) or "(sem material)"
    post = gerar.gerar(entrada, assunto, material, nomes, "\n".join(a.texto for a in origem),
                       args.nota, args.refazer)
    pasta = gerar.salvar(post, args.topico or f"modulo {args.modulo} aula {args.aula:02d}")
    print(f"\n{gerar.markdown(post)}\nSalvo em {pasta}")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    p = argparse.ArgumentParser(prog="posts")
    sub = p.add_subparsers(dest="comando", required=True)
    sub.add_parser("atualizar", help="clona ou atualiza os repositórios públicos")
    b = sub.add_parser("buscar", help="mostra onde um tópico ou aula aparece nos repositórios")
    g = sub.add_parser("gerar", help="escreve o post, a legenda e o prompt de imagem")
    for x in (b, g):
        x.add_argument("topico", nargs="?")
        x.add_argument("--modulo", type=int)
        x.add_argument("--aula", type=int)
    g.add_argument("--nota", help="experiência sua para usar no post")
    g.add_argument("--refazer", action="store_true", help="pede outra versão do texto (gasta cota)")
    b.add_argument("--termos", help="termos extras, separados por vírgula")
    b.add_argument("--max", type=int, default=5, help="evidências mostradas por repositório")
    args = p.parse_args()

    if args.comando == "atualizar":
        prontos = repositorios.atualizar(config.github_usuario(), config.DIR_REPOS)
        print(f"{len(prontos)} repositórios prontos: {', '.join(prontos)}")
        fora = sorted(set(prontos) - config.repos_ia())
        print(f"Fora da lista de projetos de IA ({config.ARQ_REPOS_IA.name}): {', '.join(fora) or 'nenhum'}")
        return
    por_aula = args.modulo is not None and args.aula is not None
    if bool(args.topico) == por_aula or (args.modulo is None) != (args.aula is None):
        p.error("informe um tópico OU --modulo e --aula")
    _exigir_repos()
    (_gerar if args.comando == "gerar" else _buscar)(args)


if __name__ == "__main__":
    main()
