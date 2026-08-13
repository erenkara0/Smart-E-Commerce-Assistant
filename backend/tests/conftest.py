import hashlib
import os
import tempfile
from collections.abc import Generator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


TEST_TEMP_DIR = tempfile.TemporaryDirectory()
TEST_DATABASE_PATH = Path(TEST_TEMP_DIR.name) / "test.db"

os.environ["APP_ENV"] = "testing"
os.environ["SQLITE_DB_PATH"] = str(TEST_DATABASE_PATH)
os.environ["CORS_ALLOWED_ORIGINS"] = '["http://testserver"]'
os.environ["CORS_ALLOW_CREDENTIALS"] = "false"

from app.db.base import Base  # noqa: E402
from app.db.session import engine  # noqa: E402
from app.main import app  # noqa: E402
from app.core.config import settings  # noqa: E402
from app.services import chroma_client_service  # noqa: E402
from app.services import (  # noqa: E402
    vector_store_service as vector_store_service_module,
)


@pytest.fixture(scope="session")
def client() -> Generator[TestClient, None, None]:
    Base.metadata.create_all(engine)

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        Base.metadata.drop_all(engine)
        engine.dispose()


FAKE_EMBEDDING_DIMENSIONS = 128
TEST_RETRIEVAL_SCORE_THRESHOLD = 0.05


def build_fake_embedding_vector(text: str) -> list[float]:
    vector = [0.0] * FAKE_EMBEDDING_DIMENSIONS

    for word in text.lower().split():
        digest = hashlib.sha256(word.encode("utf-8")).digest()
        index = (
            int.from_bytes(digest[:2], "big")
            % FAKE_EMBEDDING_DIMENSIONS
        )
        vector[index] = 1.0

    norm = sum(value * value for value in vector) ** 0.5

    if norm == 0:
        return vector

    return [value / norm for value in vector]


def fake_generate_embeddings(
    texts: list[str],
) -> list[list[float]]:
    return [
        build_fake_embedding_vector(text)
        for text in texts
        if text and text.strip()
    ]


@pytest.fixture(autouse=True)
def isolate_vector_store(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> Generator[None, None, None]:
    monkeypatch.setattr(
        settings,
        "chroma_db_path",
        str(tmp_path / "chroma_test"),
    )
    monkeypatch.setattr(
        settings,
        "retrieval_score_threshold",
        TEST_RETRIEVAL_SCORE_THRESHOLD,
    )
    monkeypatch.setattr(
        vector_store_service_module,
        "generate_embeddings",
        fake_generate_embeddings,
    )

    chroma_client_service.get_chroma_client.cache_clear()

    yield

    chroma_client_service.get_chroma_client.cache_clear()