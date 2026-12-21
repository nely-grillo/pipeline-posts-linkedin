"""Linha de comando.

  python -m posts atualizar
  python -m posts buscar "limitar chamadas de um agente"
  python -m posts buscar --modulo 3 --aula 7 --termos "retry,cota"
"""

from __future__ import annotations

import argparse
import logging

from posts import config, curso, repositorios


def _buscar(args) -> None:
    aulas = curso.carregar(config.dir_extracoes())
    if args.aula is not None:
        a = curso.por_aula(aulas, args.modulo, args.aula)
        print(f"Aula {a.numero:02d}: {a.tema}")
        nomes = [c["nome"] for c in a.conceitos] + a.ferramentas
    else:
        achados = curso.por_topico(aulas, args.topico)
        for a, c in achados:
            print(f"Conceito: {c['nome']} (aula {a.numero:02d})")
        if not achados:
            print("Nenhum conceito do curso combina com esse tópico.")
        nomes = [args.topico] + [c["nome"] for _, c in achados]
    termos = curso.termos(nomes + (args.termos.split(",") if args.termos else []))
    print("Termos:", ", ".join(termos), "\n")

    if not (config.DIR_REPOS / repositorios.LISTA).exists():
        raise SystemExit("Rode antes: python -m posts atualizar")
    resultados = repositorios.buscar(config.DIR_REPOS, termos)
    if not resultados:
        print("Nenhum repositório menciona esses termos.")
    for r in resultados:
        print(f"{r.repositorio} (nota {r.nota:.1f}): {', '.join(r.termos)}")
        for e in r.evidencias[: args.max]:
            local = f"{e.arquivo}:{e.linha}" if e.linha else e.arquivo
            print(f"  {local}  [{e.termo}] {e.trecho[:110]}")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    p = argparse.ArgumentParser(prog="posts")
    sub = p.add_subparsers(dest="comando", required=True)
    sub.add_parser("atualizar", help="clona ou atualiza os repositórios públicos")
    b = sub.add_parser("buscar", help="mostra onde um tópico ou aula aparece nos repositórios")
    b.add_argument("topico", nargs="?")
    b.add_argument("--modulo", type=int)
    b.add_argument("--aula", type=int)
    b.add_argument("--termos", help="termos extras, separados por vírgula")
    b.add_argument("--max", type=int, default=5, help="evidências mostradas por repositório")
    args = p.parse_args()

    if args.comando == "atualizar":
        prontos = repositorios.atualizar(config.github_usuario(), config.DIR_REPOS)
        print(f"{len(prontos)} repositórios prontos: {', '.join(prontos)}")
        return
    por_aula = args.modulo is not None and args.aula is not None
    if bool(args.topico) == por_aula or (args.modulo is None) != (args.aula is None):
        b.error("informe um tópico OU --modulo e --aula")
    _buscar(args)


if __name__ == "__main__":
    main()
