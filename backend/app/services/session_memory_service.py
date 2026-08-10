from typing import Literal

from sqlalchemy.orm import Session

from app.repositories.chat_message_repository import ChatMessageRepository

MessageRole = Literal["user", "assistant"]


class SessionMemoryService:
    def __init__(self, session: Session) -> None:
        self.repository = ChatMessageRepository(session)

    def save_message(
        self,
        session_id: str,
        role: MessageRole,
        content: str,
    ) -> int:
        normalized_session_id = session_id.strip()
        normalized_content = content.strip()

        if not normalized_session_id:
            raise ValueError("Session ID cannot be empty.")

        if not normalized_content:
            raise ValueError("Message content cannot be empty.")

        message = self.repository.save_message(
            session_id=normalized_session_id,
            role=role,
            content=normalized_content,
        )

        return message.id

    def get_recent_messages(
        self,
        session_id: str,
        limit: int,
    ) -> list[dict[str, str | int]]:
        normalized_session_id = session_id.strip()

        if not normalized_session_id:
            raise ValueError("Session ID cannot be empty.")

        if limit < 1:
            raise ValueError("Message limit must be greater than zero.")

        messages = self.repository.get_recent_messages(
            session_id=normalized_session_id,
            limit=limit,
        )

        return [
            {
                "id": message.id,
                "session_id": message.session_id,
                "role": message.role,
                "content": message.content,
                "created_at": message.created_at,
            }
            for message in messages
        ]