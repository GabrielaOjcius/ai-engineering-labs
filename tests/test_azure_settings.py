import pytest
from pydantic import ValidationError

from azure_lab.providers import AZURE_OPENAI_SCOPE
from azure_lab.settings import AuthMode, AzureLabSettings, ProviderKind


def test_local_settings_need_no_cloud_credentials():
    settings = AzureLabSettings(
        _env_file=None,
        provider=ProviderKind.LOCAL,
        azure_openai_endpoint="",
        azure_openai_deployment="",
        azure_openai_api_key="",
    )

    assert settings.provider is ProviderKind.LOCAL
    assert settings.azure_openai_endpoint is None


def test_azure_key_auth_fails_fast_when_credentials_are_missing():
    with pytest.raises(ValidationError, match="AZURE_OPENAI_ENDPOINT"):
        AzureLabSettings(_env_file=None, provider=ProviderKind.AZURE_OPENAI)


def test_azure_entra_settings_build_v1_endpoint_without_api_key():
    settings = AzureLabSettings(
        _env_file=None,
        provider=ProviderKind.AZURE_OPENAI,
        azure_auth_mode=AuthMode.ENTRA_ID,
        azure_openai_endpoint="https://example.openai.azure.com/",
        azure_openai_deployment="chat-prod",
    )

    assert settings.azure_openai_base_url == "https://example.openai.azure.com/openai/v1/"
    assert settings.azure_openai_api_key is None


def test_azure_provider_rejects_non_https_endpoint():
    with pytest.raises(ValidationError, match="must use HTTPS"):
        AzureLabSettings(
            _env_file=None,
            provider=ProviderKind.AZURE_OPENAI,
            azure_auth_mode=AuthMode.ENTRA_ID,
            azure_openai_endpoint="http://example.openai.azure.com",
            azure_openai_deployment="chat-prod",
        )


def test_entra_auth_uses_the_cognitive_services_scope():
    assert AZURE_OPENAI_SCOPE == "https://cognitiveservices.azure.com/.default"
