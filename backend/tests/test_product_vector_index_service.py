from collections.abc import Generator
from decimal import Decimal
from pathlib import Path

import pytest
from sqlalchemy.orm import Session

from app.db.base import Base
from app.db.session import create_database_engine
from app.models import ProductModel
from app.services.chroma_client_service import get_product_collection
from app.services.product_vector_index_service import (
    refresh_product_vector_index,
    search_database_products,
)


def build_product_model(
    product_id: str,
    sku: str,
    name: str,
    *,
    is_active: bool = True,
) -> ProductModel:
    return ProductModel(
        product_id=product_id,
        sku=sku,
        name=name,
        category="Laptop",
        brand="Test Brand",
        price=Decimal("24999.99"),
        currency="TRY",
        description=(
            "Database-backed vector search test product."
        ),
        features=[
            "16 GB RAM",
            "512 GB SSD",
        ],
        stock=10,
        rating=Decimal("4.50"),
        image_url=None,
        product_url=None,
        is_active=is_active,
    )


@pytest.fixture()
def db_session(
    tmp_path: Path,
) -> Generator[Session, None, None]:
    database_path = (
        tmp_path / "product_vector_index.db"
    )
    database_url = (
        f"sqlite+pysqlite:///{database_path.as_posix()}"
    )

    engine = create_database_engine(database_url)
    Base.metadata.create_all(engine)

    with Session(
        bind=engine,
        expire_on_commit=False,
    ) as session:
        yield session

    Base.metadata.drop_all(engine)
    engine.dispose()


def test_empty_database_creates_empty_index(
    db_session: Session,
) -> None:
    indexed_count = refresh_product_vector_index(
        db_session
    )

    assert indexed_count == 0
    assert get_product_collection().count() == 0


def test_refresh_indexes_only_active_products(
    db_session: Session,
) -> None:
    db_session.add_all(
        [
            build_product_model(
                product_id="prd-003",
                sku="SKU-003",
                name="Third Active Laptop",
            ),
            build_product_model(
                product_id="prd-001",
                sku="SKU-001",
                name="First Active Laptop",
            ),
            build_product_model(
                product_id="prd-002",
                sku="SKU-002",
                name="Inactive Laptop",
                is_active=False,
            ),
        ]
    )
    db_session.commit()

    indexed_count = refresh_product_vector_index(
        db_session
    )

    assert indexed_count == 2
    assert get_product_collection().count() == 2

    indexed_ids = get_product_collection().get(
        include=[]
    )["ids"]

    assert sorted(indexed_ids) == ["prd-001", "prd-003"]


def test_rebuilding_index_does_not_duplicate_documents(
    db_session: Session,
) -> None:
    db_session.add(
        build_product_model(
            product_id="prd-001",
            sku="SKU-001",
            name="Reusable Index Laptop",
        )
    )
    db_session.commit()

    first_count = refresh_product_vector_index(
        db_session
    )
    second_count = refresh_product_vector_index(
        db_session
    )

    assert first_count == 1
    assert second_count == 1
    assert get_product_collection().count() == 1


def test_search_returns_matching_active_product(
    db_session: Session,
) -> None:
    db_session.add_all(
        [
            build_product_model(
                product_id="prd-001",
                sku="SKU-001",
                name="Falcon Gaming Laptop",
            ),
            build_product_model(
                product_id="prd-002",
                sku="SKU-002",
                name="Office Notebook",
            ),
            build_product_model(
                product_id="prd-003",
                sku="SKU-003",
                name="Falcon Inactive Laptop",
                is_active=False,
            ),
        ]
    )
    db_session.commit()

    refresh_product_vector_index(db_session)

    results = search_database_products(
        query="Falcon",
        limit=5,
    )

    assert len(results) == 1
    assert "Falcon Gaming Laptop" in str(
        results[0]["document"]
    )
    assert "Falcon Inactive Laptop" not in str(
        results[0]["document"]
    )
    assert float(results[0]["score"]) > 0