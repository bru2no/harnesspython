# Instruções para o Claude

Projeto Django (Python 3.14 em produção, compatível com 3.12+; Django 6.1) com foco em qualidade de código e
acessibilidade **WCAG 2.2 nível AA**. Idioma do projeto: português do Brasil.

## Arquitetura

- `config/` — apenas configuração do projeto (settings, urls, wsgi, asgi). Sem regra de negócio.
- `apps/` — cada domínio é um app Django próprio (`python manage.py startapp nome apps/nome`).
  - Em `apps/<nome>/apps.py`, use `name = "apps.<nome>"` e registre em `INSTALLED_APPS`.
  - Regra de negócio em `services.py`; consultas reutilizáveis em `selectors.py` ou managers.
  - Views finas: validam entrada, chamam serviços, renderizam resposta.
- `templates/` — templates globais; templates de app em `apps/<nome>/templates/<nome>/`.
  Toda página estende `base.html` e preenche os blocos `titulo` e `conteudo` (opcionais:
  `head_extra`, `menu_extra`, `ajuda`). Não repita skip link, landmarks ou rodapé na página.
- `static/` — estáticos globais (`css/base.css`); de app em `apps/<nome>/static/<nome>/`.
- `scripts/verificar.sh` — fluxo de verificação único do projeto.
- `tests/` — testes transversais; `tests/a11y/` para acessibilidade. Testes unitários de app
  podem ficar em `apps/<nome>/tests/`.

## Regras Django

- Configuração sensível sempre via variável de ambiente (`DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, ...).
  Nunca commitar segredos.
- Sempre gerar migrações junto com mudanças de modelo; nunca editar migrações já aplicadas.
- Evite N+1: use `select_related` / `prefetch_related`.
- Formulários e validação via `forms.Form`/`ModelForm`; mantenha CSRF habilitado.
- Textos visíveis ao usuário com `gettext` / `{% translate %}`.
- Dependências Python só via `uv add` / `uv remove` (nunca `pip install` direto); commit do
  `pyproject.toml` junto com o `uv.lock`. Não use recursos exclusivos de Python acima do 3.12.
- Type hints em todas as funções, views e services, compatíveis com `mypy --strict`.

## Segurança

- Nunca usar `mark_safe`, `|safe` ou `{% autoescape off %}` com conteúdo vindo de usuário ou
  de fonte externa sem sanitizar antes com `nh3` (o `bleach` está descontinuado). Mantenha o
  autoescape padrão do Django.
- Nada de SQL montado com f-string ou concatenação; use o ORM ou consultas parametrizadas.

## Acessibilidade (WCAG 2.2 AA) — obrigatório em todo template

- `<html lang="pt-BR">`, `<title>` único e descritivo por página.
- Um único `<main>`, um único `<h1>`, hierarquia de títulos sem saltos.
- Landmarks semânticos (`header`, `nav` com `aria-label`, `main`, `footer`). Use `<section>` só
  quando a seção tiver título ou `aria-label`.
- Link "Pular para o conteúdo" como primeiro elemento focável (2.4.1).
- Imagens informativas com `alt` descritivo; decorativas com `alt=""`. Ícones só visuais com
  `aria-hidden="true"`.
- Todo `<input>`, `<select>` e `<textarea>` com `<label for>` associado. Em erro de validação do
  Django: `aria-invalid="true"` no campo, mensagem ligada via `aria-describedby` e anunciada
  (`role="alert"` ou região `aria-live`). Indique campos obrigatórios em texto.
- Contraste mínimo 4.5:1 (texto) e 3:1 (texto grande e componentes de interface).
- Foco sempre visível e não encoberto por elementos fixos (2.4.7, 2.4.11). Nunca remover o
  `:focus-visible` sem um indicador alternativo com contraste de pelo menos 3:1 e 2px de
  espessura (regra do projeto, mais rígida que o AA; baseada no 2.4.13, nível AAA).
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
uv sync --extra dev && npm install && pre-commit install
python -m playwright install chromium

ruff check . && ruff format .      # lint e formatação
djhtml templates/ apps/            # indentação dos templates Django
mypy .                              # tipos
bandit -c pyproject.toml -r apps config
pytest -m "not a11y"                # testes unitários
pytest -m a11y                      # acessibilidade (Playwright + Axe)
npm run lint                        # ESLint + Stylelint (com regras a11y)
npm run a11y                        # Pa11y com runners axe + htmlcs (requer runserver em :8000)
```

## Fluxo de verificação antes de concluir qualquer tarefa

Rode `scripts/verificar.sh` e corrija o que falhar antes de dar a tarefa por concluída. Ele roda,
nesta ordem: Ruff, djhtml, Mypy, Bandit, `manage.py check`, migrações pendentes, ESLint,
Stylelint e todo o `pytest` (unitários, html-validate sobre o HTML renderizado e acessibilidade
com Playwright + Axe).

O hook `Stop` (`.claude/settings.json`) já roda `scripts/verificar.sh --rapido` ao fim de cada
resposta com mudanças; ele não substitui o fluxo completo, que inclui os testes de navegador.
O hook `PostToolUse` formata cada arquivo editado; não rode formatação manual à toa.

O html-validate roda sobre o HTML renderizado (teste `test_html_renderizado_valido`), não sobre
os templates-fonte, porque não entende a sintaxe de template do Django.
