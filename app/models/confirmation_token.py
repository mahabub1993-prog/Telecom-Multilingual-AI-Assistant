
from datetime import datetime

from sqlalchemy import DateTime, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class ConfirmationToken(Base):
    """
    Database model for short-lived complaint confirmation tokens.

    Only the SHA-256 hash of the original token is stored.
    Compatible with PostgreSQL and SQLite.
    """

    __tablename__ = "confirmation_tokens"

    # SHA-256 hash of the original confirmation token
    token_hash: Mapped[str] = mapped_column(
        String(64),
        primary_key=True,
    )

    # Complaint details bound to this token
    phone_number: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    category: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    # Token lifecycle timestamps
    issued_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    # A single explicitly named index for token expiration lookup
    __table_args__ = (
        Index(
            "ix_confirmation_tokens_expires_at",
            "expires_at",
        ),
    )

    def __repr__(self) -> str:
        return "<ConfirmationToken(secure_hash_stored=True)>"
