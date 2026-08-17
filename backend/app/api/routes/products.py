from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_database_session
from app.schemas.product import (
    ProductListResponse,
    ProductListResponseData,
    ProductSearchResponse,
    ProductSearchResponseData,
)
from app.services.chroma_client_service import ChromaClientError
from app.services.openai_client import OpenAIServiceError
from app.services.product_query_service import (
    get_active_products,
)
from app.services.product_vector_index_service import (
    search_database_products,
)


router = APIRouter(
    prefix="/products",
    tags=["Products"],
)


@router.get(
    "",
    response_model=ProductListResponse,
)
def list_products(
    session: Annotated[
        Session,
        Depends(get_database_session),
    ],
) -> ProductListResponse:
    products = get_active_products(session)

    return ProductListResponse(
        success=True,
        message="Products listed successfully",
        data=ProductListResponseData(
            products=products,
            total=len(products),
        ),
    )


@router.get(
    "/search",
    response_model=ProductSearchResponse,
)
def search_products(
    query: str = Query(
        ...,
        min_length=1,
        max_length=200,
    ),
    limit: int = Query(
        5,
        ge=1,
        le=10,
    ),
) -> ProductSearchResponse:
    try:
        results = search_database_products(
            query=query,
            limit=limit,
        )
    except (OpenAIServiceError, ChromaClientError) as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Product search is temporarily unavailable.",
        ) from exc

    return ProductSearchResponse(
        success=True,
        message="Product search completed successfully",
        data=ProductSearchResponseData(
            query=query,
            results=results,
            total=len(results),
        ),
    )