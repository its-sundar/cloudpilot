"""API request and response schemas."""

from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ArchitectureRequestCreate(BaseModel):
    application_description: str = Field(min_length=20, max_length=10_000)
    expected_monthly_users: int | None = Field(default=None, ge=1, le=1_000_000_000)
    monthly_budget_usd: Decimal | None = Field(default=None, gt=0, le=10_000_000)
    data_sensitivity: str = Field(default="unspecified", pattern="^(unspecified|public|internal|sensitive)$")


class ArchitectureRequestRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    application_description: str
    expected_monthly_users: int | None
    monthly_budget_usd: Decimal | None
    data_sensitivity: str
    created_at: datetime


class RecommendationGenerate(BaseModel):
    allow_external_processing: bool = Field(
        default=False,
        description=(
            "Set true to send this brief to Amazon Bedrock for generation. "
            "The brief is processed by AWS outside this local app."
        ),
    )


class RecommendationRead(BaseModel):
    request_id: UUID
    recommendation: str
    model_id: str
    generated_at: datetime
