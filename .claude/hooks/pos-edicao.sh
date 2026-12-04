#!/usr/bin/env bash
# Hook PostToolUse (Edit/Write): formata e valida o arquivo recém-editado pelo Claude.
# Correções automáticas são aplicadas em silêncio; o que sobrar volta para o Claude
# (exit 2 + stderr) para ser corrigido na hora, e não só no fluxo de verificação final.
set -uo pipefail

arquivo=$(jq -r '.tool_input.file_path // empty')
[[ -n "$arquivo" && -f "$arquivo" ]] || exit 0

raiz="${CLAUDE_PROJECT_DIR:-$(pwd)}"
cd "$raiz" || exit 0
case "$arquivo" in "$raiz"/*) ;; *) exit 0 ;; esac          # só arquivos do projeto
case "$arquivo" in */node_modules/* | */.venv/* | */migrations/*) exit 0 ;; esac

bin="$raiz/.venv/bin"
saida=""
falhou=0

rodar() {  # rodar <comando...>: guarda a saída e marca falha
  local out
  if ! out=$("$@" 2>&1); then
    saida+=$'\n'"\$ $*"$'\n'"$out"
    falhou=1
  fi
}

case "$arquivo" in
  *.py)
    # F401/F841 (import ou variável sem uso) não são corrigidos nem cobrados aqui: o Claude
    # costuma adicionar o import numa edição e usá-lo na seguinte. O hook Stop cobra no fim.
    "$bin/ruff" check --fix --quiet --force-exclude --extend-unfixable F401,F841 "$arquivo" >/dev/null 2>&1
    "$bin/ruff" format --quiet --force-exclude "$arquivo" >/dev/null 2>&1
    rodar "$bin/ruff" check --output-format=concise --force-exclude --extend-ignore F401,F841 "$arquivo"
    ;;
  *.html)
    "$bin/djhtml" "$arquivo" >/dev/null 2>&1
    rodar npx --no-install html-validate "$arquivo"
    ;;
  *.css)
    npx --no-install stylelint --fix "$arquivo" >/dev/null 2>&1
    rodar npx --no-install stylelint "$arquivo"
    ;;
  *.js | *.mjs)
    npx --no-install eslint --fix "$arquivo" >/dev/null 2>&1
    rodar npx --no-install eslint "$arquivo"
    ;;
esac

if (( falhou )); then
  echo "Problemas restantes em ${arquivo#"$raiz"/} (corrija antes de seguir):$saida" >&2
  exit 2
fi
exit 0
