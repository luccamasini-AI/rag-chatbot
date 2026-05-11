import tempfile
from pathlib import Path
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from src.models.collection import CollectionCreateRequest, CollectionListResponse, UploadResponse
from src.core.interfaces import IVectorDBService
from src.core.dependencies import get_vector_db_service
from src.core.logger import logger

router = APIRouter(prefix="/collections", tags=["collections"])

@router.get("", response_model=CollectionListResponse)
def list_collections(
    qdrant: IVectorDBService = Depends(get_vector_db_service),
) -> CollectionListResponse:
    logger.info("Listando coleções...")
    return CollectionListResponse(collections=qdrant.list_collections())

@router.post("", response_model=CollectionListResponse, status_code=201)
def create_collection(
    req: CollectionCreateRequest,
    qdrant: IVectorDBService = Depends(get_vector_db_service),
) -> CollectionListResponse:
    logger.info(f"Requisição para criar coleção: {req.name}")
    if qdrant.collection_exists(req.name):
        raise HTTPException(status_code=409, detail="Coleção já existe.")
    qdrant.create_collection(req.name, vector_size=req.vector_size)
    return CollectionListResponse(collections=qdrant.list_collections())

@router.post("/{name}/documents", response_model=UploadResponse)
async def upload_document(
    name: str,
    file: UploadFile = File(...),
    qdrant: IVectorDBService = Depends(get_vector_db_service),
) -> UploadResponse:
    logger.info(f"Recebido upload de documento para coleção {name}")
    if not qdrant.collection_exists(name):
        raise HTTPException(status_code=404, detail="Coleção não encontrada.")

    suffix = Path(file.filename or "").suffix
    contents = await file.read()
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(contents)
        tmp_path = tmp.name
    try:
        chunks = qdrant.upload_file(name, tmp_path)
    finally:
        Path(tmp_path).unlink(missing_ok=True)

    return UploadResponse(collection=name, chunks=chunks)
