"""Fixtures dos testes de acessibilidade."""

import os

import pytest

# Playwright roda um loop de eventos próprio; o Django precisa permitir ORM síncrono.
os.environ.setdefault("DJANGO_ALLOW_ASYNC_UNSAFE", "true")


@pytest.fixture
def url_base(live_server) -> str:  # type: ignore[no-untyped-def]
    """URL do servidor de testes do Django usada pelo Playwright."""
    return str(live_server.url)
