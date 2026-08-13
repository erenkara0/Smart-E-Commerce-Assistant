from app.core.config import settings
from app.services.chroma_client_service import get_product_collection
from app.services.embedding_service import generate_embeddings


class ChromaVectorStoreService:
    def build_index(
        self,
        ids: list[str],
        documents: list[str],
    ) -> int:
        collection = get_product_collection()

        existing = collection.get(include=[])
        existing_ids = existing["ids"]

        if existing_ids:
            collection.delete(ids=existing_ids)

        if not ids:
            return 0

        embeddings = generate_embeddings(documents)

        collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
        )

        return len(ids)

    def search(
        self,
        query: str,
        limit: int = 5,
    ) -> list[dict[str, str | float]]:
        normalized_query = query.strip()

        if not normalized_query:
            return []

        collection = get_product_collection()
        indexed_count = collection.count()

        if indexed_count == 0:
            return []

        query_embeddings = generate_embeddings([normalized_query])

        if not query_embeddings:
            return []

        results = collection.query(
            query_embeddings=query_embeddings,
            n_results=min(limit, indexed_count),
        )

        documents = (results.get("documents") or [[]])[0]
        distances = (results.get("distances") or [[]])[0]

        scored_results: list[dict[str, str | float]] = []

        for document, distance in zip(documents, distances):
            similarity = max(0.0, 1.0 - distance)

            if similarity < settings.retrieval_score_threshold:
                continue

            scored_results.append(
                {
                    "document": document,
                    "score": round(similarity, 4),
                }
            )

        return scored_results

    def clear(self) -> None:
        collection = get_product_collection()
        existing_ids = collection.get(include=[])["ids"]

        if existing_ids:
            collection.delete(ids=existing_ids)


vector_store_service = ChromaVectorStoreService()