# Harness Python/Django

Projeto de teste para criação e validação de um *harness* de qualidade em Python/Django com o
Claude Code: um conjunto de regras, linters, testes e pipelines que garantem código tipado,
seguro e acessível conforme a **WCAG 2.2 nível AA**.

> **Chegou agora no time?** Comece pelo [ONBOARDING.md](ONBOARDING.md).

## Stack

- **Python 3.14** (alvo de produção; compatível com 3.12+) e **Django 6.1**
- **Qualidade Python:** Ruff (lint, formatação e regras de segurança), Mypy (`--strict` com
  django-stubs), Bandit
- **Templates:** djhtml (indentação) e html-validate (semântica e WCAG)
- **Front-end:** ESLint e Stylelint (com regras de acessibilidade do
  `@double-great/stylelint-a11y`)
- **Acessibilidade:** Playwright + Axe (pytest) e Pa11y (runners axe e htmlcs)
- **Dependências:** uv, com versões exatas fixadas no `uv.lock`
- **Automação:** pre-commit, GitHub Actions e Claude Code (`.claude/CLAUDE.md`)

## Estrutura

```
.
├── .devcontainer/             # Ambiente pronto para Codespaces e VS Code (Dev Container)
├── .claude/
│   ├── CLAUDE.md              # Regras de arquitetura, Django, segurança e WCAG 2.2 para o Claude
│   ├── settings.json          # Hooks (formatação e verificação) e permissões do Claude Code
│   └── hooks/                 # Scripts chamados pelos hooks
├── .github/
│   ├── workflows/ci.yml       # Pipeline "Quality, Security & WCAG 2.2 Gate"
│   ├── pull_request_template.md  # Checklist de qualidade, segurança e WCAG de cada PR
│   └── dependabot.yml         # Atualizações semanais de dependências
├── .vscode/                   # Extensões recomendadas e formatação/lint ao salvar
├── config/                    # settings, urls, wsgi e asgi
├── apps/                      # Aplicações Django (um app por domínio)
├── templates/                 # Templates globais (base.html e páginas que o estendem)
├── static/css/base.css        # Estilos base: foco visível, skip link, alvos de 24×24 px
├── scripts/verificar.sh       # Fluxo de verificação único (local, pre-PR e hook do Claude)
├── tests/a11y/                # Testes de acessibilidade (Playwright + Axe)
├── .pre-commit-config.yaml    # Verificações locais antes de cada commit
├── .htmlvalidate.json         # Regras do html-validate (aplicadas ao HTML renderizado)
├── .stylelintrc.json          # Regras do Stylelint (standard + a11y)
├── eslint.config.mjs          # Regras do ESLint
├── .pa11yci                   # URLs e padrão (WCAG2AA) do Pa11y
├── pyproject.toml             # Dependências e configuração de Ruff, Mypy, Pytest, Coverage e Bandit
├── uv.lock                    # Versões exatas de todas as dependências Python
├── package.json               # Ferramentas de front-end e acessibilidade
├── ONBOARDING.md              # Guia para quem chega no time
└── manage.py
```

## Primeiros passos

O jeito mais rápido é abrir o projeto num **Codespace** ou no **Dev Container** do VS Code:
o ambiente se instala sozinho. Para instalar na sua máquina:

Pré-requisitos: [uv](https://docs.astral.sh/uv/) (`pip install --user uv`) e Node.js 22+.
O uv baixa o Python 3.14 se ele não estiver instalado.

```bash
uv sync --extra dev --python 3.14  # Cria o .venv com as versões exatas do uv.lock
source .venv/bin/activate          # No Windows: .venv\Scripts\activate

npm install                        # Ferramentas de front-end e Pa11y
python -m playwright install chromium
pre-commit install                 # Ativa as verificações antes de cada commit

python manage.py migrate
python manage.py runserver         # http://localhost:8000
```

No Linux (incluindo Codespaces), o Chromium pode precisar de bibliotecas do sistema:

```bash
sudo playwright install-deps chromium
sudo apt-get install -y libgtk-3-0t64   # exigida pelo Chromium do Pa11y
```

No Windows, ajuste `python.defaultInterpreterPath` em `.vscode/settings.json` para
`${workspaceFolder}\.venv\Scripts\python.exe`.

## Dependências e versões

- **Adicionar ou remover um pacote:** `uv add <pacote>` (ou `uv add --optional dev <pacote>`
  para ferramenta de desenvolvimento) e `uv remove <pacote>`. Os dois atualizam o
  `pyproject.toml` e o `uv.lock`; faça commit dos dois juntos.
- **Atualizar as versões:** `uv lock --upgrade` (tudo) ou `uv lock --upgrade-package django`
  (um pacote), depois `uv sync --extra dev`.
- **Versão do Python:** o alvo de produção é o 3.14, mas o `pyproject.toml` aceita 3.12+
  enquanto a versão do servidor não for definida. O CI testa as duas. Quando o servidor for
  definido, ajuste `requires-python` e a matriz do CI.

## Variáveis de ambiente

| Variável | Padrão | Uso |
|---|---|---|
| `DJANGO_SECRET_KEY` | chave insegura de desenvolvimento | **Obrigatória em produção** |
| `DJANGO_DEBUG` | `true` | Use `false` em produção; ativa as configurações de segurança |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1` | Hosts aceitos, separados por vírgula |
| `DJANGO_HSTS_SECONDS` | `3600` | Duração do HSTS; aumente para `31536000` (1 ano) após validar o HTTPS |
| `DJANGO_BEHIND_PROXY` | `false` | Use `true` atrás de proxy reverso que termina o TLS |

Com `DJANGO_DEBUG=false`, o projeto ativa redirecionamento para HTTPS, cookies seguros e HSTS
(com subdomínios). O HSTS *preload* não é ativado, porque é praticamente irreversível e cabe a
quem administra o domínio.

## Comandos

| Comando | O que faz |
|---|---|
| `ruff check . && ruff format .` | Lint e formatação do Python |
| `djhtml templates/ apps/` | Indentação dos templates Django |
| `mypy .` | Checagem de tipos (`strict`) |
| `bandit -c pyproject.toml -r apps config` | Análise de segurança |
| `pytest -m "not a11y"` | Testes unitários |
| `pytest -m a11y` | Testes de acessibilidade (Playwright + Axe) |
| `npm run lint` | ESLint e Stylelint |
| `npm run a11y` | Pa11y (requer `runserver` em `:8000`) |
| `pre-commit run --all-files` | Todas as verificações do pre-commit |
| `scripts/verificar.sh` | Fluxo de verificação completo (`--rapido`: sem Node e sem navegador) |

Antes de concluir uma tarefa ou abrir um PR, rode o fluxo de verificação:

```bash
scripts/verificar.sh
```

Ele roda Ruff, djhtml, Mypy, Bandit, `manage.py check`, migrações pendentes, ESLint, Stylelint
e todo o `pytest`, nesta ordem, e para no primeiro erro.

## Acessibilidade (WCAG 2.2 AA)

A acessibilidade é verificada em quatro camadas:

1. **No editor:** extensões do html-validate, Stylelint e axe Linter (`.vscode/`).
2. **No commit:** html-validate (sobre o HTML renderizado), Stylelint e ESLint pelo pre-commit.
3. **Nos testes:** `tests/a11y/test_paginas.py` abre cada página com Playwright, confirma que a
   resposta não é um erro HTTP, roda o Axe com as tags `wcag2a`, `wcag2aa`, `wcag21a`,
   `wcag21aa` e `wcag22aa`, e verifica `lang`, `<main>`, `<h1>`, `<title>` e o link
   "Pular para o conteúdo" (incluindo o foco visível). O mesmo arquivo renderiza cada página
   com o cliente de testes do Django e passa o HTML ao html-validate.
4. **No CI:** tudo isso mais o Pa11y no servidor rodando.

As regras que todo template deve seguir estão em `.claude/CLAUDE.md`. Toda página estende
`templates/base.html`, que já traz o skip link, os landmarks e o rodapé com ajuda e contato
em posição fixa (3.2.6). Ao criar uma página nova, adicione o caminho em `PAGINAS` de `tests/a11y/test_paginas.py` e em `urls` do `.pa11yci`.

## Integração contínua

O workflow `.github/workflows/ci.yml` roda em push e pull request para `main` e `develop`, em
três jobs, todos instalando as dependências do `uv.lock` (`uv sync --locked`):

1. **Lint, tipos e segurança:** Ruff, djhtml, Mypy, Bandit, migrações pendentes e
   `manage.py check --deploy --fail-level WARNING`.
2. **Testes (pytest):** testes unitários com cobertura, no Python 3.12 e no 3.14.
3. **Acessibilidade (WCAG 2.2):** Playwright + Axe, html-validate (HTML renderizado), ESLint,
   Stylelint e Pa11y.

Os jobs 2 e 3 rodam em paralelo, depois que o job 1 passa.

## Claude Code

Além do `.claude/CLAUDE.md`, o `.claude/settings.json` configura, para todo o time:

- **Hook `PostToolUse`:** a cada arquivo que o Claude edita, roda `ruff format` e a ordenação de
  imports (`.py`) ou o `djhtml` (templates).
- **Hook `Stop`:** antes de o Claude encerrar a resposta, roda `scripts/verificar.sh --rapido` se
  houver mudança em código, templates ou dependências. Se falhar, o erro volta para o Claude
  corrigir; se falhar de novo, a pessoa recebe um aviso. Uma árvore já aprovada não é verificada
  de novo.
- **Permissões:** libera os comandos do fluxo de verificação e bloqueia `pip install` (use
  `uv add`) e a leitura de arquivos `.env`.

Os hooks usam `jq` (já instalado no Dev Container). Para ajustes pessoais, use
`.claude/settings.local.json`, que fica fora do git. Para revisar ou desligar os hooks, use
`/hooks` no Claude Code.

## Novo app

```bash
python manage.py startapp <nome> apps/<nome>
```

Em `apps/<nome>/apps.py`, use `name = "apps.<nome>"` e registre o app em `INSTALLED_APPS`.
Coloque a regra de negócio em `services.py` e mantenha as views finas.
