# Pipeline de posts para LinkedIn

Transforma um tópico ou uma aula do curso de Engenharia de IA em um post curto, em linguagem simples, com exemplos reais dos meus repositórios públicos.

## Status
- [x] Etapa 1: localizar a aula ou o tópico e buscar exemplos nos repositórios (sem IA)
- [x] Etapa 2: escrever post, legenda e prompt de imagem (Gemini)
- [ ] Etapa 3: gerar a imagem (Cloudflare Workers AI)
- [ ] Etapa 4: avaliar com 5 entradas

## Como rodar
```bash
python3.14 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env   # preencha a conta do GitHub, a pasta do tutor e a chave do Gemini
.venv/bin/pytest
```

```bash
export PYTHONPATH=src
.venv/bin/python -m posts atualizar
.venv/bin/python -m posts buscar "function calling"
.venv/bin/python -m posts buscar --modulo 3 --aula 19 --termos "retry,cota,429"
.venv/bin/python -m posts gerar --modulo 3 --aula 19
.venv/bin/python -m posts gerar "rate limiting" --nota "uma experiência sua"
```

O resultado fica em `saidas/<data>-<assunto>/` (`post.json` e `post.md`). `--refazer` pede outra versão do texto. O tom é definido em `estilo.md`. Experiências próprias podem ficar em `experiencias.md`, um parágrafo para cada.

## Como funciona
1. Lê os resumos gerados pelo [tutor do curso](https://github.com/nely-grillo/tutor-curso-ingenharia-ia), sem alterá-los.
2. **Preparar (Gemini):** transforma o assunto em um problema do dia a dia e em termos de busca.
3. Procura os termos nos arquivos versionados e commits dos repositórios públicos listados em `repositorios_ia.txt` (só projetos de IA).
4. **Confirmar (Gemini):** avalia cada trecho e descarta coincidências. Repositório e arquivo vêm do código, não do modelo.
5. **Escrever (Gemini):** recebe só os passos 2 e 4; o resumo do curso não é enviado aqui.
6. Valida sem IA: tamanho, convite, acentos, jargão, números sem origem e trechos iguais aos do resumo. Se houver problema, pede uma única correção.

As respostas do Gemini ficam em cache: se a cota acabar, a próxima execução continua de onde parou.

## Limitações
- Só funciona com módulos já resumidos pelo tutor.
- O modelo pode errar ao interpretar um trecho: confira a seção "De onde vieram os exemplos" antes de publicar.
- A checagem de cópia compara com o resumo da aula, não com a transcrição completa.

Resumos do curso, cópias dos repositórios e posts gerados ficam fora do git.
