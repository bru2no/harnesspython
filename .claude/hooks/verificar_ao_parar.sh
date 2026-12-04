#!/usr/bin/env bash
# Hook Stop: antes de o Claude encerrar a resposta, roda a verificação rápida
# (scripts/verificar.sh --rapido) se houver mudança em código, templates ou dependências.
#
# - Falhou: devolve o erro ao Claude (exit 2), que continua e corrige.
# - Falhou de novo depois de uma tentativa de correção: avisa a pessoa e deixa encerrar,
#   para não entrar em laço.
# - O resultado aprovado fica em cache pelo estado do diff: a mesma árvore não é verificada
#   duas vezes.
set -uo pipefail

raiz="${CLAUDE_PROJECT_DIR:-$(pwd)}"
cd "$raiz" || exit 0

entrada="$(cat)"
ja_tentou="$(jq -r '.stop_hook_active // false' <<<"$entrada")"

relevantes=('*.py' '*.html' '*.css' '*.js' '*.mjs' 'pyproject.toml' 'uv.lock' 'package.json')
if [[ -z "$(git status --porcelain -- "${relevantes[@]}" 2>/dev/null)" ]]; then
  exit 0
fi

estado="$(
  {
    git diff HEAD -- "${relevantes[@]}"
    git ls-files -o --exclude-standard -z -- "${relevantes[@]}" | xargs -0 -r sha256sum
  } | sha256sum | cut -d' ' -f1
)"
cache="$(git rev-parse --git-dir)/claude-verificacao-ok"
if [[ -f "$cache" && "$(cat "$cache")" == "$estado" ]]; then
  exit 0
fi

if saida="$(scripts/verificar.sh --rapido 2>&1)"; then
  printf '%s' "$estado" >"$cache"
  exit 0
fi

resumo="$(tail -n 60 <<<"$saida")"

if [[ "$ja_tentou" == "true" ]]; then
  jq -n --arg msg "A verificação rápida (scripts/verificar.sh --rapido) ainda falha. Confira antes de aceitar a mudança." \
    '{systemMessage: $msg}'
  exit 0
fi

printf 'A verificação rápida falhou (scripts/verificar.sh --rapido). Corrija antes de concluir:\n\n%s\n' \
  "$resumo" >&2
exit 2
