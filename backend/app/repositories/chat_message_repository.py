from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.chat_message import ChatMessageModel


class ChatMessageRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def save_message(
        self,
        session_id: str,
        role: str,
        content: str,
    ) -> ChatMessageModel:
        message = ChatMessageModel(
            session_id=session_id,
            role=role,
            content=content,
        )

        self.session.add(message)
        self.session.commit()
        self.session.refresh(message)

        return message

    def get_recent_messages(
        self,
        session_id: str,
        limit: int,
    ) -> list[ChatMessageModel]:
        statement = (
            select(ChatMessageModel)
            .where(ChatMessageModel.session_id == session_id)
            .order_by(ChatMessageModel.id.desc())
            .limit(limit)
        )

        messages = self.session.scalars(statement).all()

        return list(reversed(messages))