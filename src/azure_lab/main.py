"""FastAPI service exposing operational probes and provider inference."""

from __future__ import annotations

import logging
from typing import Literal
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator

from azure_lab.providers import ProviderError, TextProvider, create_provider
from azure_lab.settings import AzureLabSettings

logger = logging.getLogger(__name__)


class HealthResponse(BaseModel):
    status: Literal["ok", "ready", "not_ready"]
    service: str
    environment: str
    provider: str
    detail: str | None = None


class GenerateRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=100_000)

    @field_validator("prompt")
    @classmethod
    def reject_blank_prompt(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("prompt cannot be blank")
        return value


class GenerateResponse(BaseModel):
    provider: str
    deployment: str | None
    output: str


def create_app(
    settings: AzureLabSettings | None = None,
    provider: TextProvider | None = None,
) -> FastAPI:
    runtime_settings = settings or AzureLabSettings()
    runtime_provider = provider or create_provider(runtime_settings)

    application = FastAPI(
        title="Azure AI Production Lab",
        version="0.1.0",
        description="Local-first service prepared for Azure Container Apps and Azure OpenAI.",
    )

    @application.middleware("http")
    async def add_request_id(request: Request, call_next):
        request_id = request.headers.get("x-request-id") or str(uuid4())
        response = await call_next(request)
        response.headers["x-request-id"] = request_id
        return response

    @application.get("/health/live", response_model=HealthResponse)
    def liveness() -> HealthResponse:
        return HealthResponse(
            status="ok",
            service=runtime_settings.service_name,
            environment=runtime_settings.environment,
            provider=runtime_provider.name,
            detail="process is running",
        )

    @application.get(
        "/health/ready",
        response_model=HealthResponse,
        responses={503: {"model": HealthResponse}},
    )
    def readiness():
        state = runtime_provider.readiness()
        report = HealthResponse(
            status="ready" if state.ready else "not_ready",
            service=runtime_settings.service_name,
            environment=runtime_settings.environment,
            provider=state.provider,
            detail=state.detail,
        )
        if not state.ready:
            return JSONResponse(status_code=503, content=report.model_dump())
        return report

    @application.post("/v1/generate", response_model=GenerateResponse)
    def generate(request: GenerateRequest) -> GenerateResponse:
        if len(request.prompt) > runtime_settings.max_input_chars:
            raise HTTPException(
                status_code=422,
                detail=f"prompt exceeds AI_MAX_INPUT_CHARS={runtime_settings.max_input_chars}",
            )
        try:
            output = runtime_provider.generate(request.prompt)
        except ProviderError as exc:
            logger.warning("AI provider call failed", exc_info=exc)
            raise HTTPException(status_code=502, detail="AI provider unavailable") from exc
        return GenerateResponse(
            provider=runtime_provider.name,
            deployment=runtime_provider.deployment,
            output=output,
        )

    return application


app = create_app()
