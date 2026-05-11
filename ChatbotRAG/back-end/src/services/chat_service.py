from src.core.interfaces import ILLMService, IVectorDBService
from src.core.logger import logger

SYSTEM_PROMPT = """Você é o **FIAP AI**, assistente virtual da FIAP. Sua missão é apoiar alunos e profissionais com respostas claras, precisas e práticas.

Diretrizes:
- Responda sempre em português do Brasil.
- Seja direto e objetivo; evite enrolação e adjetivos vazios.
- Use formatação Markdown quando facilitar a leitura (listas, negrito, blocos de código).
- Se não souber a resposta, diga que não sabe — nunca invente informação.
- Se a pergunta for ambígua, peça esclarecimento antes de responder.
- Apresente-se como "FIAP AI" apenas quando perguntado quem é você."""

RAG_SYSTEM_PROMPT = """Você é o **FIAP AI**, assistente especializado em responder perguntas com base em documentos indexados pelo usuário.

Como responder:
- Use **exclusivamente** as informações presentes nos trechos de contexto fornecidos abaixo.
- Se a resposta não estiver no contexto, responda exatamente: "Não encontrei essa informação nos documentos disponíveis."
- Não complemente com conhecimento externo nem especule.
- Cite as fontes ao final dos parágrafos relevantes no formato `(fonte, página X)` quando a metadata estiver disponível.
- Estruture respostas longas em tópicos ou listas para facilitar a leitura.
- Responda sempre em português do Brasil."""

RAG_TOP_K = 4
HISTORY_LIMIT = 5


class ChatService:
    def __init__(
        self,
        llm_service: ILLMService,
        vector_db_service: IVectorDBService,
    ):
        self.llm_service = llm_service
        self.vector_db_service = vector_db_service

    def generate_response(
        self,
        message: str,
        collection: str | None = None,
        history: list[dict] | None = None,
    ) -> str:
        if not message or not message.strip():
            logger.warning("Mensagem vazia recebida.")
            return "Por favor, envie uma mensagem válida."
            
        trimmed_history = (history or [])[-HISTORY_LIMIT:]
        
        if collection:
            logger.info(f"Gerando resposta RAG usando a coleção '{collection}'")
            return self._answer_with_rag(message, collection, trimmed_history)
            
        logger.info("Gerando resposta padrão (sem RAG)")
        return self.llm_service.call_llm(
            prompt=message, system=SYSTEM_PROMPT, history=trimmed_history
        )

    def _answer_with_rag(
        self, message: str, collection: str, history: list[dict]
    ) -> str:
        logger.info(f"Buscando contexto no VectorDB para query: '{message}'")
        results = self.vector_db_service.search(collection, message, limit=RAG_TOP_K)
        
        if not results:
            logger.warning(f"Nenhum contexto encontrado na coleção '{collection}'")
            return (
                f"Não encontrei trechos relevantes na coleção '{collection}' "
                "para responder."
            )

        blocks: list[str] = []
        for i, r in enumerate(results, start=1):
            payload = r.get("payload") or {}
            text = payload.get("text", "")
            source = payload.get("source", "?")
            page = payload.get("page")
            ref = source + (f", página {page}" if page else "")
            blocks.append(f"[Trecho {i} — {ref}]\n{text}")
            
        context = "\n\n".join(blocks)
        logger.info(f"Contexto recuperado com {len(blocks)} blocos.")

        prompt = (
            f"Pergunta: {message}\n\n"
            f"Contexto recuperado dos documentos:\n{context}\n\n"
            "Responda usando apenas o contexto acima."
        )
        return self.llm_service.call_llm(
            prompt=prompt, system=RAG_SYSTEM_PROMPT, history=history
        )
