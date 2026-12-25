from datetime import date, datetime
from pathlib import Path

from .config import ROOT, AgentError, settings, timezone
from .estudo import Historico, escolher, formatar
from .telegram import destino, enviar


def diario(*, simular: bool, arquivo: Path = ROOT / ".estado" / "historico.json",
           hoje: date | None = None):
    hoje = hoje or datetime.now(timezone()).date()
    historico = Historico.ler(arquivo)
    if not simular and historico.ultima_data >= hoje.isoformat():
        print("Já existe uma entrega nesta data ou em data posterior. Sem reenvio.")
        return
    config = {} if simular else settings()
    if not simular:
        token, chat_id = destino(config)
        arquivo.parent.mkdir(parents=True, exist_ok=True)
    aula = escolher(historico, config, simular=simular)
    texto = formatar(aula, len(historico.temas) + 1)
    if simular:
        print("Simulação local da próxima aula · sem rede ou gravação\n")
        print(texto)
        return
    enviar(token, chat_id, texto)
    try:
        historico.registrar(arquivo, hoje, aula)
    except OSError:
        raise AgentError(
            "Telegram confirmou o envio, mas o histórico não foi salvo. "
            "Corrija o armazenamento antes de repetir."
        ) from None
    print(f"Aula {len(historico.temas)} entregue e registrada.")
