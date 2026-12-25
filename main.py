"""Ponto de entrada para uso local e pelo GitHub Actions."""

import argparse
import sys

from agente.chat import chat
from agente.config import AgentError, settings
from agente.diario import diario
from agente.telegram import descobrir_id


def main() -> int:
    parser = argparse.ArgumentParser(description="Mentor de desenvolvimento back-end")
    commands = parser.add_subparsers(dest="comando", required=True)
    daily = commands.add_parser("daily", help="Enviar a próxima aula ao Telegram")
    daily.add_argument("--dry-run", action="store_true", help="Simular sem rede nem gravação")
    commands.add_parser("chat", help="Conversar com o Gemini")
    commands.add_parser("chat-id", help="Identificar sua conversa privada com o bot")
    args = parser.parse_args()
    try:
        if args.comando == "daily":
            diario(simular=args.dry_run)
        elif args.comando == "chat":
            chat(settings())
        else:
            descobrir_id(settings())
    except AgentError as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1
    except (OSError, UnicodeError):
        print("Erro ao ler ou gravar arquivos. Confira permissões e UTF-8.", file=sys.stderr)
        return 1
    except (EOFError, KeyboardInterrupt):
        print("\nSessão encerrada.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
