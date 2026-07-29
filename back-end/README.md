# ProjetoAI — Back-end (FastAPI + Qdrant + OpenAI)

Este é o componente back-end do ChatbotRAG, responsável pela orquestração do RAG, integração com banco de dados vetorial e chamadas a modelos de linguagem.

## Requisitos

- Docker e Docker Compose (Recomendado)
- Python 3.11+ (Se rodar local sem Docker)
- Chave de API da OpenAI (`OPENAI_API_KEY`)

## Configuração

Crie um arquivo `.env` na raiz da pasta `back-end/` com as seguintes variáveis:

```env
OPENAI_API_KEY=sk-sua_chave_aqui
QDRANT_ENDPOINT=http://qdrant:6333
# Ou http://localhost:6333 se rodar o python localmente fora do docker
```

## Como Rodar (via Docker Compose - Recomendado)

A forma mais fácil de rodar a API e o banco de dados Qdrant juntos é usando o Docker:

```bash
cd back-end
docker-compose up -d --build
```
A API estará disponível em `http://localhost:8000`. A documentação Swagger pode ser acessada em `http://localhost:8000/docs`.

## Como Rodar (Desenvolvimento Local sem Docker da API)

1. Suba apenas o Qdrant:
```bash
docker-compose up -d qdrant
```
2. Instale as dependências:
```bash
python -m venv .venv
source .venv/bin/activate  # ou .venv\Scripts\activate no Windows
pip install -r requirements.txt
```
3. Rode o servidor:
```bash
uvicorn src.main:app --reload --port 8000
```

## Testes Automatizados

O projeto possui testes unitários e de integração (Quality Gate). Para rodá-los:

```bash
pytest tests/ -v
```

## Arquitetura e Melhorias

O projeto foi refatorado utilizando os princípios de *Clean Code*, *Injeção de Dependências* e *Single Responsibility*. Consulte o arquivo [JUSTIFICATIVA.md](JUSTIFICATIVA.md) para o racional detalhado das escolhas arquiteturais.
