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