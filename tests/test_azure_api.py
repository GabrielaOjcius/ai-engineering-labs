from types import SimpleNamespace

from fastapi.testclient import TestClient

from azure_lab.main import create_app
from azure_lab.providers import AzureOpenAIProvider, GenerationResult, ProviderReadiness
from azure_lab.settings import AuthMode, AzureLabSettings, ProviderKind


def local_settings(**overrides):
    return AzureLabSettings(_env_file=None, provider=ProviderKind.LOCAL, **overrides)


def test_liveness_and_readiness_are_separate_operational_contracts():
    client = TestClient(create_app(settings=local_settings()))

    live = client.get("/health/live")
    ready = client.get("/health/ready")

    assert live.status_code == 200
    assert live.json()["status"] == "ok"
    assert ready.status_code == 200
    assert ready.json()["status"] == "ready"
    assert live.headers["x-request-id"]


def test_local_generate_is_demonstrable_without_api_cost():
    client = TestClient(create_app(settings=local_settings()))

    response = client.post("/v1/generate", json={"prompt": "  hola Azure  "})

    assert response.status_code == 200
    assert response.json() == {
        "provider": "local",
        "deployment": None,
        "output": "Local provider received: hola Azure",
        "usage": None,
    }


def test_generate_enforces_runtime_input_limit():
    client = TestClient(create_app(settings=local_settings(max_input_chars=100)))

    response = client.post("/v1/generate", json={"prompt": "x" * 101})

    assert response.status_code == 422


class NotReadyProvider:
    name = "maintenance"
    deployment = None

    def readiness(self):
        return ProviderReadiness(False, self.name, "dependency unavailable")

    def generate(self, prompt: str) -> GenerationResult:
        return GenerationResult(text=prompt)


def test_readiness_returns_503_when_provider_is_unavailable():
    client = TestClient(
        create_app(settings=local_settings(), provider=NotReadyProvider())
    )

    response = client.get("/health/ready")

    assert response.status_code == 503
    assert response.json()["status"] == "not_ready"


class FakeResponses:
    def __init__(self, usage=None):
        self.arguments = None
        self.usage = usage

    def create(self, **kwargs):
        self.arguments = kwargs
        return SimpleNamespace(output_text="respuesta de Azure", usage=self.usage)


def azure_settings(**overrides):
    return AzureLabSettings(
        _env_file=None,
        provider=ProviderKind.AZURE_OPENAI,
        azure_auth_mode=AuthMode.API_KEY,
        azure_openai_endpoint="https://example.openai.azure.com",
        azure_openai_deployment="gpt-deployment",
        azure_openai_api_key="test-only-key",
        **overrides,
    )


def test_azure_adapter_uses_deployment_and_responses_api_without_network():
    responses = FakeResponses()
    fake_client = SimpleNamespace(responses=responses)
    provider = AzureOpenAIProvider(azure_settings(max_output_tokens=123), client=fake_client)

    result = provider.generate("hola")

    assert result.text == "respuesta de Azure"
    assert result.input_tokens is None
    assert responses.arguments == {
        "model": "gpt-deployment",
        "input": "hola",
        "max_output_tokens": 123,
    }


def test_azure_adapter_reports_token_usage():
    usage = SimpleNamespace(input_tokens=120, output_tokens=45)
    fake_client = SimpleNamespace(responses=FakeResponses(usage=usage))
    provider = AzureOpenAIProvider(azure_settings(), client=fake_client)

    result = provider.generate("hola")

    assert result.input_tokens == 120
    assert result.output_tokens == 45


def test_generate_exposes_usage_and_estimated_cost():
    usage = SimpleNamespace(input_tokens=1_000_000, output_tokens=500_000)
    fake_client = SimpleNamespace(responses=FakeResponses(usage=usage))
    settings = azure_settings(
        cost_per_million_input_tokens_usd=2.0,
        cost_per_million_output_tokens_usd=8.0,
    )
    provider = AzureOpenAIProvider(settings, client=fake_client)
    client = TestClient(create_app(settings=settings, provider=provider))

    response = client.post("/v1/generate", json={"prompt": "hola"})

    assert response.status_code == 200
    body = response.json()
    assert body["usage"] == {
        "input_tokens": 1_000_000,
        "output_tokens": 500_000,
        "estimated_cost_usd": 6.0,
    }


def test_generate_reports_tokens_without_cost_when_prices_are_unset():
    usage = SimpleNamespace(input_tokens=10, output_tokens=5)
    fake_client = SimpleNamespace(responses=FakeResponses(usage=usage))
    settings = azure_settings()
    provider = AzureOpenAIProvider(settings, client=fake_client)
    client = TestClient(create_app(settings=settings, provider=provider))

    body = client.post("/v1/generate", json={"prompt": "hola"}).json()

    assert body["usage"]["input_tokens"] == 10
    assert body["usage"]["estimated_cost_usd"] is None
