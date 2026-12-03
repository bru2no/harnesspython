# Instruções para o Claude

Projeto Django (Python 3.12+, Django 5.2 LTS) com foco em qualidade de código e
acessibilidade **WCAG 2.2 nível AA**. Idioma do projeto: português do Brasil.

## Arquitetura

- `config/` — apenas configuração do projeto (settings, urls, wsgi, asgi). Sem regra de negócio.
- `apps/` — cada domínio é um app Django próprio (`python manage.py startapp nome apps/nome`).
  - Em `apps/<nome>/apps.py`, use `name = "apps.<nome>"` e registre em `INSTALLED_APPS`.
  - Regra de negócio em `services.py`; consultas reutilizáveis em `selectors.py` ou managers.
  - Views finas: validam entrada, chamam serviços, renderizam resposta.
- `templates/` — templates globais (`base.html`); templates de app em `apps/<nome>/templates/<nome>/`.
- `tests/` — testes transversais; `tests/a11y/` para acessibilidade. Testes unitários de app
  podem ficar em `apps/<nome>/tests/`.

## Regras Django

- Configuração sensível sempre via variável de ambiente (`DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, ...).
  Nunca commitar segredos.
- Sempre gerar migrações junto com mudanças de modelo; nunca editar migrações já aplicadas.
- Use o ORM; evite SQL bruto. Se inevitável, use parâmetros (nunca f-string em SQL).
- Evite N+1: use `select_related` / `prefetch_related`.
- Formulários e validação via `forms.Form`/`ModelForm`; mantenha CSRF habilitado.
- Textos visíveis ao usuário com `gettext` / `{% translate %}`.
- Type hints em todo código novo (mypy em modo `strict`).

## Acessibilidade (WCAG 2.2 AA) — obrigatório em todo template

- `<html lang="pt-BR">`, `<title>` único e descritivo por página.
- Um único `<main>`, um único `<h1>`, hierarquia de títulos sem saltos.
- Landmarks semânticos (`header`, `nav` com `aria-label`, `main`, `footer`).
- Link "Pular para o conteúdo" como primeiro elemento focável (2.4.1).
- Todo `<img>` com `alt` (vazio se decorativa). Ícones só visuais com `aria-hidden="true"`.
- Todo campo de formulário com `<label for>` associado; erros ligados via `aria-describedby`
  e anunciados (`role="alert"` ou região `aria-live`). Indique campos obrigatórios em texto.
- Contraste mínimo 4.5:1 (texto) e 3:1 (texto grande e componentes de interface).
- Foco sempre visível e não encoberto por elementos fixos (2.4.7, 2.4.11).
- Alvos de clique com no mínimo 24×24 px CSS (2.5.8).
- Tudo operável por teclado; sem armadilhas de foco; ordem de foco lógica.
- Alternativa a gestos de arrastar (2.5.7). Não exigir reentrada de dados já informados (3.3.7).
- Autenticação sem teste cognitivo obrigatório (3.3.8); permitir colar senhas.
- Prefira HTML nativo a ARIA. Use ARIA apenas quando não houver elemento nativo.
- Ajuda e contato em posição consistente entre páginas (3.2.6).
- Ao criar uma página nova, adicione o caminho em `PAGINAS` de `tests/a11y/test_paginas.py`
  e em `urls` de `.pa11yci`.

## Comandos

```bash
pip install -e ".[dev]" && npm install && pre-commit install
python -m playwright install chromium

ruff check . && ruff format .      # lint e formatação
mypy .                              # tipos
bandit -c pyproject.toml -r apps config
pytest -m "not a11y"                # testes unitários
pytest -m a11y                      # acessibilidade (Playwright + Axe)
npm run lint                        # ESLint + Stylelint
npm run a11y                        # Pa11y + axe-cli (requer runserver em :8000)
```

Antes de dar uma tarefa por concluída: rode ruff, mypy e pytest (incluindo `-m a11y` se mexeu
em templates, CSS ou JS) e corrija o que falhar.
