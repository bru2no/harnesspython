---
name: novo-app
description: Cria um app Django novo em apps/ seguindo a arquitetura do projeto (services, selectors, testes, templates e urls próprios). Use quando o usuário pedir um novo domínio, módulo ou app.
---

# Novo app

O nome do app é um identificador Python em minúsculas, no singular ou plural conforme o
domínio (ex.: `processos`, `transparencia`). Confirme com o usuário se não estiver claro.

## Passos

1. Crie a estrutura:
   ```bash
   mkdir -p apps/<nome>
   python manage.py startapp <nome> apps/<nome>
   ```
2. Em `apps/<nome>/apps.py`: `name = "apps.<nome>"` e `verbose_name` com `gettext_lazy`.
3. Registre `"apps.<nome>"` em `INSTALLED_APPS` (`config/settings.py`), na seção
   "Apps locais".
4. Crie os módulos que faltam, todos tipados para `mypy --strict`:
   - `services.py` — regra de negócio (funções que recebem e devolvem dados explícitos).
   - `selectors.py` — consultas reutilizáveis, já com `select_related`/`prefetch_related`.
   - `urls.py` — com `app_name = "<nome>"`; inclua em `config/urls.py`.
   - `templates/<nome>/` — templates do app, estendendo `base.html`.
   - `tests/__init__.py` e `tests/test_services.py` — e remova o `tests.py` gerado.
5. Se criou modelos: `python manage.py makemigrations <nome>` e commite a migração junto.
6. Para cada página do app, siga a skill `nova-pagina`.
7. Rode a skill `verificar`.
