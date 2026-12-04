#!/usr/bin/env bash
# Hook PostToolUse (Edit/Write): formata o arquivo que o Claude acabou de alterar.
# Só formata e ordena imports; o lint completo fica para o hook Stop, para não apagar um
# import que o Claude vai usar na próxima edição.
set -uo pipefail

raiz="${CLAUDE_PROJECT_DIR:-$(pwd)}"
bin="$raiz/.venv/bin"
arquivo="$(jq -r '.tool_input.file_path // empty')"

[[ -n "$arquivo" && -f "$arquivo" && -x "$bin/ruff" ]] || exit 0

case "$arquivo" in
  *.py)
    "$bin/ruff" format --quiet --force-exclude "$arquivo"
    "$bin/ruff" check --quiet --force-exclude --select I --fix "$arquivo"
    ;;
  */templates/*.html)
    "$bin/djhtml" "$arquivo" >/dev/null
    ;;
esac

exit 0
