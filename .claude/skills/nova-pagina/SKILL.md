---
name: nova-pagina
description: Cria uma página nova acessível (WCAG 2.2 AA) - view, rota, template herdando de base.html - e a registra nos testes de acessibilidade (PAGINAS) e no .pa11yci. Use quando o usuário pedir uma página, tela ou rota nova.
---

# Nova página

Argumentos esperados: caminho da URL, nome da rota, título e, se houver, o app de destino.
Pergunte apenas o que não puder ser inferido do pedido.

## Passos

1. **View** — no app do domínio (`apps/<nome>/views.py`). Página estática pode usar
   `TemplateView`; com dados, a view só valida a entrada, chama `services.py`/`selectors.py`
   e renderiza. Type hints compatíveis com `mypy --strict`.
2. **Rota** — em `apps/<nome>/urls.py` (com `app_name`), incluída em `config/urls.py`.
   Sempre com `name=`.
3. **Template** — em `apps/<nome>/templates/<nome>/<pagina>.html`, **sempre** estendendo a
   base:
   ```django
   {% extends "base.html" %}
   {% load i18n %}
   {% block titulo %}{% translate "Título da página" %}{% endblock %}
   {% block conteudo %}
     <h1>{% translate "Título da página" %}</h1>
     ...
   {% endblock %}
   ```
   - Um único `<h1>` (dentro do bloco `conteudo`); subtítulos `h2`, `h3`... sem saltos.
   - `<title>` único: o bloco `titulo` não pode repetir o de outra página.
   - Todo texto visível com `{% translate %}` / `{% blocktranslate %}`.
   - Sem `style=` e sem `<script>` inline (a CSP bloqueia); CSS em `static/`.
   - Formulários: renderize com `{{ form }}` ou `{{ campo.as_field_group }}` — o renderer do
     projeto já liga `label`, erros (`aria-invalid`, `aria-describedby`, `role="alert"`) e
     indica obrigatórios em texto. Não monte campos à mão sem esse mesmo padrão.
4. **Testes de acessibilidade** — adicione o caminho em `PAGINAS`
   (`tests/a11y/test_paginas.py`) **e** a URL `http://localhost:8000<caminho>` em `urls` do
   `.pa11yci`. O teste `test_pa11yci_cobre_as_paginas` falha se as duas listas divergirem.
5. **Teste unitário** da view (status 200, template usado) em `apps/<nome>/tests/`.
6. Rode a skill `verificar`.
