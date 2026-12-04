"""Testes automatizados de acessibilidade (WCAG 2.2 A/AA) com Playwright + Axe."""

import pytest
from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import Page, expect

WCAG_TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]

# Toda página nova entra aqui e em "urls" do .pa11yci (tests/test_paginas_registradas.py
# falha se as listas divergirem ou se uma rota GET ficar de fora).
PAGINAS = [
    "/",
    "/ajuda/",
    "/contato/",
]

# Elementos que entram na ordem de Tab.
FOCAVEIS = (
    "a[href], button:not([disabled]), input:not([disabled]):not([type=hidden]), "
    "select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex='-1'])"
)

axe = Axe()


def _formatar(violacoes: list[dict]) -> str:  # type: ignore[type-arg]
    return "\n".join(
        f"- [{v['impact']}] {v['id']}: {v['help']} ({len(v['nodes'])} elemento(s))"
        for v in violacoes
    )


def auditar_com_axe(page: Page) -> None:
    """Falha com a lista de violações WCAG 2.2 A/AA encontradas pelo Axe."""
    resultado = axe.run(page, options={"runOnly": {"type": "tag", "values": WCAG_TAGS}})
    violacoes = resultado.response["violations"]
    assert not violacoes, "Violações WCAG encontradas:\n" + _formatar(violacoes)


def _abrir(page: Page, url: str) -> None:
    resposta = page.goto(url)
    assert resposta is not None, f"Nenhuma resposta ao abrir {url}"
    assert resposta.ok, (
        f"{url} retornou HTTP {resposta.status}; o teste auditaria uma página de erro"
    )


@pytest.mark.a11y
@pytest.mark.parametrize("caminho", PAGINAS)
def test_sem_violacoes_axe(page: Page, url_base: str, caminho: str) -> None:
    _abrir(page, url_base + caminho)
    auditar_com_axe(page)


@pytest.mark.a11y
@pytest.mark.parametrize("caminho", PAGINAS)
def test_estrutura_basica(page: Page, url_base: str, caminho: str) -> None:
    _abrir(page, url_base + caminho)
    expect(page.locator("html")).to_have_attribute("lang", "pt-BR")
    expect(page.locator("main")).to_have_count(1)
    expect(page.locator("h1")).to_have_count(1)
    assert page.title().strip(), "A página precisa de um <title> descritivo (WCAG 2.4.2)"


@pytest.mark.a11y
@pytest.mark.parametrize("caminho", PAGINAS)
def test_titulos_sem_saltos(page: Page, url_base: str, caminho: str) -> None:
    """Hierarquia de títulos começa no h1 e não pula níveis (WCAG 1.3.1)."""
    _abrir(page, url_base + caminho)
    niveis = [
        int(tag[1])
        for tag in page.locator("h1, h2, h3, h4, h5, h6").evaluate_all(
            "els => els.map(e => e.tagName.toLowerCase())"
        )
    ]
    assert niveis[:1] == [1], f"O primeiro título deve ser o h1; encontrado: h{niveis[:1]}"
    saltos = [(a, b) for a, b in zip(niveis, niveis[1:], strict=False) if b > a + 1]
    assert not saltos, f"Saltos na hierarquia de títulos: {[f'h{a}→h{b}' for a, b in saltos]}"


@pytest.mark.a11y
def test_titulos_das_paginas_sao_unicos(page: Page, url_base: str) -> None:
    """Cada página tem um <title> próprio (WCAG 2.4.2)."""
    titulos: dict[str, str] = {}
    for caminho in PAGINAS:
        _abrir(page, url_base + caminho)
        titulos[caminho] = page.title().strip()
    repetidos = {c: t for c, t in titulos.items() if list(titulos.values()).count(t) > 1}
    assert not repetidos, f"Páginas com <title> repetido: {repetidos}"


@pytest.mark.a11y
@pytest.mark.parametrize("caminho", PAGINAS)
def test_link_pular_para_conteudo(page: Page, url_base: str, caminho: str) -> None:
    """O primeiro Tab foca o skip link (2.4.1), visível e com foco de 2px ou mais (2.4.7)."""
    _abrir(page, url_base + caminho)
    page.keyboard.press("Tab")
    focado = page.locator(":focus")
    expect(focado).to_have_attribute("href", "#conteudo")
    expect(focado).to_be_in_viewport()
    estilo = focado.evaluate(
        "e => { const s = getComputedStyle(e); return [s.outlineStyle, s.outlineWidth]; }"
    )
    assert estilo[0] != "none", "O skip link focado precisa de indicador de foco visível"
    assert float(estilo[1].removesuffix("px")) >= 2, f"Foco com {estilo[1]}; mínimo 2px"

    page.keyboard.press("Enter")
    expect(page.locator("main")).to_be_focused()


@pytest.mark.a11y
@pytest.mark.parametrize("caminho", PAGINAS)
def test_tab_percorre_tudo_sem_armadilha(page: Page, url_base: str, caminho: str) -> None:
    """Tab alcança todos os elementos focáveis e não fica preso em nenhum (WCAG 2.1.1, 2.1.2)."""
    _abrir(page, url_base + caminho)
    total = page.locator(FOCAVEIS).count()
    visitados: list[str] = []
    for _ in range(total):
        page.keyboard.press("Tab")
        visitados.append(page.evaluate("document.activeElement.outerHTML"))
    assert len(set(visitados)) == total, (
        f"Tab visitou {len(set(visitados))} de {total} elementos focáveis; possível armadilha "
        f"de foco ou elemento inalcançável. Sequência: {visitados}"
    )
