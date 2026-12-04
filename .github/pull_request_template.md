## O que muda

<!-- Descreva a mudança e o motivo. Relacione a issue, se houver (ex.: Closes #12). -->

## Como testar

<!-- Passos para revisar a mudança, incluindo as páginas afetadas. -->

## Checklist

### Qualidade
- [ ] Rodei o fluxo de verificação (`ruff`, `djhtml`, `mypy`, `bandit`, `npm run lint`, `pytest`)
- [ ] Criei ou atualizei testes para o que mudou
- [ ] Gerei as migrações junto com mudanças de modelo
- [ ] Dependências novas foram adicionadas com `uv add` / `npm install -D`, com o lock no commit

### Segurança
- [ ] Nenhum segredo, senha ou chave no código (configuração sensível via variável de ambiente)
- [ ] Sem `mark_safe`, `|safe` ou `{% autoescape off %}` com conteúdo de usuário sem `nh3`
- [ ] Sem SQL montado com f-string ou concatenação

### Acessibilidade (WCAG 2.2 AA) — se mexeu em templates, CSS ou JS
- [ ] Página nova estende `base.html` e está em `PAGINAS` (`tests/a11y/test_paginas.py`) e no `.pa11yci`
- [ ] Um `<h1>` por página, títulos sem saltos de nível e landmarks semânticos
- [ ] Campos com `<label>`; erros com `aria-invalid` e `aria-describedby`
- [ ] Tudo operável por teclado, com foco visível e não encoberto
- [ ] Contraste mínimo 4.5:1 (texto) e 3:1 (texto grande e componentes)
- [ ] Alvos de clique com no mínimo 24×24 px
- [ ] Testei com leitor de tela ou navegação só por teclado (descreva abaixo, se aplicável)
