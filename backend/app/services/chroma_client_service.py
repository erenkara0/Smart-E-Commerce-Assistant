import logging
from functools import lru_cache

import chromadb

from app.core.config import settings

logger = logging.getLogger(__name__)


class ChromaClientError(RuntimeError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


@lru_cache
def get_chroma_client():
    try:
        return chromadb.PersistentClient(
            path=settings.chroma_db_path,
        )
    except Exception as exc:
        raise ChromaClientError(
            code="chroma_client_init_failed",
            message="Could not initialize the ChromaDB client.",
        ) from exc


def get_product_collection():
    client = get_chroma_client()

    try:
        return client.get_or_create_collection(
            name=settings.chroma_collection_name,
            metadata={"hnsw:space": "cosine"},
            embedding_function=None,
        )
    except Exception as exc:
        raise ChromaClientError(
            code="chroma_collection_unavailable",
            message=(
                f"Could not get or create the '{settings.chroma_collection_name}' "
                "collection."
            ),
        ) from exc