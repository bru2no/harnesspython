---
name: verificar
description: Roda o fluxo completo de verificação do projeto (lint, tipos, segurança, front-end e testes, incluindo acessibilidade) e corrige o que falhar. Use antes de concluir qualquer tarefa, antes de commitar ou quando o usuário pedir para "verificar", "validar" ou "rodar os checks".
---

# Fluxo de verificação

O fluxo está em um script só, o mesmo que o CLAUDE.md, o template de PR e o hook Stop usam:

```bash
scripts/verificar.sh
```

Ele roda, nesta ordem, parando no primeiro erro:

1. Ruff (lint e formatação) e djhtml
2. Mypy e Bandit; `manage.py check` e migrações pendentes
3. `npm run lint` (html-validate, ESLint e Stylelint com regras de acessibilidade)
4. `pytest` completo, incluindo acessibilidade (Playwright + Axe)

## Quando falhar

Corrija a causa e rode o script de novo, até passar. Não silencie regras para fazê-lo passar
(`noqa`, `type: ignore` e `nosec` só com justificativa no comentário).

- Formatação: `.venv/bin/ruff format .` e `.venv/bin/djhtml templates/ apps/`.
- Chromium ausente: `.venv/bin/python -m playwright install chromium`.
- Para iterar mais rápido num erro de Python, use `scripts/verificar.sh --rapido` (sem Node e
  sem navegador) e rode o completo no fim.

## Ao terminar

Informe ao usuário, de forma objetiva, o resultado de cada passo. Se algo não pôde ser
corrigido, mostre a saída do erro e diga o que falta, em vez de dar a tarefa por concluída.
