"""SQLAlchemy data models."""

from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import DateTime, Numeric, String, Text, func
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Base class for all persisted CloudPilot models."""


class ArchitectureRequest(Base):
    """A user's requirements for an AWS architecture recommendation."""

    __tablename__ = "architecture_requests"

    id: Mapped[UUID] = mapped_column(PostgresUUID(as_uuid=True), primary_key=True, default=uuid4)
    application_description: Mapped[str] = mapped_column(Text, nullable=False)
    expected_monthly_users: Mapped[int | None] = mapped_column(nullable=True)
    monthly_budget_usd: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    data_sensitivity: Mapped[str] = mapped_column(String(40), nullable=False, default="unspecified")
    recommendation: Mapped[str | None] = mapped_column(Text, nullable=True)
    recommendation_model_id: Mapped[str | None] = mapped_column(String(200), nullable=True)
    recommendation_generated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
