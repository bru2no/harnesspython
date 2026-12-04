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
│   ├── settings.json          # Permissões e hooks do Claude Code (compartilhados pelo time)
│   ├── hooks/                 # Formata/valida cada arquivo editado; verifica antes de encerrar
│   ├── skills/                # /verificar, /nova-pagina, /novo-app
│   └── agents/revisor-a11y.md # Subagente revisor de acessibilidade
├── .github/
│   ├── workflows/ci.yml       # Pipeline "Quality, Security & WCAG 2.2 Gate"
│   ├── pull_request_template.md  # Checklist de qualidade, segurança e WCAG de cada PR
│   └── dependabot.yml         # Atualizações semanais de dependências
├── .vscode/                   # Extensões recomendadas e formatação/lint ao salvar
├── config/                    # settings, urls, wsgi e asgi
├── apps/                      # Aplicações Django (um app por domínio)
│   └── core/                  # Navegação ({% link_menu %}) e contexto global ({{ nome_sistema }})
├── templates/
│   ├── base.html              # Base de toda página: skip link, landmarks, ajuda/contato
│   └── django/forms/          # Renderer de formulários acessível (erros e obrigatórios)
├── static/css/base.css        # Foco visível, skip link, alvos >= 24 px, movimento reduzido
├── scripts/verificar.sh       # Fluxo de verificação único (completo ou --rapido)
├── tests/a11y/                # Testes de acessibilidade (Playwright + Axe)
├── .pre-commit-config.yaml    # Verificações locais antes de cada commit
├── .htmlvalidate.json         # Regras do html-validate (recommended + a11y)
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

Pré-requisitos: [uv](https://docs.astral.sh/uv/) (`pip install --user uv==0.13.12`, a versão de `required-version` no `pyproject.toml`) e Node.js 22+.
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
- **Versão do uv:** fixada em `[tool.uv] required-version` no `pyproject.toml`, que o
  devcontainer e o CI leem; o uv se recusa a rodar em outra versão. Para atualizar, mude o
  valor e rode `pip install --user uv==<versão>`.
- **Ferramentas do pre-commit:** ruff, djhtml, bandit e mypy rodam pelo `uv run`, com as
  versões do `uv.lock`; só os hooks genéricos de `pre-commit-hooks` têm `rev` próprio.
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
| `npm run lint` | html-validate, ESLint e Stylelint |
| `npm run a11y` | Pa11y (requer `runserver` em `:8000`) |
| `pre-commit run --all-files` | Todas as verificações do pre-commit |
| `scripts/verificar.sh [--rapido]` | Fluxo de verificação completo (ou rápido) |

Antes de concluir uma tarefa, rode o fluxo de verificação. É um script só, o mesmo que o
`CLAUDE.md`, a skill `/verificar`, o template de PR e o hook Stop do Claude Code usam:

```bash
scripts/verificar.sh            # completo (o CI roda o mesmo, mais Pa11y e check --deploy)
scripts/verificar.sh --rapido   # sem Node e sem navegador: lint, tipos, segurança e unitários
```

Ele usa as ferramentas do `.venv`, com ou sem ambiente ativo, e para no primeiro erro.

## Acessibilidade (WCAG 2.2 AA)

A acessibilidade é verificada em quatro camadas:

1. **No editor:** extensões do html-validate, Stylelint e axe Linter (`.vscode/`). Com o
   Claude Code, o hook `.claude/hooks/pos-edicao.sh` valida cada arquivo que ele edita.
2. **No commit:** html-validate, Stylelint e ESLint pelo pre-commit.
3. **Nos testes** (`tests/a11y/`, marcador `a11y`), para cada página de `PAGINAS`:
   - Axe com as tags `wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa` e `wcag22aa`, depois de
     confirmar que a resposta não é um erro HTTP;
   - `lang`, um `<main>`, um `<h1>`, títulos sem saltos e `<title>` único entre as páginas;
   - skip link como primeiro Tab, visível, com foco de 2px ou mais e levando ao `<main>`;
   - Tab alcançando todos os elementos focáveis, sem armadilha de foco;
   - html-validate no HTML **renderizado** (pega o que a análise estática dos templates não
     enxerga).

   `test_formularios.py` valida o renderer de formulários com Axe: `aria-invalid`, descrição
   acessível (ajuda + erro), `role="alert"` e obrigatórios indicados em texto.
4. **No CI:** tudo isso mais o Pa11y no servidor rodando. O runner `htmlcs` do Pa11y cobre
   até a WCAG 2.1 AA; os critérios novos da 2.2 vêm do runner `axe`.

As regras que todo template deve seguir estão em `.claude/CLAUDE.md`. Toda página estende
`templates/base.html`. Ao criar uma página nova, adicione o caminho em `PAGINAS` de
`tests/a11y/test_paginas.py` e em `urls` do `.pa11yci`; `tests/test_paginas_registradas.py`
falha se uma rota ficar de fora ou se as duas listas divergirem.

Os fragmentos de `templates/django/forms/` ficam fora do html-validate estático
(`.htmlvalidateignore`), porque usam tags de template dentro de tags HTML; eles são validados
renderizados, no pytest.

## Integração contínua

O workflow `.github/workflows/ci.yml` roda em push e pull request para `main`, em quatro
jobs, todos instalando as dependências dos locks (`uv sync --locked` e `npm ci`):

1. **Lint, tipos e segurança:** `pre-commit run --all-files`, com os mesmos hooks do commit
   local em todos os arquivos (Ruff, djhtml, Bandit, Mypy, `manage.py check`, migrações
   pendentes, html-validate, Stylelint, ESLint e `detect-private-key`), e
   `manage.py check --deploy --fail-level WARNING`.
2. **Vulnerabilidades em dependências:** `pip-audit` nas versões do `uv.lock` e
   `npm audit --audit-level=high`.
3. **Testes (pytest):** testes unitários no Python 3.12 e no 3.14, com piso de cobertura
   (`fail_under` em `[tool.coverage.report]` no `pyproject.toml`).
4. **Acessibilidade (WCAG 2.2):** Playwright + Axe, html-validate, ESLint, Stylelint e Pa11y.
   Se um teste falhar, o trace e o screenshot ficam no artefato `playwright-falhas` da
   execução (abra o trace com `npx playwright show-trace trace.zip`).

Os jobs 1 e 2 rodam em paralelo; os jobs 3 e 4, depois que o job 1 passa.

### Proteção da `main` e revisão obrigatória

O `.github/CODEOWNERS` marca os arquivos que executam código na máquina de quem trabalha no
repositório (hooks do Claude Code, pre-commit, `scripts/`, devcontainer) ou que decidem o
que é verificado (CI, configuração das ferramentas, locks, settings de segurança). Para que
isso valha, configure em **Settings → Rules → Rulesets** uma regra para a `main` com:

- *Require a pull request before merging*, com *Require review from Code Owners*;
- *Require status checks to pass*, com os quatro jobs acima;
- *Block force pushes*.

O GitHub não deixa o autor aprovar o próprio PR: antes de exigir a revisão dos donos, tenha
pelo menos um segundo revisor (ou um time) no `CODEOWNERS`.

Em **Settings → Advanced Security**, ative também *Secret scanning* e *Push protection*,
que bloqueiam o push de credenciais conhecidas (gratuito em repositórios públicos).

## Novo app

```bash
python manage.py startapp <nome> apps/<nome>
```

Em `apps/<nome>/apps.py`, use `name = "apps.<nome>"` e registre o app em `INSTALLED_APPS`.
Coloque a regra de negócio em `services.py` e mantenha as views finas. No Claude Code, a skill
`/novo-app` faz esses passos, e `/nova-pagina` cria uma página já registrada nos testes.
