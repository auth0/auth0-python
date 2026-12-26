import base64
import json
import time
from functools import partial
from unittest.mock import MagicMock, patch

import httpx
import pytest

from auth0.management import (
    AsyncManagementClient,
    AsyncTokenProvider,
    CustomDomainHeader,
    ManagementClient,
    TokenProvider,
)
from auth0.management.client import AsyncAuth0, Auth0
from auth0.management.management_client import (
    CUSTOM_DOMAIN_HEADER as _CUSTOM_DOMAIN_HEADER,
)
from auth0.management.management_client import (
    _enforce_custom_domain_whitelist,
    _is_path_whitelisted,
)


class TestManagementClientInit:
    """Tests for ManagementClient initialization."""

    def test_init_with_token_string(self):
        """Should initialize with a static token string."""
        client = ManagementClient(
            domain="test.auth0.com",
            token="my-test-token",
        )
        assert client._api is not None

    def test_init_with_token_callable(self):
        """Should initialize with a token callable."""
        token_fn = lambda: "dynamic-token"
        client = ManagementClient(
            domain="test.auth0.com",
            token=token_fn,
        )
        assert client._api is not None

    def test_init_with_client_credentials(self):
        """Should initialize with client_id and client_secret."""
        client = ManagementClient(
            domain="test.auth0.com",
            client_id="my-client-id",
            client_secret="my-client-secret",
        )
        assert client._api is not None

    def test_init_with_custom_audience(self):
        """Should initialize with a custom audience."""
        client = ManagementClient(
            domain="test.auth0.com",
            client_id="my-client-id",
            client_secret="my-client-secret",
            audience="https://custom-api.example.com/",
        )
        assert client._api is not None

    def test_init_requires_auth(self):
        """Should raise ValueError when no auth is provided."""
        with pytest.raises(ValueError) as exc_info:
            ManagementClient(domain="test.auth0.com")
        assert "token" in str(exc_info.value)
        assert "client_id" in str(exc_info.value)

    def test_init_requires_both_credentials(self):
        """Should raise ValueError when only client_id is provided."""
        with pytest.raises(ValueError):
            ManagementClient(
                domain="test.auth0.com",
                client_id="my-client-id",
            )

    def test_init_with_custom_timeout(self):
        """Should initialize with custom timeout."""
        client = ManagementClient(
            domain="test.auth0.com",
            token="my-token",
            timeout=30.0,
        )
        assert client._api is not None

    def test_init_with_custom_headers(self):
        """Should initialize with custom headers."""
        client = ManagementClient(
            domain="test.auth0.com",
            token="my-token",
            headers={"X-Custom-Header": "custom-value"},
        )
        assert client._api is not None

    def test_init_with_custom_client_info(self):
        """Should encode client_info as Auth0-Client header."""
        custom_info = {
            "name": "auth0-ai-langchain",
            "version": "1.0.0",
            "env": {"python": "3.11.0"},
        }
        client = ManagementClient(
            domain="test.auth0.com",
            token="my-token",
            client_info=custom_info,
        )
        # Verify the header was set on the underlying client wrapper
        custom_headers = client._api._client_wrapper.get_custom_headers()
        assert custom_headers is not None
        encoded_header = custom_headers.get("Auth0-Client")
        assert encoded_header is not None
        decoded = json.loads(base64.b64decode(encoded_header).decode("utf-8"))
        assert decoded == custom_info

    def test_init_with_client_info_and_custom_headers(self):
        """Should merge client_info with custom headers."""
        custom_info = {"name": "my-sdk", "version": "2.0.0"}
        client = ManagementClient(
            domain="test.auth0.com",
            token="my-token",
            headers={"X-Custom": "value"},
            client_info=custom_info,
        )
        custom_headers = client._api._client_wrapper.get_custom_headers()
        assert custom_headers is not None
        assert custom_headers.get("X-Custom") == "value"
        assert "Auth0-Client" in custom_headers

    def test_init_without_client_info_uses_default_telemetry(self):
        """Should use default auth0-python telemetry when client_info is not provided."""
        client = ManagementClient(
            domain="test.auth0.com",
            token="my-token",
        )
        # get_headers() includes the default Auth0-Client telemetry
        headers = client._api._client_wrapper.get_headers()
        encoded = headers.get("Auth0-Client")
        assert encoded is not None
        decoded = json.loads(base64.b64decode(encoded).decode("utf-8"))
        assert decoded["name"] == "auth0-python"


class TestManagementClientProperties:
    """Tests for ManagementClient sub-client properties."""

    @pytest.fixture
    def client(self):
        return ManagementClient(
            domain="test.auth0.com",
            token="test-token",
        )

    def test_has_users_property(self, client):
        """Should have users property."""
        assert hasattr(client, "users")

    def test_has_organizations_property(self, client):
        """Should have organizations property."""
        assert hasattr(client, "organizations")

    def test_has_actions_property(self, client):
        """Should have actions property."""
        assert hasattr(client, "actions")

    def test_has_all_expected_properties(self, client):
        """Should have all expected sub-client properties."""
        expected_properties = [
            "actions",
            "agents",
            "anomaly",
            "attack_protection",
            "branding",
            "client_grants",
            "client_profiles",
            "clients",
            "connection_profiles",
            "connections",
            "custom_domains",
            "device_credentials",
            "email_templates",
            "emails",
            "event_streams",
            "events",
            "experimentation",
            "flows",
            "forms",
            "groups",
            "guardian",
            "hooks",
            "jobs",
            "keys",
            "log_streams",
            "logs",
            "network_acls",
            "organizations",
            "prompts",
            "rate_limit_policies",
            "refresh_tokens",
            "resource_servers",
            "risk_assessments",
            "roles",
            "rules",
            "rules_configs",
            "self_service_profiles",
            "sessions",
            "stats",
            "supplemental_signals",
            "tenants",
            "tickets",
            "token_exchange_profiles",
            "user_attribute_profiles",
            "user_blocks",
            "user_grants",
            "users",
            "verifiable_credentials",
        ]
        for prop in expected_properties:
            assert hasattr(client, prop), f"Missing property: {prop}"


class TestAsyncManagementClientInit:
    """Tests for AsyncManagementClient initialization."""

    def test_init_with_token_string(self):
        """Should initialize with a static token string."""
        client = AsyncManagementClient(
            domain="test.auth0.com",
            token="my-test-token",
        )
        assert client._api is not None

    def test_init_with_client_credentials(self):
        """Should initialize with client_id and client_secret."""
        client = AsyncManagementClient(
            domain="test.auth0.com",
            client_id="my-client-id",
            client_secret="my-client-secret",
        )
        assert client._api is not None

    def test_init_requires_auth(self):
        """Should raise ValueError when no auth is provided."""
        with pytest.raises(ValueError):
            AsyncManagementClient(domain="test.auth0.com")

    def test_init_with_custom_client_info(self):
        """Should encode client_info as Auth0-Client header."""
        custom_info = {
            "name": "auth0-ai-langchain",
            "version": "1.0.0",
            "env": {"python": "3.11.0"},
        }
        client = AsyncManagementClient(
            domain="test.auth0.com",
            token="my-token",
            client_info=custom_info,
        )
        custom_headers = client._api._client_wrapper.get_custom_headers()
        assert custom_headers is not None
        encoded_header = custom_headers.get("Auth0-Client")
        assert encoded_header is not None
        decoded = json.loads(base64.b64decode(encoded_header).decode("utf-8"))
        assert decoded == custom_info


class TestManagementClientMatchesGeneratedClient:
    """Keep the hand-written wrappers in step with the generated clients."""

    @staticmethod
    def _public_properties(cls):
        return {
            name
            for name, value in vars(cls).items()
            if isinstance(value, property) and not name.startswith("_")
        }

    def test_management_client_exposes_every_generated_resource(self):
        """Should expose every resource the generated Auth0 client has."""
        missing = self._public_properties(Auth0) - self._public_properties(
            ManagementClient
        )
        assert missing == set(), (
            f"ManagementClient is missing: {sorted(missing)}. Add a property and a "
            "TYPE_CHECKING import for each one in management_client.py."
        )

    def test_async_management_client_exposes_every_generated_resource(self):
        """Should expose every resource the generated AsyncAuth0 client has."""
        missing = self._public_properties(AsyncAuth0) - self._public_properties(
            AsyncManagementClient
        )
        assert missing == set(), (
            f"AsyncManagementClient is missing: {sorted(missing)}. Add a property and "
            "a TYPE_CHECKING import for each one in management_client.py."
        )


class TestTokenProvider:
    """Tests for TokenProvider."""

    def test_init_with_defaults(self):
        """Should initialize with default audience."""
        provider = TokenProvider(
            domain="test.auth0.com",
            client_id="client-id",
            client_secret="client-secret",
        )
        assert provider._audience == "https://test.auth0.com/api/v2/"

    def test_init_with_custom_audience(self):
        """Should initialize with custom audience."""
        provider = TokenProvider(
            domain="test.auth0.com",
            client_id="client-id",
            client_secret="client-secret",
            audience="https://custom.api.com/",
        )
        assert provider._audience == "https://custom.api.com/"

    @patch("auth0.management.token_provider.httpx.Client")
    def test_get_token_fetches_on_first_call(self, mock_client_class):
        """Should fetch token on first call."""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "access_token": "new-token",
            "expires_in": 86400,
        }
        mock_client = MagicMock()
        mock_client.__enter__ = MagicMock(return_value=mock_client)
        mock_client.__exit__ = MagicMock(return_value=False)
        mock_client.post.return_value = mock_response
        mock_client_class.return_value = mock_client

        provider = TokenProvider(
            domain="test.auth0.com",
            client_id="client-id",
            client_secret="client-secret",
        )
        token = provider.get_token()

        assert token == "new-token"
        mock_client.post.assert_called_once()

    @patch("auth0.management.token_provider.httpx.Client")
    def test_get_token_returns_cached_token(self, mock_client_class):
        """Should return cached token on subsequent calls."""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "access_token": "cached-token",
            "expires_in": 86400,
        }
        mock_client = MagicMock()
        mock_client.__enter__ = MagicMock(return_value=mock_client)
        mock_client.__exit__ = MagicMock(return_value=False)
        mock_client.post.return_value = mock_response
        mock_client_class.return_value = mock_client

        provider = TokenProvider(
            domain="test.auth0.com",
            client_id="client-id",
            client_secret="client-secret",
        )

        # First call fetches
        token1 = provider.get_token()
        # Second call returns cached
        token2 = provider.get_token()

        assert token1 == token2 == "cached-token"
        # Should only fetch once
        assert mock_client.post.call_count == 1

    @patch("auth0.management.token_provider.httpx.Client")
    def test_get_token_refreshes_expired_token(self, mock_client_class):
        """Should refresh token when expired (with 10s leeway)."""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "access_token": "refreshed-token",
            "expires_in": 86400,
        }
        mock_client = MagicMock()
        mock_client.__enter__ = MagicMock(return_value=mock_client)
        mock_client.__exit__ = MagicMock(return_value=False)
        mock_client.post.return_value = mock_response
        mock_client_class.return_value = mock_client

        provider = TokenProvider(
            domain="test.auth0.com",
            client_id="client-id",
            client_secret="client-secret",
        )

        # First call
        provider.get_token()

        # Simulate token being close to expiration (within leeway)
        provider._expires_at = time.time() + 5  # 5 seconds left, less than 10s leeway

        # This should trigger a refresh
        token = provider.get_token()

        assert token == "refreshed-token"
        assert mock_client.post.call_count == 2

    @patch("auth0.management.token_provider.httpx.Client")
    def test_token_request_payload(self, mock_client_class):
        """Should send correct payload to token endpoint."""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "access_token": "token",
            "expires_in": 86400,
        }
        mock_client = MagicMock()
        mock_client.__enter__ = MagicMock(return_value=mock_client)
        mock_client.__exit__ = MagicMock(return_value=False)
        mock_client.post.return_value = mock_response
        mock_client_class.return_value = mock_client

        provider = TokenProvider(
            domain="test.auth0.com",
            client_id="my-client",
            client_secret="my-secret",
            audience="https://api.example.com/",
        )
        provider.get_token()

        mock_client.post.assert_called_once_with(
            "https://test.auth0.com/oauth/token",
            data={
                "grant_type": "client_credentials",
                "client_id": "my-client",
                "client_secret": "my-secret",
                "audience": "https://api.example.com/",
            },
        )


class TestAsyncTokenProvider:
    """Tests for AsyncTokenProvider."""

    def test_init_with_defaults(self):
        """Should initialize with default audience."""
        provider = AsyncTokenProvider(
            domain="test.auth0.com",
            client_id="client-id",
            client_secret="client-secret",
        )
        assert provider._audience == "https://test.auth0.com/api/v2/"

    def test_init_with_custom_audience(self):
        """Should initialize with custom audience."""
        provider = AsyncTokenProvider(
            domain="test.auth0.com",
            client_id="client-id",
            client_secret="client-secret",
            audience="https://custom.api.com/",
        )
        assert provider._audience == "https://custom.api.com/"


class TestCustomDomainHeader:
    """Tests for Auth0-Custom-Domain header support."""

    def test_init_with_custom_domain(self):
        """Should set Auth0-Custom-Domain header when custom_domain is provided."""
        client = ManagementClient(
            domain="test.auth0.com",
            token="my-token",
            custom_domain="login.mycompany.com",
        )
        custom_headers = client._api._client_wrapper.get_custom_headers()
        assert custom_headers is not None
        assert custom_headers[_CUSTOM_DOMAIN_HEADER] == "login.mycompany.com"

    def test_init_custom_domain_with_existing_headers(self):
        """Should merge custom_domain with other custom headers."""
        client = ManagementClient(
            domain="test.auth0.com",
            token="my-token",
            headers={"X-Custom": "value"},
            custom_domain="login.mycompany.com",
        )
        custom_headers = client._api._client_wrapper.get_custom_headers()
        assert custom_headers is not None
        assert custom_headers["X-Custom"] == "value"
        assert custom_headers[_CUSTOM_DOMAIN_HEADER] == "login.mycompany.com"

    def test_init_without_custom_domain(self):
        """Should not set Auth0-Custom-Domain header when custom_domain is not provided."""
        client = ManagementClient(
            domain="test.auth0.com",
            token="my-token",
        )
        custom_headers = client._api._client_wrapper.get_custom_headers()
        assert custom_headers is None or _CUSTOM_DOMAIN_HEADER not in custom_headers

    def test_custom_domain_header_helper(self):
        """Should return correct request options dict."""
        result = CustomDomainHeader("login.mycompany.com")
        assert result == {
            "additional_headers": {
                _CUSTOM_DOMAIN_HEADER: "login.mycompany.com",
            }
        }

    def test_async_init_with_custom_domain(self):
        """Should set Auth0-Custom-Domain header on async client."""
        client = AsyncManagementClient(
            domain="test.auth0.com",
            token="my-token",
            custom_domain="login.mycompany.com",
        )
        custom_headers = client._api._client_wrapper.get_custom_headers()
        assert custom_headers is not None
        assert custom_headers[_CUSTOM_DOMAIN_HEADER] == "login.mycompany.com"

    def test_whitelist_strips_header_on_non_whitelisted_path(self):
        """Should strip Auth0-Custom-Domain header on non-whitelisted paths."""
        request = httpx.Request(
            "GET",
            "https://test.auth0.com/api/v2/clients",
            headers={_CUSTOM_DOMAIN_HEADER: "login.mycompany.com"},
        )
        _enforce_custom_domain_whitelist(request)
        assert _CUSTOM_DOMAIN_HEADER not in request.headers

    def test_whitelist_keeps_header_on_whitelisted_path(self):
        """Should keep Auth0-Custom-Domain header on whitelisted paths."""
        request = httpx.Request(
            "POST",
            "https://test.auth0.com/api/v2/users",
            headers={_CUSTOM_DOMAIN_HEADER: "login.mycompany.com"},
        )
        _enforce_custom_domain_whitelist(request)
        assert request.headers[_CUSTOM_DOMAIN_HEADER] == "login.mycompany.com"

    @pytest.mark.parametrize(
        "path",
        [
            "/api/v2/jobs/verification-email",
            "/api/v2/tickets/email-verification",
            "/api/v2/tickets/password-change",
            "/api/v2/organizations/org_abc123/invitations",
            "/api/v2/users",
            "/api/v2/users/auth0|abc123",
            "/api/v2/guardian/enrollments/ticket",
            "/api/v2/self-service-profiles/ssp_abc123/sso-ticket",
        ],
    )
    def test_whitelisted_paths_match(self, path):
        """Should match all 8 whitelisted path patterns."""
        assert _is_path_whitelisted(path) is True

    @pytest.mark.parametrize(
        "path",
        [
            "/api/v2/clients",
            "/api/v2/connections",
            "/api/v2/roles",
            "/api/v2/users/auth0|abc123/roles",
            "/api/v2/jobs/users-imports",
            "/api/v2/tenants/settings",
        ],
    )
    def test_non_whitelisted_paths_do_not_match(self, path):
        """Should not match non-whitelisted paths."""
        assert _is_path_whitelisted(path) is False

    def test_sync_request_enforces_whitelist(self):
        """Should send the header only on whitelisted paths for sync requests."""
        sent = []

        def handler(request):
            sent.append(request)
            return httpx.Response(200, json={})

        client = ManagementClient(
            domain="test.auth0.com",
            token="my-token",
            custom_domain="login.mycompany.com",
            httpx_client=httpx.Client(transport=httpx.MockTransport(handler)),
        )
        client.users.get("auth0|abc123")
        client.clients.get("abc123")

        assert sent[0].headers[_CUSTOM_DOMAIN_HEADER] == "login.mycompany.com"
        assert _CUSTOM_DOMAIN_HEADER not in sent[1].headers

    async def test_async_request_enforces_whitelist(self):
        """Should send the header only on whitelisted paths for async requests."""
        sent = []

        def handler(request):
            sent.append(request)
            return httpx.Response(200, json={})

        client = AsyncManagementClient(
            domain="test.auth0.com",
            token="my-token",
            custom_domain="login.mycompany.com",
            httpx_client=httpx.AsyncClient(transport=httpx.MockTransport(handler)),
        )
        await client.users.get("auth0|abc123")
        await client.clients.get("abc123")

        assert sent[0].headers[_CUSTOM_DOMAIN_HEADER] == "login.mycompany.com"
        assert _CUSTOM_DOMAIN_HEADER not in sent[1].headers

    async def test_async_request_enforces_whitelist_with_default_httpx_client(self):
        """Should enforce the whitelist when the SDK creates its own httpx.AsyncClient."""
        sent = []

        def handler(request):
            sent.append(request)
            return httpx.Response(200, json={})

        mock_client = partial(httpx.AsyncClient, transport=httpx.MockTransport(handler))
        with patch("httpx.AsyncClient", mock_client):
            client = AsyncManagementClient(
                domain="test.auth0.com",
                token="my-token",
                custom_domain="login.mycompany.com",
            )
        await client.users.get("auth0|abc123")
        await client.clients.get("abc123")

        assert sent[0].headers[_CUSTOM_DOMAIN_HEADER] == "login.mycompany.com"
        assert _CUSTOM_DOMAIN_HEADER not in sent[1].headers

    async def test_async_per_request_custom_domain_overrides_global(self):
        """Should send the per-request domain only on whitelisted paths for async requests."""
        sent = []

        def handler(request):
            sent.append(request)
            return httpx.Response(200, json={})

        client = AsyncManagementClient(
            domain="test.auth0.com",
            token="my-token",
            custom_domain="login.mycompany.com",
            httpx_client=httpx.AsyncClient(transport=httpx.MockTransport(handler)),
        )
        request_options = CustomDomainHeader("other.mycompany.com")
        await client.users.get("auth0|abc123", request_options=request_options)
        await client.clients.get("abc123", request_options=request_options)

        assert sent[0].headers[_CUSTOM_DOMAIN_HEADER] == "other.mycompany.com"
        assert _CUSTOM_DOMAIN_HEADER not in sent[1].headers


class TestImports:
    """Tests for module imports."""

    def test_import_from_management(self):
        """Should be able to import from auth0.management."""
        from auth0.management import (
            AsyncManagementClient,
            AsyncTokenProvider,
            CustomDomainHeader,
            ManagementClient,
            TokenProvider,
        )

        assert ManagementClient is not None
        assert AsyncManagementClient is not None
        assert TokenProvider is not None
        assert AsyncTokenProvider is not None
        assert CustomDomainHeader is not None
