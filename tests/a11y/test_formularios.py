"""Acessibilidade do renderer de formulários do projeto (templates/django/forms/)."""

import pytest
from django import forms
from django.template import Context, Template
from django.test import RequestFactory
from playwright.sync_api import Page, expect

from tests.a11y.test_paginas import auditar_com_axe


class FormularioExemplo(forms.Form):
    nome = forms.CharField(label="Nome completo", help_text="Como no documento de identidade.")
    email = forms.EmailField(label="E-mail")
    apelido = forms.CharField(label="Apelido", required=False)
    contato = forms.ChoiceField(
        label="Forma de contato",
        choices=[("email", "E-mail"), ("telefone", "Telefone")],
        widget=forms.RadioSelect,
    )


PAGINA = Template(
    """{% extends "base.html" %}
    {% block titulo %}Formulário de exemplo{% endblock %}
    {% block conteudo %}<h1>Formulário de exemplo</h1>
    <form method="post" action="/" novalidate>{{ form }}<button type="submit">Enviar</button></form>
    {% endblock %}"""
)


def _html(rf: RequestFactory, form: forms.Form) -> str:
    return PAGINA.render(Context({"form": form, "request": rf.get("/"), "nome_sistema": "Teste"}))


@pytest.mark.a11y
def test_formulario_com_erros_sem_violacoes_axe(
    page: Page, url_base: str, rf: RequestFactory
) -> None:
    form = FormularioExemplo(data={"nome": "", "email": "invalido", "contato": ""})
    assert not form.is_valid()
    page.goto(url_base + "/")  # base para carregar o CSS do live server
    page.set_content(_html(rf, form))

    auditar_com_axe(page)

    campo = page.get_by_label("Nome completo")
    expect(campo).to_have_attribute("aria-invalid", "true")
    expect(campo).to_have_accessible_description(
        "Como no documento de identidade. Este campo é obrigatório."
    )
    expect(page.get_by_role("alert")).to_have_count(3)  # nome, email e contato


@pytest.mark.a11y
def test_obrigatorios_indicados_em_texto(page: Page, url_base: str, rf: RequestFactory) -> None:
    page.goto(url_base + "/")
    page.set_content(_html(rf, FormularioExemplo()))

    expect(page.locator("label[for=id_nome]")).to_contain_text("(obrigatório)")
    expect(page.locator("label[for=id_apelido]")).not_to_contain_text("obrigatório")
    expect(page.locator("legend")).to_contain_text("(obrigatório)")  # RadioSelect usa fieldset
    expect(page.get_by_role("alert")).to_have_count(0)
