from uuid import uuid4

from fastapi.testclient import TestClient

from app.api.routes import chat as chat_route


def test_chat_reuses_database_memory_across_requests(
    client: TestClient,
    monkeypatch,
) -> None:
    session_id = f"database-memory-session-{uuid4()}"

    generated_answers = iter(
        [
            "ASUS TUF Gaming A15 önerilebilir.",
            "Evet, ürün stokta bulunmaktadır.",
        ]
    )

    captured_histories: list[list[dict[str, str | int]]] = []

    def capture_conversation_history(
        messages: list[dict[str, str | int]],
    ) -> str:
        captured_histories.append(
            [dict(message) for message in messages]
        )
        return "Test konuşma geçmişi"

    monkeypatch.setattr(
        chat_route,
        "build_conversation_history",
        capture_conversation_history,
    )

    monkeypatch.setattr(
        chat_route,
        "build_retrieval_context",
        lambda session, query: "Test ürün bağlamı",
    )

    monkeypatch.setattr(
        chat_route,
        "generate_chat_completion",
        lambda prompt: next(generated_answers),
    )

    first_response = client.post(
        "/chat",
        json={
            "message": "ASUS laptop önerir misin?",
            "session_id": session_id,
        },
    )

    second_response = client.post(
        "/chat",
        json={
            "message": "Bunun stok durumu nedir?",
            "session_id": session_id,
        },
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 200

    assert len(captured_histories) == 2

    second_request_history = captured_histories[1]

    assert len(second_request_history) == 2

    assert second_request_history[0]["role"] == "user"
    assert (
        second_request_history[0]["content"]
        == "ASUS laptop önerir misin?"
    )

    assert second_request_history[1]["role"] == "assistant"
    assert (
        second_request_history[1]["content"]
        == "ASUS TUF Gaming A15 önerilebilir."
    )

    assert (
        second_response.json()["data"]["session_id"]
        == session_id
    )