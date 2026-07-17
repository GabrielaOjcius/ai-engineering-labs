from types import SimpleNamespace

from fastapi.testclient import TestClient

from azure_lab.main import create_app
from azure_lab.providers import AzureOpenAIProvider, ProviderReadiness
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

    def generate(self, prompt: str) -> str:
        return prompt


def test_readiness_returns_503_when_provider_is_unavailable():
    client = TestClient(
        create_app(settings=local_settings(), provider=NotReadyProvider())
    )

    response = client.get("/health/ready")

    assert response.status_code == 503
    assert response.json()["status"] == "not_ready"


class FakeResponses:
    def __init__(self):
        self.arguments = None

    def create(self, **kwargs):
        self.arguments = kwargs
        return SimpleNamespace(output_text="respuesta de Azure")


def test_azure_adapter_uses_deployment_and_responses_api_without_network():
    responses = FakeResponses()
    fake_client = SimpleNamespace(responses=responses)
    settings = AzureLabSettings(
        _env_file=None,
        provider=ProviderKind.AZURE_OPENAI,
        azure_auth_mode=AuthMode.API_KEY,
        azure_openai_endpoint="https://example.openai.azure.com",
        azure_openai_deployment="gpt-deployment",
        azure_openai_api_key="test-only-key",
        max_output_tokens=123,
    )
    provider = AzureOpenAIProvider(settings, client=fake_client)

    output = provider.generate("hola")

    assert output == "respuesta de Azure"
    assert responses.arguments == {
        "model": "gpt-deployment",
        "input": "hola",
        "max_output_tokens": 123,
    }
