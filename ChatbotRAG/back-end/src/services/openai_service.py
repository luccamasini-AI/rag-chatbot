import os

from fastapi import HTTPException
import openai

from src.core.interfaces import ILLMService
from src.core.logger import logger

DEFAULT_CHAT_MODEL = "gpt-4o-mini"
DEFAULT_EMBEDDING_MODEL = "text-embedding-3-small"


class OpenAIService(ILLMService):
    def __init__(self, api_key: str | None = None):
        key = api_key or os.getenv("OPENAI_API_KEY")
        if not key:
            logger.error("OPENAI_API_KEY não definida no ambiente.")
            raise RuntimeError(
                "OPENAI_API_KEY não definida. Configure no .env do back-end."
            )
        self.client = openai.OpenAI(api_key=key)

    def call_llm(
        self,
        prompt: str,
        system: str | None = None,
        history: list[dict] | None = None,
    ) -> str:
        messages: list[dict] = []
        if system:
            messages.append({"role": "system", "content": system})
        if history:
            messages.extend(history)
        messages.append({"role": "user", "content": prompt})

        try:
            logger.info(f"Chamando LLM com modelo {DEFAULT_CHAT_MODEL}")
            completion = self.client.chat.completions.create(
                model=DEFAULT_CHAT_MODEL,
                messages=messages,
                temperature=0.7,
            )
            response = completion.choices[0].message.content or ""
            logger.info("Resposta do LLM gerada com sucesso.")
            return response
        except openai.RateLimitError as e:
            logger.error(f"Rate limit atingido na OpenAI: {e}")
            raise HTTPException(status_code=429, detail="Limite de requisições excedido. Tente novamente mais tarde.")
        except openai.APIError as e:
            logger.error(f"Erro na API da OpenAI: {e}")
            raise HTTPException(status_code=502, detail="Erro de comunicação com o provedor de IA.")
        except Exception as e:
            logger.error(f"Erro inesperado ao chamar LLM: {e}")
            raise HTTPException(status_code=500, detail="Erro interno ao gerar resposta.")

    def get_embedding(self, text: str) -> list[float]:
        try:
            result = self.client.embeddings.create(
                model=DEFAULT_EMBEDDING_MODEL, 
                input=text
            )
            return result.data[0].embedding
        except Exception as e:
            logger.error(f"Erro ao gerar embedding: {e}")
            raise HTTPException(status_code=502, detail="Falha ao gerar representação vetorial.")
