import os
import uuid
from pathlib import Path

from fastapi import HTTPException
from pypdf import PdfReader
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams
from qdrant_client.http.exceptions import UnexpectedResponse

from src.core.interfaces import IVectorDBService, ILLMService
from src.core.logger import logger

DEFAULT_VECTOR_SIZE = 1536  # text-embedding-3-small
DEFAULT_DISTANCE = Distance.COSINE
DEFAULT_CHUNK_SIZE = 1000
DEFAULT_CHUNK_OVERLAP = 100
DEFAULT_CLIENT_TIMEOUT = 60


class QdrantService(IVectorDBService):
    def __init__(
        self,
        endpoint: str | None = None,
        api_key: str | None = None,
        llm_service: ILLMService | None = None,
    ):
        url = endpoint or os.getenv("QDRANT_ENDPOINT")
        key = api_key or os.getenv("QDRANT_API_KEY")
        if not url:
            logger.error("QDRANT_ENDPOINT não definida no ambiente.")
            raise RuntimeError(
                "QDRANT_ENDPOINT não definida. Configure no .env do back-end."
            )
        try:
            self.client = QdrantClient(url=url, api_key=key, timeout=DEFAULT_CLIENT_TIMEOUT)
            logger.info(f"QdrantClient inicializado apontando para {url}")
        except Exception as e:
            logger.error(f"Falha ao conectar no Qdrant: {e}")
            raise HTTPException(status_code=502, detail="Erro de conexão com o banco vetorial.")
            
        self.llm_service = llm_service

    def list_collections(self) -> list[str]:
        try:
            colls = self.client.get_collections().collections
            return [c.name for c in colls]
        except Exception as e:
            logger.error(f"Erro ao listar coleções: {e}")
            raise HTTPException(status_code=500, detail="Erro interno ao acessar Qdrant.")

    def collection_exists(self, name: str) -> bool:
        try:
            return self.client.collection_exists(collection_name=name)
        except Exception as e:
            logger.error(f"Erro ao verificar existência da coleção {name}: {e}")
            return False

    def create_collection(
        self,
        name: str,
        vector_size: int = DEFAULT_VECTOR_SIZE,
        distance: Distance = DEFAULT_DISTANCE,
        recreate: bool = False,
    ) -> None:
        try:
            if self.collection_exists(name):
                if not recreate:
                    logger.info(f"Coleção {name} já existe e não será recriada.")
                    return
                self.delete_collection(name)
            
            logger.info(f"Criando coleção {name} (size: {vector_size})")
            self.client.create_collection(
                collection_name=name,
                vectors_config=VectorParams(size=vector_size, distance=distance),
            )
        except Exception as e:
            logger.error(f"Erro ao criar coleção {name}: {e}")
            raise HTTPException(status_code=500, detail="Erro ao criar coleção vetorial.")

    def delete_collection(self, name: str) -> None:
        try:
            self.client.delete_collection(collection_name=name)
            logger.info(f"Coleção {name} deletada com sucesso.")
        except Exception as e:
            logger.error(f"Erro ao deletar coleção {name}: {e}")

    def upsert_points(
        self,
        collection_name: str,
        vectors: list[list[float]],
        payloads: list[dict] | None = None,
        ids: list[str] | None = None,
    ) -> None:
        payloads = payloads or [{} for _ in vectors]
        ids = ids or [str(uuid.uuid4()) for _ in vectors]
        points = [
            PointStruct(id=i, vector=v, payload=p)
            for i, v, p in zip(ids, vectors, payloads)
        ]
        try:
            self.client.upsert(collection_name=collection_name, points=points)
            logger.info(f"Inseridos {len(points)} pontos na coleção {collection_name}")
        except Exception as e:
            logger.error(f"Erro ao inserir pontos na coleção {collection_name}: {e}")
            raise HTTPException(status_code=500, detail="Falha ao indexar documentos no Qdrant.")

    def upload_texts(
        self,
        collection_name: str,
        texts: list[str],
        metadata: list[dict] | None = None,
    ) -> int:
        self._require_llm()
        logger.info(f"Gerando embeddings para {len(texts)} chunks...")
        vectors = [self.llm_service.get_embedding(t) for t in texts]
        payloads: list[dict] = []
        for i, text in enumerate(texts):
            payload: dict = {"text": text}
            if metadata and i < len(metadata):
                payload.update(metadata[i])
            payloads.append(payload)
        self.upsert_points(collection_name, vectors, payloads)
        return len(texts)

    def upload_file(
        self,
        collection_name: str,
        file_path: str,
        chunk_size: int = DEFAULT_CHUNK_SIZE,
        chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
    ) -> int:
        path = Path(file_path)
        logger.info(f"Processando arquivo: {path.name}")
        if path.suffix.lower() == ".pdf":
            chunks, metadata = self._extract_pdf(path, chunk_size, chunk_overlap)
        else:
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                logger.error(f"Erro de decodificação UTF-8 no arquivo {path.name}")
                raise HTTPException(status_code=400, detail="Arquivo não é texto utf-8 válido.")
                
            chunks = self._chunk_text(text, chunk_size, chunk_overlap)
            metadata = [
                {"source": path.name, "chunk_index": i}
                for i in range(len(chunks))
            ]
            
        if not chunks:
            logger.warning("Nenhum texto extraído do arquivo.")
            return 0
            
        return self.upload_texts(collection_name, chunks, metadata)

    def _extract_pdf(
        self, path: Path, chunk_size: int, chunk_overlap: int
    ) -> tuple[list[str], list[dict]]:
        try:
            reader = PdfReader(str(path))
            chunks: list[str] = []
            metadata: list[dict] = []
            for page_num, page in enumerate(reader.pages, start=1):
                page_text = page.extract_text() or ""
                if not page_text.strip():
                    continue
                page_chunks = self._chunk_text(page_text, chunk_size, chunk_overlap)
                for i, chunk in enumerate(page_chunks):
                    chunks.append(chunk)
                    metadata.append(
                        {
                            "source": path.name,
                            "page": page_num,
                            "chunk_index": i,
                        }
                    )
            return chunks, metadata
        except Exception as e:
            logger.error(f"Falha ao ler PDF {path.name}: {e}")
            raise HTTPException(status_code=400, detail="Arquivo PDF corrompido ou ilegível.")

    def search(
        self,
        collection_name: str,
        query: str,
        limit: int = 5,
    ) -> list[dict]:
        self._require_llm()
        try:
            vector = self.llm_service.get_embedding(query)
            result = self.client.query_points(
                collection_name=collection_name,
                query=vector,
                limit=limit,
            )
            return [
                {"id": p.id, "score": p.score, "payload": p.payload}
                for p in result.points
            ]
        except UnexpectedResponse as e:
            if e.status_code == 404:
                logger.error(f"Coleção não encontrada: {collection_name}")
                raise HTTPException(status_code=404, detail=f"Coleção '{collection_name}' não encontrada.")
            raise e
        except Exception as e:
            logger.error(f"Erro ao buscar no Qdrant: {e}")
            raise HTTPException(status_code=500, detail="Erro durante busca vetorial.")

    def _require_llm(self) -> None:
        if self.llm_service is None:
            logger.error("ILLMService não injetado no QdrantService.")
            raise RuntimeError(
                "Serviço de LLM é necessário para gerar embeddings. "
                "Passe llm_service no construtor."
            )

    @staticmethod
    def _chunk_text(text: str, chunk_size: int, overlap: int) -> list[str]:
        if chunk_size <= overlap:
            raise ValueError("chunk_size precisa ser maior que overlap")
        chunks: list[str] = []
        start = 0
        while start < len(text):
            end = start + chunk_size
            chunks.append(text[start:end])
            start = end - overlap
        return [c for c in chunks if c.strip()]
