"""Create chat_messages table.

Revision ID: c4b55c41ba24
Revises: 5f6ac45e5a6c
Create Date: 2026-08-11
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa


revision: str = "c4b55c41ba24"
down_revision: str | Sequence[str] | None = "5f6ac45e5a6c"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "chat_messages",
        sa.Column(
            "id",
            sa.Integer(),
            autoincrement=True,
            nullable=False,
        ),
        sa.Column(
            "session_id",
            sa.String(length=100),
            nullable=False,
        ),
        sa.Column(
            "role",
            sa.String(length=20),
            nullable=False,
        ),
        sa.Column(
            "content",
            sa.Text(),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "role IN ('user', 'assistant')",
            name="ck_chat_messages_role",
        ),
        sa.PrimaryKeyConstraint(
            "id",
            name="pk_chat_messages",
        ),
    )

    op.create_index(
        "ix_chat_messages_session_id_id",
        "chat_messages",
        [
            "session_id",
            "id",
        ],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_chat_messages_session_id_id",
        table_name="chat_messages",
    )

    op.drop_table("chat_messages")
