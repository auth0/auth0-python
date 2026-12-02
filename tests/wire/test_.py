from .conftest import get_client, verify_request_count

from auth0.management import SendParamsContent


def test__send() -> None:
    """Test send endpoint with WireMock"""
    test_id = "send.0"
    client = get_client(test_id)
    client.send(
        request=SendParamsContent(
            content="content",
        ),
    )
    verify_request_count(test_id, "POST", "/send", None, 1)


def test__send_all_of() -> None:
    """Test sendAllOf endpoint with WireMock"""
    test_id = "send_all_of.0"
    client = get_client(test_id)
    client.send_all_of(
        connection_id="connection_id",
        type="HTML",
    )
    verify_request_count(test_id, "POST", "/send-allof", None, 1)
