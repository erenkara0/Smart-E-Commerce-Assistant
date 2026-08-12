from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    BadRequestError,
    InternalServerError,
    OpenAIError,
    PermissionDeniedError,
    RateLimitError,
)

from app.core.config import settings
from app.services.openai_client import (
    OpenAIServiceError,
    create_openai_client,
)


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    non_empty_texts = [text for text in texts if text and text.strip()]

    if not non_empty_texts:
        return []

    client = create_openai_client()

    try:
        response = client.embeddings.create(
            model=settings.openai_embedding_model,
            input=non_empty_texts,
        )
    except AuthenticationError as exc:
        raise OpenAIServiceError(
            code="authentication_error",
            message="OpenAI authentication failed.",
        ) from exc
    except PermissionDeniedError as exc:
        raise OpenAIServiceError(
            code="permission_denied",
            message="OpenAI request permission was denied.",
        ) from exc
    except RateLimitError as exc:
        raise OpenAIServiceError(
            code="rate_limit",
            message="OpenAI rate limit was exceeded.",
        ) from exc
    except APITimeoutError as exc:
        raise OpenAIServiceError(
            code="timeout",
            message="OpenAI embedding request timed out.",
        ) from exc
    except APIConnectionError as exc:
        raise OpenAIServiceError(
            code="connection_error",
            message="OpenAI service could not be reached.",
        ) from exc
    except BadRequestError as exc:
        raise OpenAIServiceError(
            code="bad_request",
            message="OpenAI rejected the embedding request.",
        ) from exc
    except InternalServerError as exc:
        raise OpenAIServiceError(
            code="server_error",
            message="OpenAI service returned a server error.",
        ) from exc
    except APIStatusError as exc:
        raise OpenAIServiceError(
            code="api_status_error",
            message=f"OpenAI request failed with status {exc.status_code}.",
        ) from exc
    except OpenAIError as exc:
        raise OpenAIServiceError(
            code="unknown_openai_error",
            message="An unexpected OpenAI error occurred while generating embeddings.",
        ) from exc

    embeddings_by_index = sorted(
        response.data,
        key=lambda item: item.index,
    )

    return [item.embedding for item in embeddings_by_index]


def generate_embedding(text: str) -> list[float]:
    embeddings = generate_embeddings([text])

    if not embeddings:
        raise OpenAIServiceError(
            code="empty_embedding_input",
            message="Cannot generate an embedding for empty text.",
        )

    return embeddings[0]