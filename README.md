# HAL

Arquiteto de prompts. Você escreve um pedido simples e o HAL devolve
um prompt estruturado, pronto para copiar em GPT, Claude, Gemini e outros.

App online: https://halarchitect.streamlit.app/

## O que faz

- Recebe a área de atuação e o pedido a ser refinado.
- Identifica as lacunas e faz perguntas objetivas (obrigatórias e opcionais).
- Escolhe frameworks e monta o prompt final com a estrutura deles.
- Não executa a tarefa do pedido: apenas refina e estrutura prompts.

## Aviso de uso

- O app entra em repouso após 12 horas sem acesso. Para reativar, abra o
  link e clique no botão da tela de repouso (leva alguns segundos).
- O link é público: qualquer pessoa pode usá-lo e consumir a cota.

## Limitações conhecidas

- O histórico da barra lateral fica só na sessão e some ao recarregar.
- Prompt já estruturado colado em um chat novo faz a IA perguntar de novo
  (use "Não tenho essa informação no momento").
- Ao juntar prompts, a IA pode pedir um esclarecimento extra.
- Um prompt refeito pode variar as sugestões.
- A resposta do usuário aparece colada à pergunta na tela.
- Algumas respostas da IA saem sem acentos.

## Como rodar localmente

Requisitos: Python 3.11 ou superior e uma chave do Google AI Studio.

```bash
# Clona o repositório e entra na pasta
git clone <https://github.com/FelpsMF/HAL.git>
cd prompt-refiner

# Cria e ativa o ambiente virtual (Windows com bash)
python -m venv .venv
source .venv/Scripts/activate

# Instala as dependências
pip install -r requirements.txt

# Cria o .env a partir do exemplo e preencha a GEMINI_API_KEY
cp .env.example .env

# Inicia o app
streamlit run app.py
```

## Estrutura de pastas

```
prompt-refiner/
├── app.py              # Interface Streamlit
├── core/
│   ├── llm.py          # Conexão com o Gemini e retry
│   ├── prompts.py      # Prompts de sistema das Fases 1 e 2
│   ├── schemas.py      # Modelos Pydantic e leitura do YAML
│   └── refinador.py    # Funções das Fases 1 e 2
├── data/
│   └── frameworks.yaml # Frameworks de engenharia de prompt
├── docs/
│   ├── requisitos.md
│   └── decisoes.md
├── tests/              # Testes com pytest
├── CHANGELOG.md
├── .env.example        # Modelo do .env (sem a chave)
├── pyproject.toml      # Ruff, mypy e pytest
└── requirements.txt    # Dependências com versões fixas
```

## Stack

- Python, Streamlit
- Gemini (Google AI Studio) com o SDK google-genai
- Pydantic, PyYAML, python-dotenv
- Ruff, mypy (strict) e pytest

## Autor

[Luiz Felipe](https://github.com/FelpsMF)