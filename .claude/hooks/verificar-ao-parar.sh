#!/usr/bin/env bash
# Hook Stop: antes de o Claude encerrar a resposta, roda `scripts/verificar.sh --rapido` se
# houver mudança em código, templates ou dependências. Os testes a11y (Playwright) e o
# npm run lint ficam no fluxo completo (/verificar) e no CI, por serem mais lentos.
#
# - Falhou: devolve o erro ao Claude (exit 2), que continua e corrige.
# - Falhou de novo depois da tentativa de correção: avisa a pessoa (systemMessage) e deixa
#   encerrar, para não entrar em laço.
# - Passou: guarda o estado do diff em cache; a mesma árvore não é verificada de novo.
set -uo pipefail

raiz="${CLAUDE_PROJECT_DIR:-$(pwd)}"
cd "$raiz" || exit 0

entrada=$(cat)
ja_tentou=$(jq -r '.stop_hook_active // false' <<<"$entrada")

relevantes=('*.py' '*.html' '*.css' '*.js' '*.mjs' '*.toml' 'uv.lock' 'package*.json')
[[ -n $(git status --porcelain --untracked-files=all -- "${relevantes[@]}" 2>/dev/null) ]] \
  || exit 0

estado=$(
  {
    git diff HEAD -- "${relevantes[@]}"
    git ls-files -o --exclude-standard -z -- "${relevantes[@]}" | xargs -0 -r sha256sum
  } | sha256sum | cut -d' ' -f1
)
cache="$(git rev-parse --git-dir)/claude-verificacao-ok"
[[ -f "$cache" && $(<"$cache") == "$estado" ]] && exit 0

if saida=$(scripts/verificar.sh --rapido 2>&1); then
  printf '%s' "$estado" >"$cache"
  exit 0
fi

if [[ "$ja_tentou" == "true" ]]; then
  jq -n '{systemMessage: "A verificação rápida (scripts/verificar.sh --rapido) ainda falha depois da tentativa de correção. Confira antes de aceitar a mudança."}'
  exit 0
fi

printf 'A verificação rápida falhou (scripts/verificar.sh --rapido). Corrija antes de concluir:\n\n%s\n' \
  "$(tail -n 60 <<<"$saida")" >&2
exit 2
