"""Conversa efêmera. Nenhum arquivo do projeto do usuário é enviado automaticamente."""

import re

from .api import content, generate
from .config import AgentError, free_key

AJUDA = """Faça uma pergunta ou use:
  /revisar            cole o código e termine com /fim em uma linha
  /projeto <ideia>    divida um projeto em entregas diárias
  /entrevista <tema>  pratique uma pergunta por vez
  /limpar             esqueça o contexto da conversa
  /sair               encerre a sessão"""


def preparar(texto: str) -> str:
    comando, _, assunto = texto.partition(" ")
    if comando == "/revisar":
        print("Cole um trecho anonimizado. Termine com /fim ou cancele com /cancelar.")
        linhas = []
        while True:
            linha = input()
            if linha.strip() == "/cancelar":
                return ""
            if linha.strip() == "/fim":
                break
            linhas.append(linha)
        codigo = "\n".join(linhas)
        if not codigo.strip():
            return ""
        return ("Revise o código abaixo. Priorize bugs e riscos. Indique uma correção "
                "mínima com justificativa e um teste de regressão.\n" + codigo)
    if comando == "/projeto":
        return ("Planeje um projeto de portfólio com MVP, arquitetura e tarefas diárias "
                "de 60 minutos com critério de conclusão. Ideia: " + (assunto or "API de pedidos"))
    if comando == "/entrevista":
        return ("Simule uma entrevista técnica. Faça uma pergunta por vez, aguarde "
                "minha resposta e depois dê feedback. Tema: " + (assunto or "Java júnior"))
    return texto


def chat(config: dict):
    chave = free_key(config)
    contexto = []
    print("O Gemini Free pode usar as mensagens para melhorar seus produtos.")
    print("Não cole segredos, dados pessoais nem código confidencial.")
    print(AJUDA)
    while True:
        entrada = input("\nVocê > ").strip()
        if entrada == "/sair":
            return
        if entrada == "/limpar":
            contexto.clear()
            print("Contexto local apagado.")
            continue
        if entrada == "/ajuda":
            print(AJUDA)
            continue
        pedido = preparar(entrada)
        if not pedido:
            continue
        if len(pedido) > 12000:
            print("Envie um trecho menor, com até 12 mil caracteres.")
            continue
        if any(config.get(k) and config[k] in pedido
               for k in ("GEMINI_API_KEY", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID")):
            print("Encontrei uma credencial ou ID configurado. Remova antes de enviar.")
            continue
        mensagem = content("user", pedido)
        try:
            resposta = generate(chave, [*contexto, mensagem])
        except AgentError as exc:
            print(f"Erro: {exc}")
            continue
        # Evite sequências de controle de terminal vindas do modelo.
        resposta = re.sub(r"[\x00-\x08\x0b-\x1f\x7f-\x9f]", "", resposta)
        print("\nMentor >", resposta)
        contexto.extend([mensagem, content("model", resposta)])
        contexto = contexto[-8:]
