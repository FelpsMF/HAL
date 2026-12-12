- Interface: Streamlit.
- Provedor de IA: Gemini via Google AI Studio (outros descartados por ora).
- Validação do JSON da IA: Pydantic.
- Dados: YAML em data/frameworks.yaml (poucos dados, fáceis de editar).
- Qualidade: Ruff (lint e formato), mypy (tipos), pytest (testes).
- Lógica isolada em core/, independente da interface.

## Iteração 1 - Configuração

- Interface: Streamlit. Django foi descartado.
- IA: Gemini (Google AI Studio), com o SDK oficial google-genai.
  Outros provedores descartados por ora.
- LiteLLM não implementado por ora.
- Validação de dados: Pydantic. Chave da API em .env, lida com
  python-dotenv.
- Qualidade de código: Ruff (line-length 88, regras E, F, I, UP, B),
  mypy em modo strict (files = app.py e core) e pytest
  (pythonpath = raiz, testpaths = tests).
- Python: o plano previa 3.11+, o ambiente atual é 3.14.2 no Windows.
  O Ruff segue com alvo py311.
- Dependências sem versão fixa no requirements.txt durante o
  desenvolvimento. As versões são fixadas com pip freeze na
  publicação.
- .gitignore criado antes do primeiro commit, com .venv/, .env e os
  caches. O .env.example, com GEMINI_API_KEY vazio, pode ir ao GitHub.
- Estrutura enxuta: sem __init__.py, e nenhum arquivo ou pasta novo
  sem validação.
- Commits pequenos por assunto, no padrão "tipo: descrição".
  README polido só no final e CHANGELOG a cada iteração.

## Iteração 2 - Banco de dados

- Frameworks em data/frameworks.yaml: 8 mantidos, sem adicionar outros
  por ora. Um novo framework entra só editando o YAML, sem mexer no
  código.
- Os frameworks servem apenas para a estrutura do prompt final, não
  para gerar perguntas. A IA escolhe lendo "quando_usar" e "exemplos".
- "quando_usar" reescrito para diferenciar RTF, TAG e PCRT, que eram
  os mais parecidos.
- Campo "exemplos" criado, com 4 contextos reais por framework. São
  descrições curtas de situações, não prompts prontos.
- Nenhum framework é padrão formal: os autores expandem as letras de
  formas diferentes. Foram mantidas as definições do projeto. O PCRT
  também aparece como PTCF (guia do Google).
- Modelo Framework imutável (frozen=True) e com extra="forbid".
  Campo desconhecido, ausente ou de tipo errado gera erro na hora.
- Campos e exemplos como tuplas, para manter a imutabilidade.
- A leitura do YAML fica dentro do schemas.py, sem arquivo à parte.
- carregar_frameworks() usa yaml.safe_load, validação da lista
  inteira com TypeAdapter e lru_cache. Nenhum nome de framework fixo
  no código.
- O caminho do YAML é montado a partir do próprio arquivo
  (Path(__file__).resolve().parents[1]), e não do diretório de
  execução.
- Teste: test_carrega_8_frameworks. Ao adicionar um framework no fim
  do projeto, atualizar esse número.

## Iteração 3 - Back end

- Tipo "orientacao": responde dúvidas sobre a ferramenta e sobre
  Engenharia de Prompt. Usa campo str simples, sem classe nova.
- Recusa de assuntos fora do escopo: sai como "orientacao". O tipo
  "esclarecimento" fica só para pedir mais dados do pedido.
- Mensagem fixa de recusa, sem o trecho "e não converso", nas duas
  fases. O modelo cortava o final da frase.
- Sugestões da Fase 2: marcadas com "(sugestão)" dentro do próprio
  prompt, sem campo novo no schema. Acréscimos estruturais (assíncrono,
  modularidade, instruções de instalação) ficam sem marca por escolha.
- refinador.py não trata o tipo da resposta: quem decide o fluxo é
  o app.py, na etapa do Front end.
- instructor: não implementado. Nenhum JSON inválido nos testes.
- lru_cache mantido em schemas.py e llm.py. A troca por cache e o
  uso de Self nos validadores foram dispensados (ganho só estético).
- Testes do Back end feitos no Python interativo. O único teste
  automatizado continua sendo test_carrega_8_frameworks.

## Iteração 4 - Front end

- Histórico sem persistência: gravar em disco misturaria usuários na publicação
  e levantaria questões de privacidade; fica como melhoria futura
- Campo de texto sem bloqueio após o prompt final: permite ajustes (ex.: trocar
  uma tecnologia por outra); "Nova solicitação" serve para mudar de assunto
- Formulário sem st.form: o checkbox precisa desabilitar o campo na hora
- Framework: a IA explica o motivo em uma frase (reverte a regra anterior)
- Dica do seletor mostra só o quando_usar; os exemplos do YAML ficam só para a IA
- Mascotes em HTML com base64: o st.image não animava GIF neste ambiente
- unsafe_allow_html usado só com arquivos de assets/, nunca com texto do usuário
- Sem st.logo e sem troca de fonte: nada novo além do combinado
- ola.gif fora da tela inicial; o arquivo pode ficar em assets/ sem uso
- Perguntas da IA: avaliar na Etapa 5 (10 a 15 pedidos); se faltar, ajustar só o prompt

## Iteração 5 - Testes
- Testes manuais pelo app.py, sem arquivo de teste novo.
- Ajustes feitos só no texto dos prompts, exceto 3 linhas no app.py.
- Contexto enviado ao modelo: pedido, respostas, "Pergunta da IA:" e
  "Prompt gerado:". O histórico exibido na tela não vai ao modelo.
- Regra de contradição: resolvida pela resposta do usuário ao esclarecimento.
- Regra de sugestão: "(sugestão)" em tudo que o usuário não informou;
  informação pendente usa marcador, sem "(sugestão)".
- Regra de formatação: campos em nova linha, uma etapa por linha.
- Sugestões mantidas por decisão do usuário.

## Iteração 6 - Publicação

- Plataforma: Streamlit Community Cloud, por exigir a menor configuração.
- Alternativa descartada por ora: Hugging Face Spaces (usar se o repouso incomodar).
- Versões fixadas com pip freeze, para o deploy reproduzir o ambiente local.
- Chave da API: segredo da plataforma (Secrets), nunca no GitHub.
- Repouso: app sem acesso por 12 horas hiberna; reativa pelo botão da tela de repouso.
- Não há plano pago para manter o app sempre ligado.
- Link público: qualquer pessoa pode usar e consumir a cota do Gemini.
- Histórico da barra lateral fica só na sessão e some ao recarregar a página.