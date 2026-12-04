---
name: verificar
description: Roda o fluxo completo de verificação do projeto (lint, tipos, segurança, front-end e testes, incluindo acessibilidade) e corrige o que falhar. Use antes de concluir qualquer tarefa, antes de commitar ou quando o usuário pedir para "verificar", "validar" ou "rodar os checks".
---

# Fluxo de verificação

Rode os passos **nesta ordem**, com o ambiente virtual ativo (`source .venv/bin/activate`).
Ao primeiro passo que falhar, corrija a causa e rode **o mesmo passo de novo** até passar;
só então siga para o próximo. Não pule passos nem silencie regras para fazê-los passar
(`noqa`, `type: ignore`, `nosec` só com justificativa no comentário).

1. Estilo e templates
   ```bash
   ruff check . && ruff format --check . && djhtml --check templates/ apps/
   ```
   Se falhar por formatação, rode `ruff format .` e `djhtml templates/ apps/`.
2. Tipos e segurança
   ```bash
   mypy . && bandit -q -c pyproject.toml -r apps config
   ```
3. Front-end (html-validate, ESLint, Stylelint com regras de acessibilidade)
   ```bash
   npm run lint
   ```
4. Testes, incluindo acessibilidade (Playwright + Axe)
   ```bash
   pytest
   ```
   Se o Chromium não estiver instalado: `python -m playwright install chromium`.
5. Integridade do Django
   ```bash
   python manage.py check && python manage.py makemigrations --check --dry-run
   ```

## Ao terminar

Informe ao usuário, de forma objetiva, o resultado de cada passo. Se algo não pôde ser
corrigido, mostre a saída do erro e diga o que falta, em vez de dar a tarefa por concluída.
