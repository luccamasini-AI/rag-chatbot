from functools import lru_cache

from fastapi import Depends

from src.core.interfaces import ILLMService, IVectorDBService
from src.services.chat_service import ChatService
from src.services.openai_service import OpenAIService
from src.services.qdrant_service import QdrantService


@lru_cache
def get_llm_service() -> ILLMService:
    """Retorna uma instância Singleton do serviço de LLM."""
    return OpenAIService()


@lru_cache
def get_vector_db_service(
    llm_service: ILLMService = Depends(get_llm_service),
) -> IVectorDBService:
    """Retorna uma instância Singleton do serviço de Vector DB."""
    return QdrantService(llm_service=llm_service)


def get_chat_service(
    llm_service: ILLMService = Depends(get_llm_service),
    vector_db_service: IVectorDBService = Depends(get_vector_db_service),
) -> ChatService:
    """Retorna uma nova instância do serviço de Chat orquestrador."""
    return ChatService(llm_service=llm_service, vector_db_service=vector_db_service)
