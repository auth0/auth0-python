from .conftest import get_client, verify_request_count


def test_workloadIdentityIssuers_list_() -> None:
    """Test list endpoint with WireMock"""
    test_id = "workload_identity_issuers.list_.0"
    client = get_client(test_id)
    client.workload_identity_issuers.list(
        from_="from",
        take=1,
    )
    verify_request_count(test_id, "GET", "/workload-identity-issuers", {"from": "from", "take": "1"}, 1)


def test_workloadIdentityIssuers_create() -> None:
    """Test create endpoint with WireMock"""
    test_id = "workload_identity_issuers.create.0"
    client = get_client(test_id)
    client.workload_identity_issuers.create(
        issuer="issuer",
        jwks_uri="jwks_uri",
    )
    verify_request_count(test_id, "POST", "/workload-identity-issuers", None, 1)


def test_workloadIdentityIssuers_get() -> None:
    """Test get endpoint with WireMock"""
    test_id = "workload_identity_issuers.get.0"
    client = get_client(test_id)
    client.workload_identity_issuers.get(
        issuer_id="issuer_id",
    )
    verify_request_count(test_id, "GET", "/workload-identity-issuers/issuer_id", None, 1)


def test_workloadIdentityIssuers_delete() -> None:
    """Test delete endpoint with WireMock"""
    test_id = "workload_identity_issuers.delete.0"
    client = get_client(test_id)
    client.workload_identity_issuers.delete(
        issuer_id="issuer_id",
    )
    verify_request_count(test_id, "DELETE", "/workload-identity-issuers/issuer_id", None, 1)


def test_workloadIdentityIssuers_update() -> None:
    """Test update endpoint with WireMock"""
    test_id = "workload_identity_issuers.update.0"
    client = get_client(test_id)
    client.workload_identity_issuers.update(
        issuer_id="issuer_id",
    )
    verify_request_count(test_id, "PATCH", "/workload-identity-issuers/issuer_id", None, 1)
