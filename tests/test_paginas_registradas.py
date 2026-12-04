"""Garante que toda página está coberta pelos testes de acessibilidade e pelo Pa11y."""

import json
from pathlib import Path
from urllib.parse import urlparse

from django.urls import URLPattern, URLResolver, get_resolver
from django.urls.resolvers import RoutePattern

from tests.a11y.test_paginas import PAGINAS

RAIZ = Path(__file__).resolve().parents[1]

# Namespaces fora da auditoria (interfaces de terceiros) e rotas que não são páginas.
NAMESPACES_IGNORADOS = {"admin"}
ROTAS_IGNORADAS: set[str] = set()


def _rotas_sem_parametros(padroes: list[URLPattern | URLResolver], prefixo: str = "") -> list[str]:
    rotas: list[str] = []
    for padrao in padroes:
        if isinstance(padrao, URLResolver):
            if padrao.namespace not in NAMESPACES_IGNORADOS:
                rotas += _rotas_sem_parametros(padrao.url_patterns, prefixo + str(padrao.pattern))
        elif isinstance(padrao.pattern, RoutePattern) and not padrao.pattern.converters:
            rotas.append("/" + prefixo + str(padrao.pattern))
    return rotas


def test_pa11yci_cobre_as_paginas() -> None:
    config = json.loads((RAIZ / ".pa11yci").read_text(encoding="utf-8"))
    caminhos = [urlparse(url).path or "/" for url in config["urls"]]
    assert sorted(caminhos) == sorted(PAGINAS), (
        "PAGINAS (tests/a11y/test_paginas.py) e urls do .pa11yci divergem"
    )


def test_toda_rota_esta_em_paginas() -> None:
    rotas = set(_rotas_sem_parametros(get_resolver().url_patterns)) - ROTAS_IGNORADAS
    faltando = rotas - set(PAGINAS)
    assert not faltando, (
        f"Rotas sem teste de acessibilidade: {sorted(faltando)}. Adicione em PAGINAS e no "
        ".pa11yci, ou em ROTAS_IGNORADAS (com justificativa) se não forem páginas."
    )
