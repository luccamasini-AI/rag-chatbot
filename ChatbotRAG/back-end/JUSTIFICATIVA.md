# Justificativa Técnica - Atividade Avaliativa

Este documento descreve as decisões arquiteturais tomadas durante a evolução do back-end para a Atividade Avaliativa, visando a entrega de um produto funcional, escalável e dentro dos melhores padrões de engenharia de software (Clean Code e SOLID).

## 1. Escolha do Banco de Dados Vetorial: Qdrant

Optou-se por manter e provisionar o **Qdrant** utilizando um contêiner Docker local (`docker-compose.yml`).
**Justificativa:** 
O Qdrant é um banco de dados vetorial open-source altamente performático, escrito em Rust, que suporta filtragem rica de metadados. O provisionamento via Docker local atende ao Requisito 1 de forma robusta, eliminando custos de nuvem durante o desenvolvimento, mitigando problemas de latência de rede e garantindo que o ambiente seja reprodutível em qualquer máquina através de *Infraestrutura como Código*.

## 2. Escolha do Modelo de Linguagem: OpenAI (gpt-4o-mini & text-embedding-3-small)

Foi mantida a integração com o provedor **OpenAI**, consumindo o LLM `gpt-4o-mini` para chat e o `text-embedding-3-small` para a geração de embeddings (dimensão 1536).
**Justificativa:**
A família `gpt-4o-mini` oferece uma relação custo-benefício insuperável, com uma latência extremamente baixa ideal para aplicações conversacionais. O modelo de embeddings `text-embedding-3-small` é o estado da arte atual para representação densa de textos, garantindo alta precisão na recuperação semântica do RAG. Toda a integração obedece rigidamente à injeção de credenciais via variáveis de ambiente (`.env`), não possuindo "hardcoded secrets".

## 3. Melhorias de Design Implementadas

Para o Requisito 3, foram escolhidas e implementadas 4 frentes de melhoria (superando o mínimo de 3), com base em regras estritas de qualidade:

### Melhoria 1: Injeção de Dependências e Segregação de Interfaces (Interface First)
Foi criado o módulo `src/core/interfaces.py` com as abstrações `ILLMService` e `IVectorDBService`.
**Justificativa:** Isso garante a Inversão de Dependência (Dependency Inversion), tornando o `ChatService` agnóstico ao provedor. No futuro, trocar a OpenAI por Ollama ou Vertex AI exigirá apenas a criação de uma nova classe que assine o contrato, sem tocar na lógica de negócios central.

### Melhoria 2: Tratamento Explícito de Erros e Logging (Observabilidade)
Foi implementado um módulo centralizado em `src/core/logger.py` e adicionados blocos `try/except` explícitos nos serviços.
**Justificativa:** Garantir *Guard Clauses*. Anteriormente, uma falha na API da OpenAI (como Rate Limit) ou no banco derrubaria a aplicação de forma silenciosa ou emitiria um erro 500 genérico. Agora, exceções são capturadas, logadas detalhadamente e convertidas em respostas HTTP semânticas (ex: `429 Too Many Requests` ou `502 Bad Gateway`).

> **Nota de Validação:** A imagem `evidencias/erro_429.png` anexa a este projeto demonstra a aplicação interceptando com sucesso a falha de cota da OpenAI e informando o usuário graciosamente pela interface.

### Melhoria 6: Testes Automatizados (Quality Gate)
Implementação de testes unitários com a biblioteca `pytest` na pasta `tests/`.
**Justificativa:** Toda lógica de negócios e refatoração complexa deve incluir testes ("Quality Gate"). Com o uso das interfaces (Melhoria 1), foi possível criar _mocks_ precisos para o Qdrant e OpenAI, testando a orquestração do RAG no `ChatService` de forma isolada, rápida e determinística.

### Melhoria 7: Infraestrutura como Código (Dockerização)
Criação de `Dockerfile` e `docker-compose.yml`.
**Justificativa:** O empacotamento garante que a API e o Banco Vetorial funcionem em harmonia com um único comando (`docker-compose up`). Isso melhora a experiência de deploy e sela o isolamento do projeto, alinhando-se a práticas modernas de DevOps.
