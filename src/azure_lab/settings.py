"""Typed runtime configuration for the Azure AI production lab."""

from __future__ import annotations

from enum import StrEnum
from typing import Self

from pydantic import AnyHttpUrl, Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class ProviderKind(StrEnum):
    """AI implementations available to the service."""

    LOCAL = "local"
    AZURE_OPENAI = "azure_openai"


class AuthMode(StrEnum):
    """Authentication mechanisms supported by Azure OpenAI."""

    API_KEY = "api_key"
    ENTRA_ID = "entra_id"


class AzureLabSettings(BaseSettings):
    """Environment-backed settings with fail-fast provider validation.

    Local mode is deliberately credential-free. Azure mode requires an HTTPS
    endpoint and deployment, plus a key only when ``api_key`` auth is selected.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        populate_by_name=True,
    )

    service_name: str = Field(
        default="azure-ai-production-lab",
        min_length=3,
        max_length=80,
        validation_alias="SERVICE_NAME",
    )
    environment: str = Field(
        default="local",
        min_length=2,
        max_length=30,
        validation_alias="APP_ENVIRONMENT",
    )
    provider: ProviderKind = Field(
        default=ProviderKind.LOCAL,
        validation_alias="AI_PROVIDER",
    )
    azure_auth_mode: AuthMode = Field(
        default=AuthMode.API_KEY,
        validation_alias="AZURE_AUTH_MODE",
    )
    azure_openai_endpoint: AnyHttpUrl | None = Field(
        default=None,
        validation_alias="AZURE_OPENAI_ENDPOINT",
    )
    azure_openai_deployment: str | None = Field(
        default=None,
        min_length=1,
        max_length=128,
        validation_alias="AZURE_OPENAI_DEPLOYMENT",
    )
    azure_openai_api_key: SecretStr | None = Field(
        default=None,
        validation_alias="AZURE_OPENAI_API_KEY",
    )
    azure_client_id: str | None = Field(
        default=None,
        min_length=10,
        max_length=64,
        validation_alias="AZURE_CLIENT_ID",
    )
    request_timeout_seconds: float = Field(
        default=30.0,
        gt=0,
        le=120,
        validation_alias="AI_REQUEST_TIMEOUT_SECONDS",
    )
    max_output_tokens: int = Field(
        default=512,
        ge=1,
        le=4096,
        validation_alias="AI_MAX_OUTPUT_TOKENS",
    )
    max_input_chars: int = Field(
        default=12_000,
        ge=100,
        le=100_000,
        validation_alias="AI_MAX_INPUT_CHARS",
    )
    cost_per_million_input_tokens_usd: float | None = Field(
        default=None,
        ge=0,
        validation_alias="AI_COST_PER_MILLION_INPUT_USD",
        description="Model price used to estimate request cost; unset disables the estimate.",
    )
    cost_per_million_output_tokens_usd: float | None = Field(
        default=None,
        ge=0,
        validation_alias="AI_COST_PER_MILLION_OUTPUT_USD",
    )

    @field_validator(
        "azure_openai_endpoint",
        "azure_openai_deployment",
        "azure_openai_api_key",
        "azure_client_id",
        "cost_per_million_input_tokens_usd",
        "cost_per_million_output_tokens_usd",
        mode="before",
    )
    @classmethod
    def normalize_optional_environment_values(cls, value: object) -> object:
        """Treat empty Compose/.env placeholders as unset optional values."""

        if isinstance(value, str) and not value.strip():
            return None
        return value

    @model_validator(mode="after")
    def validate_provider_configuration(self) -> Self:
        if self.provider is ProviderKind.LOCAL:
            return self

        missing: list[str] = []
        if self.azure_openai_endpoint is None:
            missing.append("AZURE_OPENAI_ENDPOINT")
        if not self.azure_openai_deployment:
            missing.append("AZURE_OPENAI_DEPLOYMENT")
        if self.azure_auth_mode is AuthMode.API_KEY:
            key = self.azure_openai_api_key
            if key is None or not key.get_secret_value().strip():
                missing.append("AZURE_OPENAI_API_KEY")

        if missing:
            names = ", ".join(missing)
            raise ValueError(f"Azure OpenAI provider requires: {names}")

        if self.azure_openai_endpoint and self.azure_openai_endpoint.scheme != "https":
            raise ValueError("AZURE_OPENAI_ENDPOINT must use HTTPS")

        return self

    @property
    def azure_openai_base_url(self) -> str:
        """Return the stable Azure OpenAI v1 data-plane endpoint."""

        if self.azure_openai_endpoint is None:
            raise ValueError("AZURE_OPENAI_ENDPOINT is not configured")
        endpoint = str(self.azure_openai_endpoint).rstrip("/")
        return f"{endpoint}/openai/v1/"
