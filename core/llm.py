from contextlib import suppress
from functools import lru_cache
from typing import Any, TypeVar

import httpx
from dotenv import load_dotenv
from google import genai
from google.genai import errors, types
from pydantic import BaseModel, ValidationError

load_dotenv()

MODELO = "gemini-3.5-flash-lite"
TENTATIVAS_SDK = 3
TENTATIVAS_JSON = 2
CODIGOS_RETRY = [408, 429, 500, 502, 503, 504]
MENSAGEM_LIMITE = "Limite atingido, tente mais tarde."
MENSAGEM_CONEXAO = "Sem conexão com a internet, verifique sua rede." 
MENSAGEM_JSON = "Resposta inválida do HAL, tente novamente."

M = TypeVar("M", bound=BaseModel)


class ErroLLM(Exception):
    """Falha ao obter resposta utilizável do Gemini."""


def _retry(tentativas: int) -> types.HttpRetryOptions:
    return types.HttpRetryOptions(
        attempts=tentativas, initial_delay=1.0, http_status_codes=CODIGOS_RETRY
    )


@lru_cache
def _cliente() -> genai.Client:
    
    return genai.Client(
        http_options=types.HttpOptions(retry_options=_retry(TENTATIVAS_SDK))
    )


def _gerar(
    sistema: str, entrada: str, *, sem_retry: bool = False, **config: Any
) -> str:
    
    if sem_retry:
        config["http_options"] = types.HttpOptions(retry_options=_retry(1))
    try:
        resposta = _cliente().models.generate_content(
            model=MODELO,
            contents=entrada,
            config=types.GenerateContentConfig(system_instruction=sistema, **config),
        )
    except errors.APIError as exc:
        raise ErroLLM(MENSAGEM_LIMITE) from exc  
    except httpx.TransportError as exc:
        raise ErroLLM(MENSAGEM_CONEXAO) from exc 
    return (resposta.text or "").strip()


def gerar_texto(sistema: str, entrada: str) -> str:
    
    texto = _gerar(sistema, entrada)
    if not texto:
        raise ErroLLM(MENSAGEM_LIMITE)
    return texto


def gerar_json(sistema: str, entrada: str, modelo: type[M]) -> M:
    
    config = {
        "response_mime_type": "application/json",
        "response_json_schema": modelo.model_json_schema(),
    }
    for tentativa in range(TENTATIVAS_JSON):
        texto = _gerar(sistema, entrada, sem_retry=tentativa > 0, **config)
        with suppress(ValidationError):
            return modelo.model_validate_json(texto)
    raise ErroLLM(MENSAGEM_JSON)