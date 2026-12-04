"""Variáveis disponíveis em todos os templates."""

from django.conf import settings
from django.http import HttpRequest


def sistema(request: HttpRequest) -> dict[str, str]:
    """Nome do sistema, usado no `<title>`, no cabeçalho e no rodapé do `base.html`."""
    return {"nome_sistema": settings.NOME_SISTEMA}
