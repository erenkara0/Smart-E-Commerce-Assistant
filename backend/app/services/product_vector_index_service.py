from sqlalchemy.orm import Session

from app.services.product_document_builder import (
    build_product_documents,
)
from app.services.product_query_service import (
    get_active_products,
)
from app.services.vector_store_service import (
    vector_store_service,
)


def refresh_product_vector_index(
    session: Session,
) -> int:
    products = get_active_products(session)
    documents = build_product_documents(products)
    product_ids = [product.id for product in products]

    return vector_store_service.build_index(
        ids=product_ids,
        documents=documents,
    )


def search_database_products(
    query: str,
    limit: int = 5,
) -> list[dict[str, str | float]]:
    return vector_store_service.search(
        query=query,
        limit=limit,
    )