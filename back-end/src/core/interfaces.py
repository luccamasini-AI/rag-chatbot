from abc import ABC, abstractmethod


class ILLMService(ABC):
    @abstractmethod
    def call_llm(
        self,
        prompt: str,
        system: str | None = None,
        history: list[dict] | None = None,
    ) -> str:
        """Gera uma resposta conversacional usando o modelo de linguagem."""
        pass

    @abstractmethod
    def get_embedding(self, text: str) -> list[float]:
        """Gera um embedding (vetor) para o texto fornecido."""
        pass


class IVectorDBService(ABC):
    @abstractmethod
    def list_collections(self) -> list[str]:
        """Lista todas as coleções do banco vetorial."""
        pass

    @abstractmethod
    def collection_exists(self, name: str) -> bool:
        """Verifica se uma coleção existe."""
        pass

    @abstractmethod
    def create_collection(self, name: str, vector_size: int) -> None:
        """Cria uma nova coleção no banco vetorial."""
        pass

    @abstractmethod
    def upload_file(self, collection_name: str, file_path: str) -> int:
        """Faz o upload de um arquivo para a coleção, retornando o número de chunks."""
        pass

    @abstractmethod
    def search(self, collection_name: str, query: str, limit: int = 5) -> list[dict]:
        """Busca os textos mais similares à query."""
        pass
