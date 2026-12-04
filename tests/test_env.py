"""Testes da leitura de variáveis de ambiente (config/env.py)."""

import os
from pathlib import Path

import pytest

from config.env import carregar_arquivo_env, env_bool, env_int, env_lista


def test_carregar_arquivo_env_le_valores_e_ignora_comentarios(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    for nome in ("TESTE_A", "TESTE_B", "TESTE_C", "TESTE_D"):
        # setenv + delenv: o pytest registra o estado original e apaga ao fim do teste o que
        # o carregador definir (delenv sozinho não registra variável inexistente).
        monkeypatch.setenv(nome, "")
        monkeypatch.delenv(nome)
    arquivo = tmp_path / ".env"
    arquivo.write_text(
        "# comentário\n\nTESTE_A=1\nexport TESTE_B = dois \n"
        "TESTE_C=\"com espaço\"\nTESTE_D='x=y'\n",
        encoding="utf-8",
    )

    carregar_arquivo_env(arquivo)

    assert os.environ["TESTE_A"] == "1"
    assert os.environ["TESTE_B"] == "dois"
    assert os.environ["TESTE_C"] == "com espaço"
    assert os.environ["TESTE_D"] == "x=y"


def test_carregar_arquivo_env_nao_sobrescreve_o_ambiente(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("TESTE_A", "do-ambiente")
    arquivo = tmp_path / ".env"
    arquivo.write_text("TESTE_A=do-arquivo\n", encoding="utf-8")

    carregar_arquivo_env(arquivo)

    assert os.environ["TESTE_A"] == "do-ambiente"


def test_carregar_arquivo_env_ausente_nao_falha(tmp_path: Path) -> None:
    carregar_arquivo_env(tmp_path / "nao-existe")


def test_carregar_arquivo_env_rejeita_linha_invalida(tmp_path: Path) -> None:
    arquivo = tmp_path / ".env"
    arquivo.write_text("SEM_IGUAL\n", encoding="utf-8")
    with pytest.raises(ValueError, match=r"\.env:1: linha inválida"):
        carregar_arquivo_env(arquivo)


@pytest.mark.parametrize(
    ("valor", "esperado"),
    [("true", True), ("TRUE", True), ("1", True), ("sim", True), ("false", False), ("0", False)],
)
def test_env_bool(monkeypatch: pytest.MonkeyPatch, valor: str, esperado: bool) -> None:
    monkeypatch.setenv("TESTE_BOOL", valor)
    assert env_bool("TESTE_BOOL") is esperado


def test_env_bool_usa_padrao_e_rejeita_valor_desconhecido(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("TESTE_BOOL", raising=False)
    assert env_bool("TESTE_BOOL", padrao=True) is True
    monkeypatch.setenv("TESTE_BOOL", "verdade")
    with pytest.raises(ValueError, match="não é booleano"):
        env_bool("TESTE_BOOL")


def test_env_int_e_env_lista(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TESTE_INT", "42")
    monkeypatch.setenv("TESTE_LISTA", " a, ,b ,c")
    assert env_int("TESTE_INT", 0) == 42
    assert env_int("TESTE_INT_AUSENTE", 7) == 7
    assert env_lista("TESTE_LISTA") == ["a", "b", "c"]
