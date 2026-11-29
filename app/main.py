"""CloudPilot HTTP API."""

from datetime import UTC, datetime
import logging
from pathlib import Path
from uuid import UUID

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.ai import BotoCoreError, ClientError, generate_recommendation
from app.config import settings
from app.database import database_is_ready, get_session
from app.models import ArchitectureRequest
from app.schemas import (
    ArchitectureRequestCreate,
    ArchitectureRequestRead,
    RecommendationGenerate,
    RecommendationRead,
)

app = FastAPI(
    title="CloudPilot API",
    description="An AI copilot for grounded AWS architecture recommendations.",
    version="0.1.0",
)
logger = logging.getLogger(__name__)


@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    """Serve the local CloudPilot browser interface."""
    return FileResponse(Path(__file__).parent / "static" / "index.html")


@app.get("/health/live", tags=["health"])
def liveness() -> dict[str, str]:
    """Confirm that the API process is running."""
    return {"status": "alive", "environment": settings.app_env}


@app.get("/health/ready", tags=["health"])
def readiness() -> dict[str, str]:
    """Confirm that the API can reach its PostgreSQL database."""
    if not database_is_ready():
        raise HTTPException(status_code=503, detail="Database is not ready")
    return {"status": "ready", "database": "connected"}


@app.post(
    "/v1/architecture-requests",
    response_model=ArchitectureRequestRead,
    status_code=201,
    tags=["architecture"],
)
def create_architecture_request(
    request: ArchitectureRequestCreate,
    session: Session = Depends(get_session),
) -> ArchitectureRequest:
    """Save a user's architecture requirements for a later recommendation."""
    record = ArchitectureRequest(**request.model_dump())
    session.add(record)
    session.commit()
    session.refresh(record)
    return record


@app.get(
    "/v1/architecture-requests/{request_id}",
    response_model=ArchitectureRequestRead,
    tags=["architecture"],
)
def get_architecture_request(request_id: str, session: Session = Depends(get_session)) -> ArchitectureRequest:
    """Fetch a previously saved architecture brief."""
    from uuid import UUID

    try:
        parsed_id = UUID(request_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid request ID") from exc
    record = session.get(ArchitectureRequest, parsed_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Architecture request not found")
    return record


@app.post(
    "/v1/architecture-requests/{request_id}/recommendation",
    response_model=RecommendationRead,
    tags=["architecture"],
)
def create_recommendation(
    request_id: UUID,
    consent: RecommendationGenerate,
    session: Session = Depends(get_session),
) -> RecommendationRead:
    """Generate and store a local demo or Amazon Bedrock recommendation."""
    if settings.recommendation_mode == "bedrock" and not consent.allow_external_processing:
        raise HTTPException(
            status_code=400,
            detail="Set allow_external_processing to true to send this brief to Amazon Bedrock.",
        )
    record = session.get(ArchitectureRequest, request_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Architecture request not found")

    constraints = [
        f"Expected monthly users: {record.expected_monthly_users or 'not specified'}",
        f"Monthly budget (USD): {record.monthly_budget_usd or 'not specified'}",
        f"Data sensitivity: {record.data_sensitivity}",
    ]
    try:
        answer = generate_recommendation(record.application_description, "\n".join(constraints))
    except ClientError as exc:
        error = exc.response.get("Error", {})
        code = error.get("Code", "UnknownBedrockError")
        logger.error("Amazon Bedrock rejected the recommendation request (%s): %s", code, error.get("Message", ""))
        raise HTTPException(
            status_code=502,
            detail=f"Amazon Bedrock rejected the request ({code}). See the CloudPilot terminal for details.",
        ) from exc
    except BotoCoreError as exc:
        logger.error("CloudPilot could not authenticate or connect to Amazon Bedrock: %s", exc)
        raise HTTPException(
            status_code=502,
            detail="CloudPilot could not authenticate or connect to Amazon Bedrock. See its terminal for details.",
        ) from exc
    except ValueError as exc:
        raise HTTPException(status_code=502, detail="Amazon Bedrock returned an empty response") from exc

    record.recommendation = answer
    model_id = "local-demo" if settings.recommendation_mode == "local" else settings.bedrock_model_id
    record.recommendation_model_id = model_id
    record.recommendation_generated_at = datetime.now(UTC)
    session.commit()
    return RecommendationRead(
        request_id=record.id,
        recommendation=answer,
        model_id=model_id,
        generated_at=record.recommendation_generated_at,
    )


@app.get(
    "/v1/architecture-requests/{request_id}/recommendation",
    response_model=RecommendationRead,
    tags=["architecture"],
)
def get_recommendation(request_id: UUID, session: Session = Depends(get_session)) -> RecommendationRead:
    """Fetch a previously generated recommendation from PostgreSQL."""
    record = session.get(ArchitectureRequest, request_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Architecture request not found")
    if (
        record.recommendation is None
        or record.recommendation_model_id is None
        or record.recommendation_generated_at is None
    ):
        raise HTTPException(status_code=404, detail="No recommendation has been generated for this request")
    return RecommendationRead(
        request_id=record.id,
        recommendation=record.recommendation,
        model_id=record.recommendation_model_id,
        generated_at=record.recommendation_generated_at,
    )
