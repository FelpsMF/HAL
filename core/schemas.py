from functools import lru_cache
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, TypeAdapter

CAMINHO_YAML = Path(__file__).resolve().parents[1] / "data" / "frameworks.yaml"


class Framework(BaseModel):
    
    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str
    nome: str
    campos: tuple[str, ...]
    quando_usar: str
    exemplos: tuple[str, ...]


@lru_cache
def carregar_frameworks() -> tuple[Framework, ...]:
    
    dados = yaml.safe_load(CAMINHO_YAML.read_text(encoding="utf-8"))
    
    return TypeAdapter(tuple[Framework, ...]).validate_python(dados["frameworks"])