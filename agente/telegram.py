"""Apenas mensagens privadas, sem Markdown, links expandidos ou transmissão paga."""

import re
import secrets

from .api import post
from .config import AgentError, required


def token_do_bot(config: dict) -> str:
    token = required(config, "TELEGRAM_BOT_TOKEN")
    if not re.fullmatch(r"[0-9]+:[a-zA-Z0-9_-]+", token):
        raise AgentError("Formato de TELEGRAM_BOT_TOKEN inválido. Confira o BotFather.")
    return token


def destino(config: dict) -> tuple[str, str]:
    token = token_do_bot(config)
    chat_id = required(config, "TELEGRAM_CHAT_ID")
    if not re.fullmatch(r"[1-9][0-9]{0,15}", chat_id):
        raise AgentError("Use o TELEGRAM_CHAT_ID de uma conversa privada com o bot.")
    return token, chat_id


def enviar(token: str, chat_id: str, texto: str):
    resposta = post("Telegram", f"https://api.telegram.org/bot{token}/sendMessage", {
        "chat_id": chat_id,
        "text": texto,
        "link_preview_options": {"is_disabled": True},
        "allow_paid_broadcast": False,
    }, sending=True)
    if resposta.get("ok") is not True:
        raise AgentError("Telegram recusou o envio. Confira o bot e o ID da conversa.")


def descobrir_id(config: dict):
    token = token_do_bot(config)
    desafio = "estudo-" + secrets.token_hex(6)
    print("Na conversa privada com o bot, envie exatamente esta mensagem:")
    print(desafio)
    input("Depois de enviar, pressione Enter aqui. ")
    dados = post("Telegram", f"https://api.telegram.org/bot{token}/getUpdates",
                 {"timeout": 0, "allowed_updates": ["message"]})
    for evento in reversed(dados.get("result", [])):
        mensagem = evento.get("message", {})
        chat = mensagem.get("chat", {})
        if mensagem.get("text") == desafio and chat.get("type") == "private":
            print(f"TELEGRAM_CHAT_ID={chat['id']}")
            return
    raise AgentError("Código não encontrado. Confira o bot e repita o comando chat-id.")
