"""Escolha das aulas e persistência sem guardar mensagens ou identificadores pessoais."""

import hashlib
import json
import os
import re
import sys
import unicodedata
from dataclasses import asdict, dataclass, field
from datetime import date
from pathlib import Path

from .api import content, generate
from .config import AgentError, free_key
from .trilha import RESERVA, TRILHA, Aula

CAMPOS = tuple(Aula.__annotations__)
AREAS = (
    "concorrência na JVM", "modelagem de domínio", "Spring MVC", "PostgreSQL",
    "testes de integração", "autorização", "observabilidade", "sistemas distribuídos",
    "automação de entrega", "avaliação de IA em Java",
)
CENARIOS = (
    "picos de tráfego", "falha parcial", "evolução do esquema", "recuperação de falhas",
    "diagnóstico de latência", "compatibilidade de versões", "limites de recursos",
)


def identificador(titulo: str) -> str:
    texto = unicodedata.normalize("NFKD", titulo.casefold())
    normalizado = "".join(c for c in texto if c.isalnum())
    return hashlib.sha256(normalizado.encode()).hexdigest()


@dataclass
class Historico:
    ultima_data: str = ""
    temas: list[str] = field(default_factory=list)

    @classmethod
    def ler(cls, arquivo: Path):
        try:
            obj = cls(**json.loads(arquivo.read_text(encoding="utf-8")))
            if date.fromisoformat(obj.ultima_data).isoformat() != obj.ultima_data:
                raise ValueError
            if not isinstance(obj.temas, list) or not obj.temas:
                raise ValueError
            if len(set(obj.temas)) != len(obj.temas) or not all(
                re.fullmatch("[0-9a-f]{64}", tema) for tema in obj.temas
            ):
                raise ValueError
            return obj
        except FileNotFoundError:
            return cls()
        except (ValueError, TypeError):
            raise AgentError("Histórico inválido. Restaure a última versão antes de enviar.") from None

    def registrar(self, arquivo: Path, hoje: date, aula: Aula):
        self.ultima_data = hoje.isoformat()
        self.temas.append(identificador(aula.titulo))
        temporario = arquivo.with_suffix(".tmp")
        temporario.write_text(json.dumps(asdict(self), indent=2) + "\n", encoding="utf-8")
        os.replace(temporario, arquivo)


def nivel(dia: int) -> str:
    if dia <= 9:
        return "Intermediário"
    if dia <= 18:
        return "Intermediário aplicado"
    if dia <= 30:
        return "Avançado"
    return "Avançado · desafios de arquitetura"


def formatar(aula: Aula, dia: int) -> str:
    texto = (
        f"📚 Dia {dia:02} · {aula.titulo}\n{nivel(dia)} · 60 min\n\n"
        f"💡 Conceito · 10 min\n{aula.conceito}\n\n"
        f"💻 Exemplo de código\n{aula.codigo}\n\n"
        f"🧩 Exercício · 20 min\n{aula.exercicio}\n\n"
        f"🛠 Portfólio · 30 min\n{aula.projeto}"
    )
    if len(texto.encode("utf-16-le")) // 2 > 4096:
        raise AgentError("A aula excedeu o limite de uma mensagem no Telegram.")
    return texto


def gerar_aula(chave: str, base: Aula | None, historico: Historico) -> Aula:
    dia = len(historico.temas) + 1
    objetivo = (
        f"Dia {dia}, nível {nivel(dia)}. Trilha para construir uma API de pedidos em Java 21 "
        "e Spring Boot. Devolva título curto, conceito em linguagem simples com analogia ou "
        "erro comum (10 min), exemplo de código correto, exercício verificável (20 min) e um "
        "incremento pequeno de portfólio (30 min). Use texto puro, até 2300 caracteres no "
        "total, sem Markdown ou links. Não use dados pessoais. "
    )
    if base:
        objetivo += (
            "Aprofunde esta aula sem mudar seu título, tecnologias ou entregável. "
            "Preserve a sequência do projeto e inclua uma forma de validar o resultado. "
            + json.dumps(asdict(base), ensure_ascii=False)
        )
    else:
        i = dia - len(TRILHA) - 1
        objetivo += (
            f"Proponha um conceito técnico novo em {AREAS[i % len(AREAS)]} "
            f"no cenário de {CENARIOS[(i // len(AREAS)) % len(CENARIOS)]}. "
            f"Ciclo avançado {1 + i // (len(AREAS) * len(CENARIOS))}. "
            "Aumente a complexidade com o ciclo, sem aumentar o tempo. Evite os temas: "
            + ", ".join(a.titulo for a in TRILHA + RESERVA)
        )

    raw = generate(chave, [content("user", objetivo)], fields=CAMPOS)
    try:
        dados = json.loads(raw)
        if not all(isinstance(dados[k], str) and dados[k].strip() for k in CAMPOS):
            raise ValueError
        aula = Aula(**{k: dados[k].strip() for k in CAMPOS})
        if base and aula.titulo != base.titulo:
            raise ValueError
        if len(aula.titulo) > 100 or not any(c.isalpha() for c in aula.titulo):
            raise ValueError
        tema = identificador(aula.titulo)
        if tema in historico.temas or any(tema == identificador(a.titulo) for a in RESERVA):
            raise ValueError
        formatar(aula, dia)
        return aula
    except (ValueError, KeyError, TypeError):
        raise AgentError("O Gemini gerou uma aula inválida ou um tema repetido.") from None


def escolher(historico: Historico, config: dict, *, simular: bool) -> Aula:
    usados = set(historico.temas)
    base = next((a for a in TRILHA if identificador(a.titulo) not in usados), None)
    if not simular:
        try:
            return gerar_aula(free_key(config), base, historico)
        except AgentError as exc:
            print(f"Aviso: {exc} Buscando aula local.", file=sys.stderr)
    if base:
        return base
    for aula in RESERVA:
        if identificador(aula.titulo) not in usados:
            return aula
    raise AgentError(
        "Aulas locais esgotadas. Confira a cota Free do Gemini ou amplie a trilha. "
        "Nenhum tema foi repetido."
    )
