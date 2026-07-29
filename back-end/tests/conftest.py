import pytest
from unittest.mock import Mock

from fastapi.testclient import TestClient
from src.main import app
from src.core.interfaces import ILLMService, IVectorDBService
from src.core.dependencies import get_llm_service, get_vector_db_service


@pytest.fixture
def mock_llm_service():
    mock = Mock(spec=ILLMService)
    mock.call_llm.return_value = "Resposta simulada da LLM."
    mock.get_embedding.return_value = [0.1, 0.2, 0.3]
    return mock


@pytest.fixture
def mock_vector_db_service():
    mock = Mock(spec=IVectorDBService)
    mock.list_collections.return_value = ["test_col"]
    mock.collection_exists.return_value = True
    mock.search.return_value = [
        {"id": "1", "score": 0.9, "payload": {"text": "Contexto simulado.", "source": "doc1"}}
    ]
    mock.upload_file.return_value = 1
    return mock


@pytest.fixture
def client(mock_llm_service, mock_vector_db_service):
    app.dependency_overrides[get_llm_service] = lambda: mock_llm_service
    app.dependency_overrides[get_vector_db_service] = lambda: mock_vector_db_service
    yield TestClient(app)
    app.dependency_overrides.clear()
