#!/usr/bin/env bash
# Fluxo de verificação único do projeto: o mesmo que o CLAUDE.md, a skill /verificar, o
# template de PR e o hook Stop do Claude Code mandam rodar.
#
# Uso:
#   scripts/verificar.sh            # completo: + html-validate, ESLint, Stylelint e testes a11y
#   scripts/verificar.sh --rapido   # sem Node e sem navegador: lint, tipos, segurança, unitários
set -euo pipefail

cd "$(dirname "$0")/.."
# Ferramentas do .venv (versões do uv.lock), com ou sem ambiente ativo.
export PATH="$PWD/.venv/bin:$PATH"

case "${1:-}" in
  "") rapido=false ;;
  --rapido) rapido=true ;;
  *) echo "uso: $0 [--rapido]" >&2; exit 64 ;;
esac

etapa() { printf '\n==> %s\n' "$1"; }

etapa "1. Ruff (lint e formatação) e djhtml (templates)"
ruff check .
ruff format --check .
djhtml --check templates/ apps/

etapa "2. Mypy (tipos) e Bandit (segurança)"
mypy .
bandit -q -c pyproject.toml -r apps config

etapa "Django: check e migrações pendentes"
python manage.py check
python manage.py makemigrations --check --dry-run

if [[ "$rapido" == true ]]; then
  etapa "Pytest (unitários, sem acessibilidade)"
  pytest -q -m "not a11y" -p no:cacheprovider
else
  etapa "3. html-validate, ESLint e Stylelint"
  npm run -s lint

  etapa "4. Pytest (unitários e acessibilidade com Playwright + Axe)"
  pytest -q -p no:cacheprovider
fi

printf '\nVerificação %sconcluída sem erros.\n' "$([[ "$rapido" == true ]] && echo "rápida " || true)"
