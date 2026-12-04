"""Valida com o html-validate o HTML **renderizado** pelo Django.

Os templates são validados estaticamente pelo `npm run lint`, mas tags de template dentro de
tags HTML (como nos fragmentos de templates/django/forms/) só podem ser checadas depois de
renderizadas. Os espaços que as tags deixam no fim das linhas são removidos antes, por serem
artefato da renderização (o projeto não usa <pre>).
"""

import shutil
import subprocess
from pathlib import Path

import pytest
from django.test import Client, RequestFactory

from tests.a11y.test_formularios import FormularioExemplo, _html
from tests.a11y.test_paginas import PAGINAS

RAIZ = Path(__file__).resolve().parents[2]


def _validar(html: str, nome: str) -> None:
    npx = shutil.which("npx")
    assert npx, "npx não encontrado; rode npm install"
    resultado = subprocess.run(  # noqa: S603 (comando fixo, HTML gerado pelo próprio teste)
        [npx, "--no-install", "html-validate", "--stdin", "--stdin-filename", nome],
        input="\n".join(linha.rstrip() for linha in html.splitlines()) + "\n",
        cwd=RAIZ,
        capture_output=True,
        text=True,
        check=False,
    )
    assert resultado.returncode == 0, resultado.stdout + resultado.stderr


@pytest.mark.a11y
@pytest.mark.django_db
@pytest.mark.parametrize("caminho", PAGINAS)
def test_pagina_renderizada_valida(client: Client, caminho: str) -> None:
    resposta = client.get(caminho)
    assert resposta.status_code == 200
    _validar(resposta.content.decode(), f"renderizado{caminho.replace('/', '_')}.html")


@pytest.mark.a11y
def test_formulario_renderizado_valido(rf: RequestFactory) -> None:
    form = FormularioExemplo(data={"nome": "", "email": "invalido"})
    form.is_valid()
    _validar(_html(rf, form), "renderizado_formulario.html")
