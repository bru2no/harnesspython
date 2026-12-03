"""Testes automatizados de acessibilidade (WCAG 2.2 A/AA) com Playwright + Axe."""

import pytest
from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import Page, expect

WCAG_TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]

PAGINAS = [
    "/",
]

axe = Axe()


def _formatar(violacoes: list[dict]) -> str:  # type: ignore[type-arg]
    return "\n".join(
        f"- [{v['impact']}] {v['id']}: {v['help']} ({len(v['nodes'])} elemento(s))"
        for v in violacoes
    )


@pytest.mark.a11y
@pytest.mark.parametrize("caminho", PAGINAS)
def test_sem_violacoes_axe(page: Page, url_base: str, caminho: str) -> None:
    resposta = page.goto(url_base + caminho)
    assert resposta is not None, f"Nenhuma resposta ao abrir {caminho}"
    assert resposta.ok, (
        f"{caminho} retornou HTTP {resposta.status}; o axe estaria auditando uma página de erro"
    )
    resultado = axe.run(page, options={"runOnly": {"type": "tag", "values": WCAG_TAGS}})
    violacoes = resultado.response["violations"]
    assert not violacoes, "Violações WCAG encontradas:\n" + _formatar(violacoes)


@pytest.mark.a11y
@pytest.mark.parametrize("caminho", PAGINAS)
def test_estrutura_basica(page: Page, url_base: str, caminho: str) -> None:
    page.goto(url_base + caminho)
    expect(page.locator("html")).to_have_attribute("lang", "pt-BR")
    expect(page.locator("main")).to_have_count(1)
    expect(page.locator("h1")).to_have_count(1)
    assert page.title().strip(), "A página precisa de um <title> descritivo (WCAG 2.4.2)"


@pytest.mark.a11y
def test_link_pular_para_conteudo(page: Page, url_base: str) -> None:
    """O primeiro Tab deve focar o skip link (WCAG 2.4.1) e o foco ser visível (2.4.7)."""
    page.goto(url_base + "/")
    page.keyboard.press("Tab")
    focado = page.locator(":focus")
    expect(focado).to_have_attribute("href", "#conteudo")
