"""Testes unitários da configuração do projeto."""

import os
import subprocess
import sys
from pathlib import Path

import pytest
from django.test import Client
from django.urls import reverse
from pytest_django import Settings

RAIZ = Path(__file__).resolve().parents[1]
# SECURE_SSL_REDIRECT só é definida em produção; no desenvolvimento vale o padrão do Django.
SCRIPT = "import config.settings as s; print(s.DEBUG, getattr(s, 'SECURE_SSL_REDIRECT', False))"


def _carregar_settings(**variaveis: str) -> subprocess.CompletedProcess[str]:
    """Importa as settings num processo limpo, sem o .env local, com as variáveis dadas."""
    ambiente = {k: v for k, v in os.environ.items() if not k.startswith("DJANGO_")}
    ambiente |= {"DJANGO_ENV_FILE": str(RAIZ / "nao-existe.env"), **variaveis}
    return subprocess.run(  # noqa: S603 (comando fixo, sem entrada externa)
        [sys.executable, "-c", SCRIPT],
        cwd=RAIZ,
        env=ambiente,
        capture_output=True,
        text=True,
        check=False,
    )


def test_producao_e_o_padrao_e_exige_secret_key() -> None:
    resultado = _carregar_settings()
    assert resultado.returncode != 0
    assert "ImproperlyConfigured" in resultado.stderr
    assert "DJANGO_SECRET_KEY" in resultado.stderr


def test_producao_com_secret_key_ativa_https() -> None:
    resultado = _carregar_settings(DJANGO_SECRET_KEY="chave-de-teste-" + "x" * 50)
    assert resultado.returncode == 0, resultado.stderr
    assert resultado.stdout.strip() == "False True"


def test_desenvolvimento_dispensa_secret_key() -> None:
    resultado = _carregar_settings(DJANGO_DEBUG="true")
    assert resultado.returncode == 0, resultado.stderr
    assert resultado.stdout.strip() == "True False"


@pytest.mark.django_db
def test_cabecalho_csp(client: Client) -> None:
    csp = client.get(reverse("home"))["Content-Security-Policy"]
    assert "default-src 'self'" in csp
    assert "frame-ancestors 'none'" in csp
    assert "object-src 'none'" in csp
    assert "unsafe-inline" not in csp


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
