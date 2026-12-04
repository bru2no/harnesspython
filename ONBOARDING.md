# Onboarding: harness Django + WCAG 2.2

Bem-vindo. Este repositório é o **harness** do time: a estrutura padrão para projetos Django,
com regras, linters, testes e CI que garantem código tipado, seguro e acessível
(**WCAG 2.2 nível AA**). Este guia leva você do zero ao primeiro PR.

## 1. Preparar o ambiente

**Opção A — Codespaces ou Dev Container (recomendado).** No GitHub, clique em
**Code → Codespaces → Create codespace**. Ou abra o repositório no VS Code com a extensão
*Dev Containers* e escolha **Reopen in Container**. O script `.devcontainer/post-create.sh`
instala tudo sozinho: uv, Python 3.14, dependências do `uv.lock`, Node, Chromium e o
pre-commit. Espere a mensagem "Ambiente pronto".

**Opção B — máquina local.** Pré-requisitos: Node.js 22+ e uv (`pip install --user uv==0.13.12`, a versão de `required-version` no `pyproject.toml`).

```bash
uv sync --extra dev --python 3.14
source .venv/bin/activate          # No Windows: .venv\Scripts\activate
npm install
python -m playwright install chromium
pre-commit install
python manage.py migrate
```

No Linux, o Chromium pode precisar de `sudo playwright install-deps chromium` e
`sudo apt-get install -y libgtk-3-0t64`. Veja o README para mais detalhes.

**Confirme que está tudo certo:**

```bash
source .venv/bin/activate
pytest                             # deve mostrar todos os testes passando
python manage.py runserver         # abra http://localhost:8000
```

## 2. Entender as regras

Leia nesta ordem:

1. **`.claude/CLAUDE.md`** — as regras do projeto: arquitetura (`config/`, `apps/`,
   `services.py`), Django, segurança e o checklist de acessibilidade. O Claude Code carrega
   esse arquivo automaticamente, então ele segue as mesmas regras que você.
2. **`README.md`** — comandos, variáveis de ambiente, dependências e CI.
3. **`.github/pull_request_template.md`** — o checklist que todo PR preenche.

As três regras mais cobradas na revisão:

- **Acessibilidade não é opcional:** um `<h1>` por página, `<label>` em todo campo, foco
  visível, contraste mínimo e alvos de 24×24 px. Página nova entra em `PAGINAS`
  (`tests/a11y/test_paginas.py`) e no `.pa11yci`.
- **Segurança:** segredos só em variável de ambiente; nada de `|safe` com conteúdo de usuário
  sem `nh3`; nada de SQL com f-string.
- **Dependências:** só com `uv add` / `uv remove` (Python) e `npm install -D` (front-end),
  sempre com o arquivo de lock no mesmo commit.

## 3. Fluxo de trabalho

1. Atualize a `main` e crie uma branch: `git checkout main && git pull && git checkout -b feature/<nome>`.
2. Faça a mudança. Para um domínio novo: `python manage.py startapp <nome> apps/<nome>`.
3. Rode o fluxo de verificação antes de abrir o PR:
   ```bash
   ruff check . && ruff format --check . && djhtml --check templates/ apps/
   mypy . && bandit -q -c pyproject.toml -r apps config
   npm run lint
   pytest
   ```
4. Faça o commit. O pre-commit roda as verificações e **barra o commit** se algo falhar.
5. Envie a branch e abra o PR para a `main`, preenchendo o checklist.
6. O CI ("Quality, Security & WCAG 2.2 Gate") roda lint, testes no Python 3.12 e 3.14, e
   acessibilidade. O PR só entra com o CI verde e uma revisão aprovada.

## 4. Usando o Claude Code neste projeto

O `.claude/` é versionado e vale para o time inteiro:

- **Hooks:** cada arquivo que o Claude edita é formatado e validado na hora (ruff, djhtml,
  html-validate, Stylelint, ESLint). Antes de encerrar uma resposta, ele roda lint, tipos,
  bandit e os testes unitários, e não encerra se algo falhar. Na primeira vez, o Claude Code
  pede para você aprovar as configurações do projeto.
- **Skills:** `/verificar` (fluxo completo, incluindo acessibilidade), `/nova-pagina` e
  `/novo-app`.
- **Subagente `revisor-a11y`:** peça "use o revisor-a11y no diff atual" ao mexer em
  templates, CSS ou JS.
- **Permissões:** os comandos de verificação já estão liberados; ler o `.env` e usar
  `pip install` estão bloqueados.

- Peça tarefas em linguagem natural, como "crie o app de transparência com uma página
  inicial acessível". O Claude segue o `CLAUDE.md`, inclusive o fluxo de verificação.
- Peça revisões: "revise este template contra a WCAG 2.2 AA" ou `/code-review`.
- Antes de aceitar uma mudança, confira que o Claude rodou o fluxo de verificação e que os
  testes passaram.
- Encontrou uma regra que falta ou está errada? Proponha a mudança no `CLAUDE.md` por PR,
  para valer para o time inteiro.

## 5. Começar um projeto novo a partir do harness

Este repositório é um **template**. No GitHub, clique em **Use this template → Create a new
repository**. O projeto novo nasce com toda a estrutura. Depois, ajuste o `name` no
`pyproject.toml` e no `package.json`, e o nome do sistema em `NOME_SISTEMA`
(`config/settings.py`, ou a variável `DJANGO_NOME_SISTEMA`).

## 6. Atualizações automáticas

O Dependabot abre PRs semanais (às segundas) com atualizações de dependências Python, npm e
GitHub Actions. Revise e faça o merge quando o CI estiver verde.

## Dúvidas

Abra uma issue no repositório ou fale com quem mantém o harness.
