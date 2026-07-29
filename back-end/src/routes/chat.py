from fastapi import APIRouter, Depends

from src.models.chat import ChatRequest, ChatResponse
from src.services.chat_service import ChatService
from src.core.dependencies import get_chat_service
from src.core.logger import logger

router = APIRouter(prefix="/chat", tags=["chat"])

@router.post("", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    chat_service: ChatService = Depends(get_chat_service)
) -> ChatResponse:
    logger.info(f"Nova requisição de chat recebida. Coleção: {request.collection}")
    history = [m.model_dump() for m in request.history]
    response_text = chat_service.generate_response(
        request.message,
        collection=request.collection,
        history=history,
    )
    return ChatResponse(response=response_text)
