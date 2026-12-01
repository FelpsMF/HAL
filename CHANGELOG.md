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