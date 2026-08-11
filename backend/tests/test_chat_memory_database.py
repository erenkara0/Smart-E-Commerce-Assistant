from app.repositories.chat_message_repository import ChatMessageRepository
from app.services.session_memory_service import SessionMemoryService


def test_save_message_persists_message(
    client,
) -> None:
    from app.db.session import SessionLocal

    with SessionLocal() as session:
        service = SessionMemoryService(session)

        message_id = service.save_message(
            session_id="database-test-session",
            role="user",
            content="Test mesajı",
        )

        assert message_id > 0

        repository = ChatMessageRepository(session)
        messages = repository.get_recent_messages(
            session_id="database-test-session",
            limit=10,
        )

        assert len(messages) == 1
        assert messages[0].content == "Test mesajı"
        assert messages[0].role == "user"
        assert messages[0].session_id == "database-test-session"


def test_recent_messages_are_returned_in_chronological_order(
    client,
) -> None:
    from app.db.session import SessionLocal

    with SessionLocal() as session:
        service = SessionMemoryService(session)

        service.save_message(
            session_id="order-test-session",
            role="user",
            content="İlk mesaj",
        )
        service.save_message(
            session_id="order-test-session",
            role="assistant",
            content="İlk cevap",
        )
        service.save_message(
            session_id="order-test-session",
            role="user",
            content="İkinci mesaj",
        )

        messages = service.get_recent_messages(
            session_id="order-test-session",
            limit=10,
        )

        assert len(messages) == 3

        assert messages[0]["content"] == "İlk mesaj"
        assert messages[1]["content"] == "İlk cevap"
        assert messages[2]["content"] == "İkinci mesaj"


def test_recent_messages_respect_limit(
    client,
) -> None:
    from app.db.session import SessionLocal

    with SessionLocal() as session:
        service = SessionMemoryService(session)

        for index in range(5):
            service.save_message(
                session_id="limit-test-session",
                role="user",
                content=f"Mesaj {index + 1}",
            )

        messages = service.get_recent_messages(
            session_id="limit-test-session",
            limit=2,
        )

        assert len(messages) == 2
        assert messages[0]["content"] == "Mesaj 4"
        assert messages[1]["content"] == "Mesaj 5"


def test_messages_from_different_sessions_are_isolated(
    client,
) -> None:
    from app.db.session import SessionLocal

    with SessionLocal() as session:
        service = SessionMemoryService(session)

        service.save_message(
            session_id="session-a",
            role="user",
            content="A mesajı",
        )
        service.save_message(
            session_id="session-b",
            role="user",
            content="B mesajı",
        )

        messages = service.get_recent_messages(
            session_id="session-a",
            limit=10,
        )

        assert len(messages) == 1
        assert messages[0]["content"] == "A mesajı"
        assert messages[0]["session_id"] == "session-a"


def test_empty_session_id_is_rejected(
    client,
) -> None:
    from app.db.session import SessionLocal

    with SessionLocal() as session:
        service = SessionMemoryService(session)

        try:
            service.save_message(
                session_id="   ",
                role="user",
                content="Test",
            )
        except ValueError as exc:
            assert str(exc) == "Session ID cannot be empty."
        else:
            raise AssertionError(
                "Expected ValueError for empty session ID."
            )


def test_empty_message_content_is_rejected(
    client,
) -> None:
    from app.db.session import SessionLocal

    with SessionLocal() as session:
        service = SessionMemoryService(session)

        try:
            service.save_message(
                session_id="validation-session",
                role="user",
                content="   ",
            )
        except ValueError as exc:
            assert str(exc) == "Message content cannot be empty."
        else:
            raise AssertionError(
                "Expected ValueError for empty message content."
            )