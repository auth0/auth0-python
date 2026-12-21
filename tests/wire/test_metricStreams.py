from .conftest import get_client, verify_request_count

from auth0.management import (
    CreateMetricStreamDatadogRequestContent,
    DatadogMetricStreamConfiguration,
    DatadogMetricStreamDestination,
    MetricTypes,
)


def test_metricStreams_list_() -> None:
    """Test list endpoint with WireMock"""
    test_id = "metric_streams.list_.0"
    client = get_client(test_id)
    client.metric_streams.list(
        from_="from",
        take=1,
    )
    verify_request_count(test_id, "GET", "/metric-streams", {"from": "from", "take": "1"}, 1)


def test_metricStreams_create() -> None:
    """Test create endpoint with WireMock"""
    test_id = "metric_streams.create.0"
    client = get_client(test_id)
    client.metric_streams.create(
        request=CreateMetricStreamDatadogRequestContent(
            name="name",
            subscriptions=[
                MetricTypes(
                    metric_type="auth0.api_request.count",
                )
            ],
            destination=DatadogMetricStreamDestination(
                type="datadog",
                configuration=DatadogMetricStreamConfiguration(
                    site="site",
                    api_key="api_key",
                ),
            ),
        ),
    )
    verify_request_count(test_id, "POST", "/metric-streams", None, 1)


def test_metricStreams_get() -> None:
    """Test get endpoint with WireMock"""
    test_id = "metric_streams.get.0"
    client = get_client(test_id)
    client.metric_streams.get(
        id="id",
    )
    verify_request_count(test_id, "GET", "/metric-streams/id", None, 1)


def test_metricStreams_delete() -> None:
    """Test delete endpoint with WireMock"""
    test_id = "metric_streams.delete.0"
    client = get_client(test_id)
    client.metric_streams.delete(
        id="id",
    )
    verify_request_count(test_id, "DELETE", "/metric-streams/id", None, 1)


def test_metricStreams_update() -> None:
    """Test update endpoint with WireMock"""
    test_id = "metric_streams.update.0"
    client = get_client(test_id)
    client.metric_streams.update(
        id="id",
    )
    verify_request_count(test_id, "PATCH", "/metric-streams/id", None, 1)
