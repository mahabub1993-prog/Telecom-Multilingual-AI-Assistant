
from datetime import datetime, timezone

from sqlalchemy import (
    DateTime,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Complaint(Base):
    """
    SQLAlchemy database model for telecom customer complaints.

    Compatible with SQLite and PostgreSQL.
    """

    __tablename__ = "complaints"

    # --------------------------------------------------------
    # Primary Key
    # --------------------------------------------------------

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    # --------------------------------------------------------
    # Complaint Reference
    # --------------------------------------------------------

    reference_id: Mapped[str] = mapped_column(
        String(20),
        unique=True,
        nullable=False,
        index=True,
    )

    # --------------------------------------------------------
    # Customer Information
    # --------------------------------------------------------

    phone_number: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        index=True,
    )

    # --------------------------------------------------------
    # Complaint Details
    # --------------------------------------------------------

    category: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    # --------------------------------------------------------
    # Complaint Status
    # --------------------------------------------------------

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="submitted",
        server_default="submitted",
    )

    # --------------------------------------------------------
    # Timestamps
    # --------------------------------------------------------

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    # --------------------------------------------------------
    # Database Indexes
    # --------------------------------------------------------

    __table_args__ = (
        Index(
            "ix_complaints_phone_created",
            "phone_number",
            "created_at",
        ),
    )

    # --------------------------------------------------------
    # Serialization
    # --------------------------------------------------------

    def to_dict(self) -> dict:
        """
        Convert database complaint record into API-friendly format.
        """

        return {
            "reference_id": self.reference_id,
            "phone_number": self.phone_number,
            "category": self.category,
            "description": self.description,
            "status": self.status,
            "created_at": (
                self.created_at.isoformat()
                if self.created_at is not None
                else None
            ),
        }

    def __repr__(self) -> str:
        return (
            f"<Complaint("
            f"reference_id={self.reference_id!r}, "
            f"status={self.status!r}"
            f")>"
        )
