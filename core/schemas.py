from functools import lru_cache
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, TypeAdapter, model_validator

CAMINHO_YAML = Path(__file__).resolve().parents[1] / "data" / "frameworks.yaml"


class Framework(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str
    nome: str
    campos: tuple[str, ...]
    quando_usar: str
    exemplos: tuple[str, ...]


class Pergunta(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str
    texto: str
    obrigatoria: bool


class SaidaPrompt(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    area: str
    objetivo: str
    framework: str
    motivo: str
    perguntas: list[Pergunta]


class Esclarecimento(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    mensagem: str


class RespostaFase1(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    tipo: Literal["analise", "esclarecimento", "orientacao"]
    analise: SaidaPrompt | None = None
    esclarecimento: Esclarecimento | None = None
    orientacao: str | None = None

    @model_validator(mode="after")
    def validar_resposta(self) -> "RespostaFase1":
        
        campos = ("analise", "esclarecimento", "orientacao")
        preenchidos = [c for c in campos if getattr(self, c) is not None]
        if preenchidos != [self.tipo]:
            raise ValueError("Preencha somente o campo correspondente ao tipo.")
        return self


class RespostaFase2(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    tipo: Literal["prompt", "esclarecimento"]
    prompt: str | None = None
    esclarecimento: Esclarecimento | None = None

    @model_validator(mode="after")
    def validar_resposta(self) -> "RespostaFase2":
        if (self.prompt is not None) == (self.esclarecimento is not None):
            raise ValueError("Informe exatamente um dos campos de resposta.")
        if (self.tipo == "prompt") != (self.prompt is not None):
            raise ValueError("Tipo de resposta incompatível com os campos.")
        return self


@lru_cache
def carregar_frameworks() -> tuple[Framework, ...]:

    dados = yaml.safe_load(CAMINHO_YAML.read_text(encoding="utf-8"))

    return TypeAdapter(tuple[Framework, ...]).validate_python(dados["frameworks"])
