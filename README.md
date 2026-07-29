# 🤖 Enterprise RAG Chatbot

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688.svg?logo=fastapi)
![Streamlit](https://img.shields.io/badge/Streamlit-1.39-FF4B4B.svg?logo=streamlit)
![Qdrant](https://img.shields.io/badge/Qdrant-Vector_DB-ff5252.svg)
![OpenAI](https://img.shields.io/badge/OpenAI-gpt--4o--mini-412991.svg)
![Docker](https://img.shields.io/badge/Docker-Enabled-2496ED.svg?logo=docker)

Um sistema completo de **Retrieval-Augmented Generation (RAG)** projetado com arquitetura de microsserviços, utilizando **FastAPI** no back-end e **Streamlit** no front-end. O projeto é capaz de ingerir documentos reais em um banco vetorial (Qdrant) e gerar respostas baseadas estritamente no contexto recuperado usando modelos da OpenAI.

## 🏗️ Arquitetura do Sistema

O sistema foi desenhado aplicando rigorosamente princípios **SOLID**, **Injeção de Dependência**, e **Clean Architecture** no back-end.

```mermaid
graph TD
    User([👤 Usuário]) -->|Mensagem| UI[💻 Front-end Streamlit]
    UI -->|POST /chat| API[🚀 Back-end FastAPI]
    
    subgraph Back-end
        API -->|Injeção de Dependência| ChatService[🧠 Chat Service]
        ChatService -->|Pesquisa Semântica| QdrantService[🗄️ IVectorDBService]
        ChatService -->|Geração de Texto| OpenAIService[🤖 ILLMService]
    end
    
    QdrantService <-->|API Rest| Qdrant[(Qdrant Vector DB)]
    OpenAIService <-->|API Rest| OpenAI[(OpenAI gpt-4o-mini)]
```

## ✨ Funcionalidades Profissionais (Portfolio-Ready)

- **Inversão de Dependência (DI):** Uso extensivo do `Depends` do FastAPI e Interfaces Abstratas (`ILLMService`, `IVectorDBService`) para isolamento de provedores.
- **Guard Clauses & Tratamento de Erros:** Interceptação robusta de exceções de rede e rate-limits, convertidos em erros semânticos (HTTP 429, 502) com Logging customizado.
- **Infraestrutura como Código:** Serviço totalmente dockerizado (`Dockerfile` e `docker-compose.yml`), permitindo setup em um único comando.
- **Testes Automatizados (CI):** Suíte de testes unitários com `pytest` e *Mocks*, atrelada a uma esteira de Continuous Integration (GitHub Actions).

## 🚀 Como Executar Localmente

### 1. Back-end e Banco de Dados (Docker)
Crie um arquivo `.env` na pasta `back-end` (use o `.env.example` como base) com a sua `OPENAI_API_KEY`.
```bash
cd back-end
docker-compose up -d --build
```
A API estará viva em `http://localhost:8000`. Acesse `http://localhost:8000/docs` para visualizar o Swagger UI.

### 2. Front-end (Streamlit)
Em um novo terminal, inicie a interface:
```bash
cd front-end
python -m venv .venv
source .venv/bin/activate  # ou .\.venv\Scripts\activate no Windows
pip install -r requirements.txt
streamlit run src/app.py
```

## 📂 Estrutura do Projeto

- `/back-end`: Core da aplicação. Lógica de negócios, rotas, dependências, testes e infraestrutura Docker.
- `/front-end`: Interface do usuário e integração via HTTP Client.
- `/.github/workflows`: Pipeline de CI/CD para execução automática dos testes.
