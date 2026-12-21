# Pipeline de posts para LinkedIn

Transforma um tópico ou uma aula do curso de Engenharia de IA em um post curto, em linguagem simples, com exemplos reais dos meus repositórios públicos.

## Status
- [x] Etapa 1: localizar a aula ou o tópico e buscar exemplos nos repositórios (sem IA)
- [ ] Etapa 2: escrever post, legenda e prompt de imagem (Gemini)
- [ ] Etapa 3: gerar a imagem (Cloudflare Workers AI)
- [ ] Etapa 4: avaliar com 5 entradas

## Como rodar
```bash
python3.14 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env   # preencha a conta do GitHub e a pasta do tutor
.venv/bin/pytest
```

```bash
export PYTHONPATH=src
.venv/bin/python -m posts atualizar
.venv/bin/python -m posts buscar "function calling"
.venv/bin/python -m posts buscar --modulo 3 --aula 19 --termos "retry,cota,429"
```

## Como funciona
1. Lê os resumos gerados pelo [tutor do curso](https://github.com/nely-grillo/tutor-curso-ingenharia-ia), sem alterá-los.
2. Clona os repositórios públicos da conta e procura os termos em arquivos versionados e commits.
3. Ordena os repositórios; termos raros pesam mais.

## Limitações
- Só funciona com módulos já resumidos pelo tutor.
- A busca é por palavras: indica candidatos, e pode trazer coincidências ou perder sinônimos. A etapa 2 vai tratar disso.

Resumos do curso, cópias dos repositórios e posts gerados ficam fora do git.
