#!/usr/bin/env bash
# Fluxo de verificação único do projeto. É o mesmo que o CLAUDE.md, o ONBOARDING, o template
# de PR e o hook Stop do Claude Code mandam rodar.
#
# Uso:
#   scripts/verificar.sh            # completo: inclui ESLint, Stylelint e testes de acessibilidade
#   scripts/verificar.sh --rapido   # sem Node e sem navegador: lint, tipos, segurança e unitários
set -euo pipefail

cd "$(dirname "$0")/.."

if [[ -z "${VIRTUAL_ENV:-}" && -f .venv/bin/activate ]]; then
  # shellcheck disable=SC1091
  source .venv/bin/activate
fi

rapido=false
if [[ "${1:-}" == "--rapido" ]]; then
  rapido=true
fi

etapa() {
  printf '\n==> %s\n' "$1"
}

etapa "Ruff (lint e formatação) e djhtml (templates)"
ruff check .
ruff format --check .
djhtml --check templates/ apps/

etapa "Mypy (tipos)"
mypy .

etapa "Bandit (segurança)"
bandit -q -c pyproject.toml -r apps config

etapa "Django check e migrações pendentes"
python manage.py check
python manage.py makemigrations --check --dry-run

if [[ "$rapido" == true ]]; then
  etapa "Pytest (unitários, sem acessibilidade)"
  pytest -q -m "not a11y"
else
  etapa "ESLint e Stylelint"
  npm run -s lint

  etapa "Pytest (unitários, html-validate e acessibilidade com Playwright + Axe)"
  pytest -q
fi

printf '\nVerificação concluída sem erros.\n'
