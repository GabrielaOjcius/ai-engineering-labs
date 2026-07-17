"""Provider boundary for local and Azure-hosted model inference."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

from openai import OpenAI

from azure_lab.settings import AuthMode, AzureLabSettings, ProviderKind

AZURE_OPENAI_SCOPE = "https://cognitiveservices.azure.com/.default"


class ProviderError(RuntimeError):
    """Base error that is safe for the API layer to handle."""


class ProviderConfigurationError(ProviderError):
    """Raised when a provider cannot initialize from its dependencies."""


class ProviderCallError(ProviderError):
    """Raised when inference fails without exposing credentials or payloads."""


@dataclass(frozen=True, slots=True)
class ProviderReadiness:
    ready: bool
    provider: str
    detail: str


@dataclass(frozen=True, slots=True)
class GenerationResult:
    """Model output plus the token usage reported by the provider, when available."""

    text: str
    input_tokens: int | None = None
    output_tokens: int | None = None


class TextProvider(Protocol):
    """Small interface that keeps the HTTP service provider-independent."""

    name: str
    deployment: str | None

    def readiness(self) -> ProviderReadiness: ...

    def generate(self, prompt: str) -> GenerationResult: ...


class LocalProvider:
    """Deterministic implementation for demos and tests with zero API cost."""

    name = ProviderKind.LOCAL.value
    deployment = None

    def readiness(self) -> ProviderReadiness:
        return ProviderReadiness(True, self.name, "local provider initialized")

    def generate(self, prompt: str) -> GenerationResult:
        return GenerationResult(text=f"Local provider received: {prompt}")


class AzureOpenAIProvider:
    """Azure OpenAI v1 Responses API adapter.

    Client construction is lazy, so liveness and readiness never perform a
    billable model call. A test double can be injected through ``client``.
    """

    name = ProviderKind.AZURE_OPENAI.value

    def __init__(self, settings: AzureLabSettings, client: Any | None = None) -> None:
        self._settings = settings
        self._client = client
        self.deployment = settings.azure_openai_deployment

    def readiness(self) -> ProviderReadiness:
        if self._settings.azure_auth_mode is AuthMode.ENTRA_ID:
            try:
                import azure.identity  # noqa: F401
            except ImportError:
                return ProviderReadiness(
                    ready=False,
                    provider=self.name,
                    detail="optional azure-identity dependency is not installed",
                )
        return ProviderReadiness(
            ready=True,
            provider=self.name,
            detail="configuration loaded; upstream inference is not probed",
        )

    def generate(self, prompt: str) -> GenerationResult:
        try:
            response = self._get_client().responses.create(
                model=self.deployment,
                input=prompt,
                max_output_tokens=self._settings.max_output_tokens,
            )
            output = getattr(response, "output_text", None)
            if not output:
                raise ProviderCallError("Azure OpenAI returned no text output")
            usage = getattr(response, "usage", None)
            return GenerationResult(
                text=str(output),
                input_tokens=getattr(usage, "input_tokens", None),
                output_tokens=getattr(usage, "output_tokens", None),
            )
        except ProviderError:
            raise
        except Exception as exc:
            raise ProviderCallError("Azure OpenAI inference failed") from exc

    def _get_client(self) -> Any:
        if self._client is None:
            self._client = self._build_client()
        return self._client

    def _build_client(self) -> OpenAI:
        if self._settings.azure_auth_mode is AuthMode.API_KEY:
            secret = self._settings.azure_openai_api_key
            if secret is None:
                raise ProviderConfigurationError("Azure OpenAI API key is missing")
            api_key: Any = secret.get_secret_value()
        else:
            api_key = self._build_entra_token_provider()

        return OpenAI(
            api_key=api_key,
            base_url=self._settings.azure_openai_base_url,
            timeout=self._settings.request_timeout_seconds,
            max_retries=2,
        )

    def _build_entra_token_provider(self) -> Any:
        try:
            from azure.identity import DefaultAzureCredential, get_bearer_token_provider
        except ImportError as exc:
            raise ProviderConfigurationError(
                "Entra ID auth requires the optional azure-identity package"
            ) from exc

        credential_options: dict[str, str] = {}
        if self._settings.azure_client_id:
            credential_options["managed_identity_client_id"] = self._settings.azure_client_id
        credential = DefaultAzureCredential(**credential_options)
        return get_bearer_token_provider(
            credential,
            AZURE_OPENAI_SCOPE,
        )


def create_provider(settings: AzureLabSettings) -> TextProvider:
    if settings.provider is ProviderKind.LOCAL:
        return LocalProvider()
    return AzureOpenAIProvider(settings)
