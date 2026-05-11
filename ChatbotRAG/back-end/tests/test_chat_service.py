import pytest

from src.services.chat_service import ChatService


def test_generate_response_empty_message(mock_llm_service, mock_vector_db_service):
    service = ChatService(llm_service=mock_llm_service, vector_db_service=mock_vector_db_service)
    resp = service.generate_response("")
    assert resp == "Por favor, envie uma mensagem válida."
    mock_llm_service.call_llm.assert_not_called()


def test_generate_response_without_collection(mock_llm_service, mock_vector_db_service):
    service = ChatService(llm_service=mock_llm_service, vector_db_service=mock_vector_db_service)
    resp = service.generate_response("Olá")
    assert resp == "Resposta simulada da LLM."
    mock_llm_service.call_llm.assert_called_once()
    mock_vector_db_service.search.assert_not_called()


def test_generate_response_with_collection(mock_llm_service, mock_vector_db_service):
    service = ChatService(llm_service=mock_llm_service, vector_db_service=mock_vector_db_service)
    resp = service.generate_response("Qual o procedimento?", collection="docs_rh")
    
    assert resp == "Resposta simulada da LLM."
    mock_vector_db_service.search.assert_called_once_with("docs_rh", "Qual o procedimento?", limit=4)
    mock_llm_service.call_llm.assert_called_once()
    
    # Check if context was injected
    call_kwargs = mock_llm_service.call_llm.call_args[1]
    assert "Contexto simulado." in call_kwargs["prompt"]
