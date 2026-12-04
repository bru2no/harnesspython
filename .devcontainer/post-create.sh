#!/usr/bin/env bash
# Prepara o ambiente do harness depois que o container é criado.
set -euo pipefail

echo "==> uv (versão de [tool.uv] required-version no pyproject.toml)"
versao_uv=$(python3 -c 'import tomllib; print(tomllib.load(open("pyproject.toml", "rb"))["tool"]["uv"]["required-version"])')
pip install --user --quiet "uv${versao_uv}"
export PATH="$HOME/.local/bin:$PATH"

echo "==> Dependências Python (uv.lock)"
uv sync --locked --extra dev --python 3.14

echo "==> Dependências front-end (package-lock.json)"
npm ci

echo "==> Chromium do Playwright e bibliotecas do sistema"
.venv/bin/python -m playwright install --with-deps chromium
# Exigida pelo Chromium do Pa11y (puppeteer), que o Playwright não instala.
sudo apt-get install -y -qq libgtk-3-0t64 >/dev/null

echo "==> jq (usado pelos hooks do Claude Code em .claude/hooks)"
command -v jq >/dev/null || sudo apt-get install -y -qq jq >/dev/null

echo "==> Hooks do pre-commit"
.venv/bin/pre-commit install

echo "==> Variáveis de ambiente de desenvolvimento (.env)"
[[ -f .env ]] || cp .env.example .env

echo "==> Banco de desenvolvimento"
.venv/bin/python manage.py migrate --noinput

echo "Ambiente pronto. Rode: source .venv/bin/activate && python manage.py runserver"
