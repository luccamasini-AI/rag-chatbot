def test_chat_route_no_collection(client):
    response = client.post("/chat", json={"message": "Olá", "history": []})
    assert response.status_code == 200
    assert response.json() == {"response": "Resposta simulada da LLM."}


def test_list_collections(client):
    response = client.get("/collections")
    assert response.status_code == 200
    assert response.json() == {"collections": ["test_col"]}


def test_create_collection_already_exists(client, mock_vector_db_service):
    mock_vector_db_service.collection_exists.return_value = True
    response = client.post("/collections", json={"name": "test_col", "vector_size": 1536})
    assert response.status_code == 409
    assert response.json()["detail"] == "Coleção já existe."


def test_create_collection_success(client, mock_vector_db_service):
    mock_vector_db_service.collection_exists.return_value = False
    response = client.post("/collections", json={"name": "new_col", "vector_size": 1536})
    assert response.status_code == 201
    mock_vector_db_service.create_collection.assert_called_once_with("new_col", vector_size=1536)
