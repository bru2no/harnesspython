"""Testes da tag link_menu e do context processor do sistema."""

from django.template import Context, Template
from django.test import RequestFactory
from pytest_django import Settings

from apps.core.context_processors import sistema

# O texto vem de variável para provar o escape (literais no template são tratados como seguros).
TEMPLATE = Template('{% load navegacao %}{% link_menu "ajuda" texto %}')
TEXTO = "Ajuda <b>"


def test_link_menu_marca_pagina_atual(rf: RequestFactory) -> None:
    html = TEMPLATE.render(Context({"request": rf.get("/ajuda/"), "texto": TEXTO}))
    assert html == '<a href="/ajuda/" aria-current="page">Ajuda &lt;b&gt;</a>'


def test_link_menu_em_outra_pagina(rf: RequestFactory) -> None:
    html = TEMPLATE.render(Context({"request": rf.get("/"), "texto": TEXTO}))
    assert html == '<a href="/ajuda/">Ajuda &lt;b&gt;</a>'


def test_link_menu_sem_request() -> None:
    assert "aria-current" not in TEMPLATE.render(Context({}))


def test_context_processor_sistema(rf: RequestFactory, settings: Settings) -> None:
    settings.NOME_SISTEMA = "Sistema X"
    assert sistema(rf.get("/")) == {"nome_sistema": "Sistema X"}
