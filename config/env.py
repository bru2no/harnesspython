"""Leitura de variáveis de ambiente para as settings.

Sem dependências externas. O arquivo `.env` (fora do git) serve só ao desenvolvimento: em
produção, as variáveis vêm do ambiente do servidor, que sempre tem prioridade sobre o arquivo.
"""

import os
from pathlib import Path

VERDADEIROS = frozenset({"1", "true", "sim", "yes", "on"})
FALSOS = frozenset({"0", "false", "nao", "não", "no", "off", ""})


def carregar_arquivo_env(caminho: Path) -> None:
    """Carrega `NOME=valor` de um arquivo `.env` sem sobrescrever o que já está no ambiente.

    Ignora linhas vazias, comentários (`#`) e o prefixo opcional `export`. Aspas simples ou
    duplas em volta do valor são removidas.
    """
    if not caminho.is_file():
        return
    for numero, linha_bruta in enumerate(caminho.read_text(encoding="utf-8").splitlines(), 1):
        linha = linha_bruta.strip()
        if not linha or linha.startswith("#"):
            continue
        linha = linha.removeprefix("export ").strip()
        nome, separador, valor = linha.partition("=")
        nome = nome.strip()
        if not separador or not nome:
            msg = f"{caminho}:{numero}: linha inválida, use NOME=valor"
            raise ValueError(msg)
        valor = valor.strip()
        if len(valor) >= 2 and valor[0] == valor[-1] and valor[0] in "\"'":
            valor = valor[1:-1]
        os.environ.setdefault(nome, valor)


def env_str(nome: str, padrao: str = "") -> str:
    """Valor da variável, ou `padrao` se ela não estiver definida."""
    return os.environ.get(nome, padrao)


def env_bool(nome: str, padrao: bool = False) -> bool:
    """Interpreta a variável como booleano; valores desconhecidos geram erro em vez de palpite."""
    bruto = os.environ.get(nome)
    if bruto is None:
        return padrao
    valor = bruto.strip().lower()
    if valor in VERDADEIROS:
        return True
    if valor in FALSOS:
        return False
    msg = f"{nome}={bruto!r} não é booleano; use true ou false"
    raise ValueError(msg)


def env_int(nome: str, padrao: int) -> int:
    """Interpreta a variável como inteiro."""
    bruto = os.environ.get(nome)
    return padrao if bruto is None or not bruto.strip() else int(bruto)


def env_lista(nome: str, padrao: str = "") -> list[str]:
    """Lista separada por vírgulas, sem itens vazios."""
    return [item.strip() for item in os.environ.get(nome, padrao).split(",") if item.strip()]
