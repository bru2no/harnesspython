#!/usr/bin/env bash
# Hook Stop: antes de o Claude encerrar a resposta, roda as verificações rápidas do fluxo
# (passos 1, 2 e os testes unitários). Se algo falhar, a resposta não termina e o Claude
# recebe a saída para corrigir. Os testes a11y (Playwright) e o npm run lint ficam no
# /verificar e no CI, por serem mais lentos.
set -uo pipefail

entrada=$(cat)
# Evita laço infinito: se já bloqueamos uma vez nesta parada, deixa encerrar.
[[ $(jq -r '.stop_hook_active // false' <<<"$entrada") == "true" ]] && exit 0

raiz="${CLAUDE_PROJECT_DIR:-$(pwd)}"
cd "$raiz" || exit 0

# Só verifica se há mudanças em código, templates ou configuração de ferramentas.
git status --porcelain --untracked-files=all \
  | grep -qE '\.(py|html|css|js|mjs|toml)$' || exit 0

bin="$raiz/.venv/bin"
saida=""
falhou=0
rodar() {
  local out
  if ! out=$("$@" 2>&1); then
    saida+=$'\n\n'"\$ ${*#"$bin/"}"$'\n'"$(tail -n 40 <<<"$out")"
    falhou=1
  fi
}

rodar "$bin/ruff" check --output-format=concise .
rodar "$bin/ruff" format --check .
rodar "$bin/djhtml" --check templates/ apps/
rodar "$bin/mypy" .
rodar "$bin/bandit" -q -c pyproject.toml -r apps config
rodar "$bin/pytest" -q -x -m "not a11y" -p no:cacheprovider

if (( falhou )); then
  echo "O fluxo de verificação falhou; corrija antes de concluir:$saida" >&2
  exit 2
fi
exit 0
