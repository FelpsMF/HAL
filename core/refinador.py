from core.llm import ErroLLM, gerar_json
from core.prompts import PROMPT_FASE_1, PROMPT_FASE_2
from core.schemas import Framework, RespostaFase1, RespostaFase2, carregar_frameworks


def _texto_frameworks() -> str:

    return "\n".join(
        f"- id: {f.id} | campos: {', '.join(f.campos)} | "
        f"quando usar: {f.quando_usar} | exemplos: {'; '.join(f.exemplos)}"
        for f in carregar_frameworks()
    )


def _contexto(mensagens: list[str]) -> str:

    return "\n".join(f"{i}. {m}" for i, m in enumerate(mensagens, 1))


def _buscar_framework(id_framework: str) -> Framework:

    for framework in carregar_frameworks():
        if framework.id == id_framework:
            return framework
    raise ErroLLM("A IA escolheu um framework não cadastrado.")


def analisar(mensagens: list[str]) -> RespostaFase1:

    sistema = PROMPT_FASE_1.format(frameworks=_texto_frameworks())
    resposta = gerar_json(sistema, _contexto(mensagens), RespostaFase1)
    if resposta.analise:
        _buscar_framework(resposta.analise.framework)
    return resposta


def refinar(mensagens: list[str], id_framework: str) -> RespostaFase2:

    framework = _buscar_framework(id_framework)
    campos = f"{framework.nome}: {', '.join(framework.campos)}"
    sistema = PROMPT_FASE_2.format(framework=campos)
    return gerar_json(sistema, _contexto(mensagens), RespostaFase2)
