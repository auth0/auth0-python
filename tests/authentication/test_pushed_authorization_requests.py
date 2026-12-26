import unittest
import json
from decimal import Decimal
from unittest import mock
from urllib.parse import parse_qs

from auth0.authentication.pushed_authorization_requests import PushedAuthorizationRequests


class TestRevokeToken(unittest.TestCase):
    @mock.patch("auth0.authentication.rest.RestClient.post")
    def test_par(self, mock_post):
        a = PushedAuthorizationRequests("my.domain.com", "cid", client_secret="sh!")
        a.pushed_authorization_request(
            response_type="code", redirect_uri="https://example.com/callback"
        )

        args, kwargs = mock_post.call_args

        self.assertEqual(args[0], "https://my.domain.com/oauth/par")
        self.assertEqual(
            kwargs["data"],
            {
                "client_id": "cid",
                "client_secret": "sh!",
                "response_type": "code",
                "redirect_uri": "https://example.com/callback",
            },
        )

    @mock.patch("auth0.authentication.rest.RestClient.post")
    def test_par_custom_params(self, mock_post):
        a = PushedAuthorizationRequests("my.domain.com", "cid", client_secret="sh!")
        a.pushed_authorization_request(
            response_type="code", redirect_uri="https://example.com/callback", foo="bar"
        )

        args, kwargs = mock_post.call_args

        self.assertEqual(args[0], "https://my.domain.com/oauth/par")
        self.assertEqual(
            kwargs["data"],
            {
                "client_id": "cid",
                "client_secret": "sh!",
                "response_type": "code",
                "redirect_uri": "https://example.com/callback",
                "foo": "bar",
            },
        )

    @mock.patch("auth0.authentication.rest.RestClient.post")
    def test_with_authorization_details(self, mock_post):
        a = PushedAuthorizationRequests("my.domain.com", "cid", client_secret="sh!")
        a.pushed_authorization_request(
            response_type="code", 
            redirect_uri="https://example.com/callback", 
            authorization_details=[{"type": "money_transfer", "instructedAmount": {"amount": 2500, "currency": "USD"}}],
        )

        args, kwargs = mock_post.call_args

        actual_data = dict(kwargs["data"])
        authorization_details = json.loads(actual_data.pop("authorization_details"))

        self.assertEqual(args[0], "https://my.domain.com/oauth/par")
        self.assertEqual(
            authorization_details,
            [{"type": "money_transfer", "instructedAmount": {"amount": 2500, "currency": "USD"}}],
        )
        self.assertEqual(
            actual_data,
            {
                "client_id": "cid",
                "client_secret": "sh!",
                "response_type": "code",
                "redirect_uri": "https://example.com/callback",
            },
        )

    @mock.patch("requests.request")
    def test_authorization_details_sent_as_json(self, mock_requests_request):
        response = mock.MagicMock()
        response.status_code = 201
        response.text = '{"request_uri": "urn:example", "expires_in": 30}'
        mock_requests_request.return_value = response

        authorization_details = [{"type": "money_transfer", "instructedAmount": {"amount": 2500, "currency": "USD"}}]
        a = PushedAuthorizationRequests("my.domain.com", "cid", client_secret="sh!")
        a.pushed_authorization_request(
            response_type="code",
            redirect_uri="https://example.com/callback",
            authorization_details=authorization_details,
        )

        args, kwargs = mock_requests_request.call_args
        sent = parse_qs(kwargs["data"])

        self.assertEqual(json.loads(sent["authorization_details"][0]), authorization_details)

    @mock.patch("requests.request")
    def test_authorization_details_json_string_sent_unchanged(self, mock_requests_request):
        response = mock.MagicMock()
        response.status_code = 201
        response.text = '{"request_uri": "urn:example", "expires_in": 30}'
        mock_requests_request.return_value = response

        authorization_details = '[{"type":"money_transfer",  "instructedAmount":{"amount":2500}}]'
        a = PushedAuthorizationRequests("my.domain.com", "cid", client_secret="sh!")
        a.pushed_authorization_request(
            response_type="code",
            redirect_uri="https://example.com/callback",
            authorization_details=authorization_details,
        )

        args, kwargs = mock_requests_request.call_args
        sent = parse_qs(kwargs["data"])

        self.assertEqual(sent["authorization_details"], [authorization_details])

    @mock.patch("requests.request")
    def test_authorization_details_none_is_not_sent(self, mock_requests_request):
        response = mock.MagicMock()
        response.status_code = 201
        response.text = '{"request_uri": "urn:example", "expires_in": 30}'
        mock_requests_request.return_value = response

        a = PushedAuthorizationRequests("my.domain.com", "cid", client_secret="sh!")
        a.pushed_authorization_request(
            response_type="code",
            redirect_uri="https://example.com/callback",
            authorization_details=None,
        )

        args, kwargs = mock_requests_request.call_args

        self.assertNotIn("authorization_details", parse_qs(kwargs["data"]))

    @mock.patch("requests.request")
    def test_authorization_details_dict_raises_value_error(self, mock_requests_request):
        a = PushedAuthorizationRequests("my.domain.com", "cid", client_secret="sh!")

        with self.assertRaises(ValueError) as context:
            a.pushed_authorization_request(
                response_type="code",
                redirect_uri="https://example.com/callback",
                authorization_details={"type": "money_transfer"},
            )

        self.assertNotIn("money_transfer", str(context.exception))
        mock_requests_request.assert_not_called()

    @mock.patch("requests.request")
    def test_authorization_details_not_serializable_raises_type_error(self, mock_requests_request):
        a = PushedAuthorizationRequests("my.domain.com", "cid", client_secret="sh!")

        with self.assertRaises(TypeError):
            a.pushed_authorization_request(
                response_type="code",
                redirect_uri="https://example.com/callback",
                authorization_details=[{"type": "money_transfer", "amount": Decimal("25.00")}],
            )

        mock_requests_request.assert_not_called()

    @mock.patch("auth0.authentication.rest.RestClient.post")
    def test_jar(self, mock_post):
        a = PushedAuthorizationRequests("my.domain.com", "cid", client_secret="sh!")
        a.pushed_authorization_request(
            response_type="code", 
            redirect_uri="https://example.com/callback", 
            request="my-jwt-request",
        )

        args, kwargs = mock_post.call_args

        expected_data = {
            "client_id": "cid",
            "client_secret": "sh!",
            "response_type": "code",
            "redirect_uri": "https://example.com/callback",
            "request": 'my-jwt-request',
        }

        actual_data = kwargs["data"]
        
        self.assertEqual(args[0], "https://my.domain.com/oauth/par")
   
        self.assertEqual(
            json.dumps(actual_data, sort_keys=True), 
            json.dumps(expected_data, sort_keys=True)
        )