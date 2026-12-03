"""Testes unitários da configuração do projeto."""

import pytest
from django.test import Client
from django.urls import reverse
from pytest_django import Settings


@pytest.mark.django_db
def test_pagina_inicial_responde(client: Client) -> None:
    resposta = client.get(reverse("home"))
    assert resposta.status_code == 200
    assert "home.html" in [t.name for t in resposta.templates]


@pytest.mark.django_db
def test_admin_exige_login(client: Client) -> None:
    resposta = client.get("/admin/")
    assert resposta.status_code == 302
    assert "/admin/login/" in resposta["Location"]


def test_idioma_e_fuso(settings: Settings) -> None:
    assert settings.LANGUAGE_CODE == "pt-br"
    assert settings.TIME_ZONE == "America/Araguaina"
