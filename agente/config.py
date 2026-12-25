"""Configuração local simples. No Actions, o ambiente é a única fonte."""

import os
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

ROOT = Path(__file__).resolve().parents[1]


class AgentError(Exception):
    """Mensagem segura para exibir no terminal ou nos logs públicos."""


def timezone() -> ZoneInfo:
    try:
        return ZoneInfo("America/Sao_Paulo")
    except ZoneInfoNotFoundError:
        raise AgentError("Fuso indisponível. Execute python -m pip install tzdata.") from None


def settings(path: Path = ROOT / ".env") -> dict[str, str]:
    values = {}
    if not os.getenv("GITHUB_ACTIONS") and path.is_file():
        for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            key, sep, value = line.partition("=")
            if not sep or not key.strip().isidentifier():
                raise AgentError(f"Use NOME=valor na linha {number} do .env.")
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            values[key.strip()] = value
    values.update(os.environ)
    return values


def required(config: dict, name: str) -> str:
    value = config.get(name, "").strip()
    if not value or not value.isascii() or not value.isprintable():
        raise AgentError(f"Confira {name} no .env ou nos Secrets do GitHub.")
    return value


def free_key(config: dict) -> str:
    if config.get("GEMINI_FREE_TIER", "").lower() != "true":
        raise AgentError(
            "Gemini desligado. Confirme o plano Free sem faturamento no AI Studio "
            "antes de definir GEMINI_FREE_TIER=true."
        )
    return required(config, "GEMINI_API_KEY")
