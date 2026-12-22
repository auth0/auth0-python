# This file is hand-written and listed in .fernignore, so Fern does not overwrite it.
# Each resource that the generated Auth0 client exposes needs a matching property
# on ManagementClient and AsyncManagementClient, plus a TYPE_CHECKING import.
# tests/management/test_management_client.py fails and lists any missing resource.
from __future__ import annotations

import base64
import re
from json import dumps
from typing import TYPE_CHECKING, Any, Callable, Dict, List, Optional, Union

import httpx
from .client import AsyncAuth0, Auth0
from .core.request_options import RequestOptions
from .token_provider import TokenProvider

CUSTOM_DOMAIN_HEADER = "Auth0-Custom-Domain"

WHITELISTED_PATH_PATTERNS: List[re.Pattern[str]] = [
    re.compile(r"^/api/v2/jobs/verification-email$"),
    re.compile(r"^/api/v2/tickets/email-verification$"),
    re.compile(r"^/api/v2/tickets/password-change$"),
    re.compile(r"^/api/v2/organizations/[^/]+/invitations$"),
    re.compile(r"^/api/v2/users$"),
    re.compile(r"^/api/v2/users/[^/]+$"),
    re.compile(r"^/api/v2/guardian/enrollments/ticket$"),
    re.compile(r"^/api/v2/self-service-profiles/[^/]+/sso-ticket$"),
]


def _is_path_whitelisted(path: str) -> bool:
    """Check if the given path is whitelisted for the custom domain header."""
    return any(p.match(path) for p in WHITELISTED_PATH_PATTERNS)


def _enforce_custom_domain_whitelist(request: httpx.Request) -> None:
    """httpx event hook that strips Auth0-Custom-Domain on non-whitelisted paths."""
    if CUSTOM_DOMAIN_HEADER in request.headers and not _is_path_whitelisted(
        request.url.path
    ):
        del request.headers[CUSTOM_DOMAIN_HEADER]


async def _enforce_custom_domain_whitelist_async(request: httpx.Request) -> None:
    """httpx event hook for httpx.AsyncClient, which awaits its request hooks."""
    _enforce_custom_domain_whitelist(request)


def CustomDomainHeader(domain: str) -> RequestOptions:
    """Create request options that set the Auth0-Custom-Domain header for a single request.

    When both a global custom_domain (set at client init) and a per-request
    custom_domain_header are provided, the per-request value takes precedence.
    The header is only sent on whitelisted endpoints.

    Usage::

        from auth0.management import ManagementClient, CustomDomainHeader

        client = ManagementClient(domain="tenant.auth0.com", token="TOKEN")
        client.users.create(
            connection="Username-Password-Authentication",
            email="user@example.com",
            password="...",
            request_options=CustomDomainHeader("login.mycompany.com"),
        )
    """
    return {"additional_headers": {CUSTOM_DOMAIN_HEADER: domain}}

if TYPE_CHECKING:
    from .actions.client import ActionsClient, AsyncActionsClient
    from .agents.client import AgentsClient, AsyncAgentsClient
    from .anomaly.client import AnomalyClient, AsyncAnomalyClient
    from .attack_protection.client import AsyncAttackProtectionClient, AttackProtectionClient
    from .branding.client import AsyncBrandingClient, BrandingClient
    from .client_grants.client import AsyncClientGrantsClient, ClientGrantsClient
    from .client_profiles.client import AsyncClientProfilesClient, ClientProfilesClient
    from .clients.client import AsyncClientsClient, ClientsClient
    from .connection_profiles.client import AsyncConnectionProfilesClient, ConnectionProfilesClient
    from .connections.client import AsyncConnectionsClient, ConnectionsClient
    from .custom_domains.client import AsyncCustomDomainsClient, CustomDomainsClient
    from .device_credentials.client import AsyncDeviceCredentialsClient, DeviceCredentialsClient
    from .email_templates.client import AsyncEmailTemplatesClient, EmailTemplatesClient
    from .emails.client import AsyncEmailsClient, EmailsClient
    from .event_streams.client import AsyncEventStreamsClient, EventStreamsClient
    from .events.client import AsyncEventsClient, EventsClient
    from .experimentation.client import AsyncExperimentationClient, ExperimentationClient
    from .flows.client import AsyncFlowsClient, FlowsClient
    from .forms.client import AsyncFormsClient, FormsClient
    from .groups.client import AsyncGroupsClient, GroupsClient
    from .guardian.client import AsyncGuardianClient, GuardianClient
    from .hooks.client import AsyncHooksClient, HooksClient
    from .jobs.client import AsyncJobsClient, JobsClient
    from .keys.client import AsyncKeysClient, KeysClient
    from .log_streams.client import AsyncLogStreamsClient, LogStreamsClient
    from .logs.client import AsyncLogsClient, LogsClient
    from .metric_streams.client import AsyncMetricStreamsClient, MetricStreamsClient
    from .network_acls.client import AsyncNetworkAclsClient, NetworkAclsClient
    from .organization_templates.client import AsyncOrganizationTemplatesClient, OrganizationTemplatesClient
    from .organizations.client import AsyncOrganizationsClient, OrganizationsClient
    from .portals.client import AsyncPortalsClient, PortalsClient
    from .prompts.client import AsyncPromptsClient, PromptsClient
    from .rate_limit_policies.client import AsyncRateLimitPoliciesClient, RateLimitPoliciesClient
    from .refresh_tokens.client import AsyncRefreshTokensClient, RefreshTokensClient
    from .resource_servers.client import AsyncResourceServersClient, ResourceServersClient
    from .risk_assessments.client import AsyncRiskAssessmentsClient, RiskAssessmentsClient
    from .roles.client import AsyncRolesClient, RolesClient
    from .rules.client import AsyncRulesClient, RulesClient
    from .rules_configs.client import AsyncRulesConfigsClient, RulesConfigsClient
    from .self_service_profiles.client import AsyncSelfServiceProfilesClient, SelfServiceProfilesClient
    from .sessions.client import AsyncSessionsClient, SessionsClient
    from .stats.client import AsyncStatsClient, StatsClient
    from .supplemental_signals.client import AsyncSupplementalSignalsClient, SupplementalSignalsClient
    from .tenants.client import AsyncTenantsClient, TenantsClient
    from .tickets.client import AsyncTicketsClient, TicketsClient
    from .token_exchange_profiles.client import AsyncTokenExchangeProfilesClient, TokenExchangeProfilesClient
    from .user_attribute_profiles.client import AsyncUserAttributeProfilesClient, UserAttributeProfilesClient
    from .user_blocks.client import AsyncUserBlocksClient, UserBlocksClient
    from .user_grants.client import AsyncUserGrantsClient, UserGrantsClient
    from .users.client import AsyncUsersClient, UsersClient
    from .verifiable_credentials.client import AsyncVerifiableCredentialsClient, VerifiableCredentialsClient
    from .workload_identity_issuers.client import AsyncWorkloadIdentityIssuersClient, WorkloadIdentityIssuersClient


class ManagementClient:
    """
    Auth0 Management API client with automatic token management.

    Supports two initialization patterns:

    1. With an existing token:

        client = ManagementClient(
            domain="tenant.auth0.com",
            token="your_token"
        )

    2. With client credentials (automatic token acquisition and refresh):

        client = ManagementClient(
            domain="tenant.auth0.com",
            client_id="your_client_id",
            client_secret="your_client_secret"
        )

    Parameters
    ----------
    domain : str
        Your Auth0 domain (e.g., "your-tenant.auth0.com").
    token : Optional[Union[str, Callable[[], str]]]
        A static token string or a callable that returns a token.
        Required if client_id/client_secret are not provided.
    client_id : Optional[str]
        Your Auth0 application client ID.
        Required along with client_secret for automatic token acquisition.
    client_secret : Optional[str]
        Your Auth0 application client secret.
        Required along with client_id for automatic token acquisition.
    audience : Optional[str]
        The API audience. Defaults to https://{domain}/api/v2/
    headers : Optional[Dict[str, str]]
        Additional headers to send with requests.
    custom_domain : Optional[str]
        A custom domain to send via the Auth0-Custom-Domain header.
        The header is only sent on whitelisted endpoints. Use
        ``CustomDomainHeader()`` for per-request overrides.
    client_info : Optional[Dict[str, Any]]
        Custom telemetry data for the Auth0-Client header. When provided,
        overrides the default SDK telemetry. Useful for wrapper SDKs that
        need to identify themselves (e.g., ``{"name": "my-sdk", "version": "1.0.0"}``).
    timeout : Optional[float]
        Request timeout in seconds. Defaults to 60.
    httpx_client : Optional[httpx.Client]
        Custom httpx client for requests.

    Raises
    ------
    ValueError
        If neither token nor client_id/client_secret are provided.
    """

    def __init__(
        self,
        *,
        domain: str,
        token: Optional[Union[str, Callable[[], str]]] = None,
        client_id: Optional[str] = None,
        client_secret: Optional[str] = None,
        audience: Optional[str] = None,
        headers: Optional[Dict[str, str]] = None,
        custom_domain: Optional[str] = None,
        client_info: Optional[Dict[str, Any]] = None,
        timeout: Optional[float] = None,
        httpx_client: Optional[httpx.Client] = None,
    ):
        # Validate auth options
        has_token = token is not None
        has_credentials = client_id is not None and client_secret is not None

        if not has_token and not has_credentials:
            raise ValueError("Either 'token' or both 'client_id' and 'client_secret' must be provided")

        # Create token supplier
        if has_credentials and not has_token:
            provider = TokenProvider(
                domain=domain,
                client_id=client_id,  # type: ignore[arg-type]
                client_secret=client_secret,  # type: ignore[arg-type]
                audience=audience,
            )
            resolved_token: Union[str, Callable[[], str]] = provider.get_token
        else:
            resolved_token = token  # type: ignore[assignment]

        # Set up custom domain header with whitelist enforcement
        if custom_domain is not None:
            headers = {**(headers or {}), CUSTOM_DOMAIN_HEADER: custom_domain}
            if httpx_client is None:
                httpx_client = httpx.Client(timeout=timeout or 60, follow_redirects=True)
            httpx_client.event_hooks.setdefault("request", []).append(
                _enforce_custom_domain_whitelist
            )

        # Encode client_info into Auth0-Client header to override default telemetry
        if client_info is not None:
            encoded = base64.b64encode(
                dumps(client_info).encode("utf-8")
            ).decode()
            headers = {**(headers or {}), "Auth0-Client": encoded}

        # Create underlying client
        self._api = Auth0(
            base_url=f"https://{domain}/api/v2",
            token=resolved_token,
            headers=headers,
            timeout=timeout,
            httpx_client=httpx_client,
        )

    # Forward all sub-client properties
    @property
    def actions(self) -> "ActionsClient":
        return self._api.actions

    @property
    def agents(self) -> "AgentsClient":
        return self._api.agents

    @property
    def anomaly(self) -> "AnomalyClient":
        return self._api.anomaly

    @property
    def attack_protection(self) -> "AttackProtectionClient":
        return self._api.attack_protection

    @property
    def branding(self) -> "BrandingClient":
        return self._api.branding

    @property
    def client_grants(self) -> "ClientGrantsClient":
        return self._api.client_grants

    @property
    def client_profiles(self) -> "ClientProfilesClient":
        return self._api.client_profiles

    @property
    def clients(self) -> "ClientsClient":
        return self._api.clients

    @property
    def connection_profiles(self) -> "ConnectionProfilesClient":
        return self._api.connection_profiles

    @property
    def connections(self) -> "ConnectionsClient":
        return self._api.connections

    @property
    def custom_domains(self) -> "CustomDomainsClient":
        return self._api.custom_domains

    @property
    def device_credentials(self) -> "DeviceCredentialsClient":
        return self._api.device_credentials

    @property
    def email_templates(self) -> "EmailTemplatesClient":
        return self._api.email_templates

    @property
    def emails(self) -> "EmailsClient":
        return self._api.emails

    @property
    def event_streams(self) -> "EventStreamsClient":
        return self._api.event_streams

    @property
    def events(self) -> "EventsClient":
        return self._api.events

    @property
    def experimentation(self) -> "ExperimentationClient":
        return self._api.experimentation

    @property
    def flows(self) -> "FlowsClient":
        return self._api.flows

    @property
    def forms(self) -> "FormsClient":
        return self._api.forms

    @property
    def groups(self) -> "GroupsClient":
        return self._api.groups

    @property
    def guardian(self) -> "GuardianClient":
        return self._api.guardian

    @property
    def hooks(self) -> "HooksClient":
        return self._api.hooks

    @property
    def jobs(self) -> "JobsClient":
        return self._api.jobs

    @property
    def keys(self) -> "KeysClient":
        return self._api.keys

    @property
    def log_streams(self) -> "LogStreamsClient":
        return self._api.log_streams

    @property
    def logs(self) -> "LogsClient":
        return self._api.logs

    @property
    def metric_streams(self) -> "MetricStreamsClient":
        return self._api.metric_streams

    @property
    def network_acls(self) -> "NetworkAclsClient":
        return self._api.network_acls

    @property
    def organization_templates(self) -> "OrganizationTemplatesClient":
        return self._api.organization_templates

    @property
    def organizations(self) -> "OrganizationsClient":
        return self._api.organizations

    @property
    def portals(self) -> "PortalsClient":
        return self._api.portals

    @property
    def prompts(self) -> "PromptsClient":
        return self._api.prompts

    @property
    def rate_limit_policies(self) -> "RateLimitPoliciesClient":
        return self._api.rate_limit_policies

    @property
    def refresh_tokens(self) -> "RefreshTokensClient":
        return self._api.refresh_tokens

    @property
    def resource_servers(self) -> "ResourceServersClient":
        return self._api.resource_servers

    @property
    def risk_assessments(self) -> "RiskAssessmentsClient":
        return self._api.risk_assessments

    @property
    def roles(self) -> "RolesClient":
        return self._api.roles

    @property
    def rules(self) -> "RulesClient":
        return self._api.rules

    @property
    def rules_configs(self) -> "RulesConfigsClient":
        return self._api.rules_configs

    @property
    def self_service_profiles(self) -> "SelfServiceProfilesClient":
        return self._api.self_service_profiles

    @property
    def sessions(self) -> "SessionsClient":
        return self._api.sessions

    @property
    def stats(self) -> "StatsClient":
        return self._api.stats

    @property
    def supplemental_signals(self) -> "SupplementalSignalsClient":
        return self._api.supplemental_signals

    @property
    def tenants(self) -> "TenantsClient":
        return self._api.tenants

    @property
    def tickets(self) -> "TicketsClient":
        return self._api.tickets

    @property
    def token_exchange_profiles(self) -> "TokenExchangeProfilesClient":
        return self._api.token_exchange_profiles

    @property
    def user_attribute_profiles(self) -> "UserAttributeProfilesClient":
        return self._api.user_attribute_profiles

    @property
    def user_blocks(self) -> "UserBlocksClient":
        return self._api.user_blocks

    @property
    def user_grants(self) -> "UserGrantsClient":
        return self._api.user_grants

    @property
    def users(self) -> "UsersClient":
        return self._api.users

    @property
    def verifiable_credentials(self) -> "VerifiableCredentialsClient":
        return self._api.verifiable_credentials

    @property
    def workload_identity_issuers(self) -> "WorkloadIdentityIssuersClient":
        return self._api.workload_identity_issuers


class AsyncManagementClient:
    """
    Async Auth0 Management API client with automatic token management.

    Supports two initialization patterns:

    1. With an existing token:

        client = AsyncManagementClient(
            domain="tenant.auth0.com",
            token="your_token"
        )

    2. With client credentials (automatic token acquisition and refresh):

        client = AsyncManagementClient(
            domain="tenant.auth0.com",
            client_id="your_client_id",
            client_secret="your_client_secret"
        )

    Parameters
    ----------
    domain : str
        Your Auth0 domain (e.g., "your-tenant.auth0.com").
    token : Optional[Union[str, Callable[[], str]]]
        A static token string or a callable that returns a token.
        Required if client_id/client_secret are not provided.
    client_id : Optional[str]
        Your Auth0 application client ID.
        Required along with client_secret for automatic token acquisition.
    client_secret : Optional[str]
        Your Auth0 application client secret.
        Required along with client_id for automatic token acquisition.
    audience : Optional[str]
        The API audience. Defaults to https://{domain}/api/v2/
    headers : Optional[Dict[str, str]]
        Additional headers to send with requests.
    custom_domain : Optional[str]
        A custom domain to send via the Auth0-Custom-Domain header.
        The header is only sent on whitelisted endpoints. Use
        ``CustomDomainHeader()`` for per-request overrides.
    client_info : Optional[Dict[str, Any]]
        Custom telemetry data for the Auth0-Client header. When provided,
        overrides the default SDK telemetry. Useful for wrapper SDKs that
        need to identify themselves (e.g., ``{"name": "my-sdk", "version": "1.0.0"}``).
    timeout : Optional[float]
        Request timeout in seconds. Defaults to 60.
    httpx_client : Optional[httpx.AsyncClient]
        Custom httpx async client for requests.

    Raises
    ------
    ValueError
        If neither token nor client_id/client_secret are provided.
    """

    def __init__(
        self,
        *,
        domain: str,
        token: Optional[Union[str, Callable[[], str]]] = None,
        client_id: Optional[str] = None,
        client_secret: Optional[str] = None,
        audience: Optional[str] = None,
        headers: Optional[Dict[str, str]] = None,
        custom_domain: Optional[str] = None,
        client_info: Optional[Dict[str, Any]] = None,
        timeout: Optional[float] = None,
        httpx_client: Optional[httpx.AsyncClient] = None,
    ):
        # Validate auth options
        has_token = token is not None
        has_credentials = client_id is not None and client_secret is not None

        if not has_token and not has_credentials:
            raise ValueError("Either 'token' or both 'client_id' and 'client_secret' must be provided")

        # Create token supplier
        # Note: AsyncAuth0Api expects a sync callable for token, so we use
        # the sync TokenProvider. This is safe because httpx sync calls work
        # in async contexts.
        if has_credentials and not has_token:
            provider = TokenProvider(
                domain=domain,
                client_id=client_id,  # type: ignore[arg-type]
                client_secret=client_secret,  # type: ignore[arg-type]
                audience=audience,
            )
            resolved_token: Union[str, Callable[[], str]] = provider.get_token
        else:
            resolved_token = token  # type: ignore[assignment]

        # Set up custom domain header with whitelist enforcement
        if custom_domain is not None:
            headers = {**(headers or {}), CUSTOM_DOMAIN_HEADER: custom_domain}
            if httpx_client is None:
                httpx_client = httpx.AsyncClient(timeout=timeout or 60, follow_redirects=True)
            httpx_client.event_hooks.setdefault("request", []).append(
                _enforce_custom_domain_whitelist_async
            )

        # Encode client_info into Auth0-Client header to override default telemetry
        if client_info is not None:
            encoded = base64.b64encode(
                dumps(client_info).encode("utf-8")
            ).decode()
            headers = {**(headers or {}), "Auth0-Client": encoded}

        # Create underlying client
        self._api = AsyncAuth0(
            base_url=f"https://{domain}/api/v2",
            token=resolved_token,
            headers=headers,
            timeout=timeout,
            httpx_client=httpx_client,
        )

    # Forward all sub-client properties
    @property
    def actions(self) -> "AsyncActionsClient":
        return self._api.actions

    @property
    def agents(self) -> "AsyncAgentsClient":
        return self._api.agents

    @property
    def anomaly(self) -> "AsyncAnomalyClient":
        return self._api.anomaly

    @property
    def attack_protection(self) -> "AsyncAttackProtectionClient":
        return self._api.attack_protection

    @property
    def branding(self) -> "AsyncBrandingClient":
        return self._api.branding

    @property
    def client_grants(self) -> "AsyncClientGrantsClient":
        return self._api.client_grants

    @property
    def client_profiles(self) -> "AsyncClientProfilesClient":
        return self._api.client_profiles

    @property
    def clients(self) -> "AsyncClientsClient":
        return self._api.clients

    @property
    def connection_profiles(self) -> "AsyncConnectionProfilesClient":
        return self._api.connection_profiles

    @property
    def connections(self) -> "AsyncConnectionsClient":
        return self._api.connections

    @property
    def custom_domains(self) -> "AsyncCustomDomainsClient":
        return self._api.custom_domains

    @property
    def device_credentials(self) -> "AsyncDeviceCredentialsClient":
        return self._api.device_credentials

    @property
    def email_templates(self) -> "AsyncEmailTemplatesClient":
        return self._api.email_templates

    @property
    def emails(self) -> "AsyncEmailsClient":
        return self._api.emails

    @property
    def event_streams(self) -> "AsyncEventStreamsClient":
        return self._api.event_streams

    @property
    def events(self) -> "AsyncEventsClient":
        return self._api.events

    @property
    def experimentation(self) -> "AsyncExperimentationClient":
        return self._api.experimentation

    @property
    def flows(self) -> "AsyncFlowsClient":
        return self._api.flows

    @property
    def forms(self) -> "AsyncFormsClient":
        return self._api.forms

    @property
    def groups(self) -> "AsyncGroupsClient":
        return self._api.groups

    @property
    def guardian(self) -> "AsyncGuardianClient":
        return self._api.guardian

    @property
    def hooks(self) -> "AsyncHooksClient":
        return self._api.hooks

    @property
    def jobs(self) -> "AsyncJobsClient":
        return self._api.jobs

    @property
    def keys(self) -> "AsyncKeysClient":
        return self._api.keys

    @property
    def log_streams(self) -> "AsyncLogStreamsClient":
        return self._api.log_streams

    @property
    def logs(self) -> "AsyncLogsClient":
        return self._api.logs

    @property
    def metric_streams(self) -> "AsyncMetricStreamsClient":
        return self._api.metric_streams

    @property
    def network_acls(self) -> "AsyncNetworkAclsClient":
        return self._api.network_acls

    @property
    def organization_templates(self) -> "AsyncOrganizationTemplatesClient":
        return self._api.organization_templates

    @property
    def organizations(self) -> "AsyncOrganizationsClient":
        return self._api.organizations

    @property
    def portals(self) -> "AsyncPortalsClient":
        return self._api.portals

    @property
    def prompts(self) -> "AsyncPromptsClient":
        return self._api.prompts

    @property
    def rate_limit_policies(self) -> "AsyncRateLimitPoliciesClient":
        return self._api.rate_limit_policies

    @property
    def refresh_tokens(self) -> "AsyncRefreshTokensClient":
        return self._api.refresh_tokens

    @property
    def resource_servers(self) -> "AsyncResourceServersClient":
        return self._api.resource_servers

    @property
    def risk_assessments(self) -> "AsyncRiskAssessmentsClient":
        return self._api.risk_assessments

    @property
    def roles(self) -> "AsyncRolesClient":
        return self._api.roles

    @property
    def rules(self) -> "AsyncRulesClient":
        return self._api.rules

    @property
    def rules_configs(self) -> "AsyncRulesConfigsClient":
        return self._api.rules_configs

    @property
    def self_service_profiles(self) -> "AsyncSelfServiceProfilesClient":
        return self._api.self_service_profiles

    @property
    def sessions(self) -> "AsyncSessionsClient":
        return self._api.sessions

    @property
    def stats(self) -> "AsyncStatsClient":
        return self._api.stats

    @property
    def supplemental_signals(self) -> "AsyncSupplementalSignalsClient":
        return self._api.supplemental_signals

    @property
    def tenants(self) -> "AsyncTenantsClient":
        return self._api.tenants

    @property
    def tickets(self) -> "AsyncTicketsClient":
        return self._api.tickets

    @property
    def token_exchange_profiles(self) -> "AsyncTokenExchangeProfilesClient":
        return self._api.token_exchange_profiles

    @property
    def user_attribute_profiles(self) -> "AsyncUserAttributeProfilesClient":
        return self._api.user_attribute_profiles

    @property
    def user_blocks(self) -> "AsyncUserBlocksClient":
        return self._api.user_blocks

    @property
    def user_grants(self) -> "AsyncUserGrantsClient":
        return self._api.user_grants

    @property
    def users(self) -> "AsyncUsersClient":
        return self._api.users

    @property
    def verifiable_credentials(self) -> "AsyncVerifiableCredentialsClient":
        return self._api.verifiable_credentials

    @property
    def workload_identity_issuers(self) -> "AsyncWorkloadIdentityIssuersClient":
        return self._api.workload_identity_issuers
