## Iteração 1 - Configuração e início do Banco de dados
- Ambiente virtual, Git e .gitignore antes do primeiro commit.
- Estrutura de pastas do projeto.
- requirements.txt com as dependências iniciais.
- Ruff, mypy e pytest configurados no pyproject.toml.
- .env.example com GEMINI_API_KEY vazio.
- data/frameworks.yaml com 8 frameworks.
- Documentação inicial em docs/ e neste arquivo.

## Iteração 2 - Banco de dados
- Revisão do texto de quando_usar em data/frameworks.yaml.
- Novo campo exemplos em cada framework, com contextos reais de uso.
- Modelo Framework imutável e carregar_frameworks() em core/schemas.py.
- Campos desconhecidos no YAML geram erro (extra="forbid").
- Teste que carrega o YAML e confirma 8 frameworks.
- Decisão sobre LiteLLM e instructor registrada em docs/decisoes.md.

## Iteração 3 - Back end

### Adicionado
- core/llm.py: conexão com o Gemini (google-genai), retry do SDK
  para erros de rede e limite, e retry próprio para JSON inválido.
- core/schemas.py: modelos Pergunta, SaidaPrompt, Esclarecimento,
  RespostaFase1 e RespostaFase2.
- core/prompts.py: prompts de sistema das Fases 1 e 2.
- core/refinador.py: funções analisar (Fase 1) e refinar (Fase 2).

### Alterado
- RespostaFase1 ganhou o tipo "orientacao" e o campo orientacao.
- Fase 1 passou a separar dúvidas sobre a ferramenta, pedidos de
  criação e assuntos fora do escopo.
- Fase 2 passou a marcar com "(sugestão)" o que a IA acrescenta.

### Corrigido
- SaidaPrompt.perguntas: de list[str] para list[Pergunta].
- Fase 1 recusava perguntas sobre a própria ferramenta.

### Validação
- Testes manuais no Python interativo, com a API real.
- JSON inválido não ocorreu, então o instructor não foi reavaliado.

## Iteração 4 - Front end

- app.py (Streamlit) na raiz, com chat, formulário dinâmico e botão "Gerar prompt"
- Estado em st.session_state: mensagens, historico, analise, framework e conversas
- Barra lateral com "HAL", botão "Nova solicitação" e conversas da sessão
- Histórico só na sessão: some ao atualizar a página (decisão mantida)
- Fase 1 trata analise, esclarecimento e orientacao
- Checkbox "Não tenho essa informação no momento" desabilita o campo na hora
- Campo de texto liberado depois do prompt final, para ajustes com contexto acumulado
- SaidaPrompt ganha o campo motivo (schemas.py)
- Fase 1 pede o motivo do framework em até 15 palavras (prompts.py)
- Seletor de framework em selectbox, com dica (id e quando_usar) e legenda
- Tela inicial com saudação "Olá! O que vamos refinar hoje?"
- Ícones do usuário e do HAL em assets/, usados só se o arquivo existir
- Ícone da aba do navegador via page_icon
- Mascotes (chat, erro e spinner) em HTML com base64, para o GIF animar
- ola.gif não é mais usado na tela inicial
- Sem st.logo e sem troca de fonte (padrão do Streamlit)

## Iteração 5 - Testes

### Corrigido
- app.py: a pergunta da IA entra no contexto como "Pergunta da IA: ..."
  (antes, o esclarecimento da contradição entrava em loop).
- app.py: após gerar o prompt, o framework é mantido na sessão, então uma
  nova mensagem vai para a Fase 2 sem novo formulário.
- app.py: o prompt gerado entra no contexto como "Prompt gerado: ...".

### Ajustado (core/prompts.py)
- Fase 1: contradição entre critérios gera esclarecimento; a resposta do
  usuário resolve aquele ponto.
- Fase 2: "(sugestão)" em todo item que não veio do usuário, por alternativa.
- Fase 2: cada campo em nova linha e uma etapa por linha.
- Fase 2: falta de informação vira [INFORMAÇÃO PENDENTE], nunca pergunta.
- Fase 2: linhas "Prompt gerado:" são a base de ajustes e junções.

### Testes
- 14 pedidos executados pelo app; pytest segue com 1 passed.

### Limitações aceitas
- Prompt colado em chat novo: a Fase 1 pergunta de novo.
- Acentos ausentes em algumas respostas da IA.
- Ao juntar prompts, a IA pode pedir esclarecimento extra.
- Prompt refeito a partir dos requisitos pode variar as sugestões.

## Iteração 6 - Publicação

- Deploy no Streamlit Community Cloud (branch main, arquivo app.py).
- App publicado em https://halarchitect.streamlit.app/.
- Versões fixadas no requirements.txt com pip freeze.
- GEMINI_API_KEY cadastrada em Secrets da plataforma, fora do GitHub.
- App testado online com sucesso.