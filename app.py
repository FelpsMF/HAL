import base64
import random
from collections.abc import Callable
from pathlib import Path
from typing import Any, TypeVar

import streamlit as st

from core.llm import ErroLLM
from core.refinador import analisar, refinar
from core.schemas import Pergunta, SaidaPrompt, carregar_frameworks

ASSETS = Path(__file__).parent / "assets"
SEM_INFO = "Não tenho essa informação no momento"
T = TypeVar("T")


def _zerar_campos() -> None:

    for chave in list(st.session_state):
        if str(chave).startswith(("resp_", "nao_")):
            del st.session_state[chave]


def _nova() -> dict[str, Any]:
    
    return {"mensagens": [], "historico": [], "analise": None, "framework": None}


def _abrir(conversa: dict[str, Any]) -> None:
    
    st.session_state.update(conversa)
    _zerar_campos()


def _guardar() -> None:
    
    if st.session_state.historico:
        st.session_state.conversas.insert(0, {c: st.session_state[c] for c in _nova()})


def _zerar() -> None:
    
    _guardar()
    _abrir(_nova())


def _reabrir(indice: int) -> None:
    
    conversa = st.session_state.conversas.pop(indice)
    _guardar()
    _abrir(conversa)


def _barra_lateral() -> None:
    
    with st.sidebar:
        st.header("HAL")
        st.button("Nova solicitação", on_click=_zerar)
        for i, conversa in enumerate(st.session_state.conversas):
            st.button(
                conversa["historico"][0][1][:30],
                key=f"conversa_{i}",
                on_click=_reabrir,
                args=(i,),
            )


def _mascote(caminho: Path, largura: int) -> None:
    
    if caminho.is_file():
        dados = base64.b64encode(caminho.read_bytes()).decode()
        tipo = caminho.suffix.lstrip(".gif")
        st.markdown(
            f'<img src="data:image/{tipo};base64,{dados}" width="{largura}">',
            unsafe_allow_html=True,
        )

def _avatar(papel: str) -> str | None:
    
    caminho = ASSETS / f"{papel}.png"
    return str(caminho) if caminho.is_file() else None


def _executar(funcao: Callable[..., T], *args: object) -> T | None:

    espaco = st.empty()
    gifs = list((ASSETS / "spinner").glob("*.gif"))
    if gifs:
        with espaco.container():
            _mascote(random.choice(gifs), 80)
    try:
        return funcao(*args)
    except ErroLLM as erro:
        _mascote(ASSETS / "erro.png", 80)
        st.error(str(erro))
        return None
    finally:
        espaco.empty()

def _prompt_final(texto: str) -> None:
    
    mascote, corpo = st.columns([1, 8])
    with mascote:
        _mascote(ASSETS / "chat.png", 60)
    with corpo:
        st.code(texto, language=None, wrap_lines=True)


def _historico() -> None:
    
    for papel, texto in st.session_state.historico:
        if papel == "codigo":
            _prompt_final(texto)
        else:
            with st.chat_message(papel, avatar=_avatar(papel)):
                st.write(texto)


def _refinar(novas: list[str], id_framework: str, exibicao: str) -> None:
    
    resposta = _executar(refinar, novas, id_framework)
    if resposta is None:
        return
    historico = st.session_state.historico
    historico.append(("user", exibicao))
    st.session_state.update(mensagens=novas, analise=None, framework=None)
    if resposta.prompt:
        historico.append(("codigo", resposta.prompt))
        st.session_state.mensagens = [*novas, f"Prompt gerado: {resposta.prompt}"]
        st.session_state.framework = id_framework
    elif resposta.esclarecimento:
        mensagem = resposta.esclarecimento.mensagem
        historico.append(("assistant", mensagem))
    
        st.session_state.mensagens = [*novas, f"Pergunta da IA: {mensagem}"]
        st.session_state.framework = id_framework
    st.rerun()

def _campo(pergunta: Pergunta) -> str | None:
    
    caixa = st.container()
    nao_sei = pergunta.obrigatoria and st.checkbox(SEM_INFO, key=f"nao_{pergunta.id}")
    resposta = caixa.text_input(
        pergunta.texto, key=f"resp_{pergunta.id}", disabled=nao_sei
    ).strip()
    if nao_sei:
        resposta = SEM_INFO
    if resposta:
        return f"{pergunta.texto}: {resposta}"
    return None if pergunta.obrigatoria else ""


def _seletor(analise: SaidaPrompt) -> str:
    
    frameworks = {f.id: f for f in carregar_frameworks()}
    ids = list(frameworks)
    dica = "\n\n".join(f"{f.id}: {f.quando_usar}" for f in frameworks.values())
    escolhido = (
        st.selectbox(
            "Framework escolhido para o prompt",
            ids,
            index=ids.index(analise.framework),
            help=dica,
        )
        or analise.framework
    )
    padrao = escolhido == analise.framework
    st.caption(analise.motivo if padrao else frameworks[escolhido].quando_usar)
    return escolhido


def _enviar(analise: SaidaPrompt, id_framework: str, linhas: list[str | None]) -> None:
    
    if None in linhas:
        st.warning("Responda as obrigatórias ou marque a opção sem informação.")
        return
    respostas = [linha for linha in linhas if linha]
    novas = [
        *st.session_state.mensagens,
        f"Área: {analise.area}",
        f"Objetivo: {analise.objetivo}",
        *respostas,
    ]
    _refinar(novas, id_framework, "\n".join(respostas) or "Sem respostas adicionais.")


def _formulario(analise: SaidaPrompt) -> None:
    
    with st.chat_message("assistant", avatar=_avatar("assistant")):
        st.write(f"**Área:** {analise.area}")
        st.write(f"**Objetivo:** {analise.objetivo}")
        id_framework = _seletor(analise)
        linhas = [_campo(p) for p in analise.perguntas]
        if st.button("Gerar prompt"):
            _enviar(analise, id_framework, linhas)

def _analisar(novas: list[str], texto: str) -> None:
    
    resposta = _executar(analisar, novas)
    if resposta is None:
        return
    historico = st.session_state.historico
    historico.append(("user", texto))
    if resposta.orientacao:
        historico.append(("assistant", resposta.orientacao))
    else:
        st.session_state.mensagens = novas
        st.session_state.analise = resposta.analise
        _zerar_campos()
        if resposta.esclarecimento:
            mensagem = resposta.esclarecimento.mensagem
            historico.append(("assistant", mensagem))

            st.session_state.mensagens = [*novas, f"Pergunta da IA: {mensagem}"]
    st.rerun()


def _entrada(texto: str) -> None:
    
    with st.chat_message("user", avatar=_avatar("user")):
        st.write(texto)
    novas = [*st.session_state.mensagens, texto]
    if st.session_state.framework:
        _refinar(novas, st.session_state.framework, texto)
    else:
        _analisar(novas, texto)


def main() -> None:
    
    st.set_page_config(page_title="HAL", page_icon=_avatar("page_icon"),
    layout="centered")
    if "conversas" not in st.session_state:
        st.session_state.conversas = []
        _abrir(_nova())
    historico = st.session_state.historico
    if not historico:
        st.title("Olá! O que vamos refinar hoje?")
    _historico()
    if st.session_state.analise:
        _formulario(st.session_state.analise)
    _barra_lateral()
    texto = st.chat_input("Área de atuação + o prompt a ser refinado")
    if texto:
        _entrada(texto)


main()