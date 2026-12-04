"""Tags de navegação acessível."""

from django import template
from django.template.context import Context
from django.urls import reverse
from django.utils.html import format_html
from django.utils.safestring import SafeString

register = template.Library()


@register.simple_tag(takes_context=True)
def link_menu(context: Context, nome_rota: str, texto: str) -> SafeString:
    """Link de menu que marca a página atual com `aria-current="page"` (WCAG 1.3.1, 2.4.8).

    Uso: `{% load navegacao %}` e `{% link_menu "home" _("Início") %}`.
    """
    url = reverse(nome_rota)
    request = context.get("request")
    if request is not None and request.path == url:
        return format_html('<a href="{}" aria-current="page">{}</a>', url, texto)
    return format_html('<a href="{}">{}</a>', url, texto)
