import asyncio
import unittest
from unittest.mock import AsyncMock

from . import test_token_verifier as sync_tests
from .test_token_verifier import (
    JWKS_RESPONSE_MIXED_KEYS,
    JWKS_RESPONSE_NO_RSA_KEY,
    RSA_PUB_KEY_1_PEM,
    SKIPPED_KEY_IDS,
)
from auth0.authentication.async_token_verifier import AsyncJwksFetcher
from auth0.authentication.exceptions import TokenValidationError


class TestAsyncJwksFetcher(unittest.IsolatedAsyncioTestCase):
    async def test_cancellation_propagates_without_retry(self):
        fetcher = AsyncJwksFetcher("https://example.invalid/jwks")
        started = asyncio.Event()

        async def get_jwks(url):
            started.set()
            await asyncio.Future()

        fetcher._async_client.get = AsyncMock(side_effect=get_jwks)
        task = asyncio.create_task(fetcher.get_key("test-key"))
        try:
            await asyncio.wait_for(started.wait(), timeout=1)
            task.cancel()
            with self.assertRaises(asyncio.CancelledError):
                await asyncio.wait_for(task, timeout=1)
            self.assertTrue(task.cancelled())
            fetcher._async_client.get.assert_awaited_once()
        finally:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)

    async def test_request_error_still_reports_missing_key(self):
        fetcher = AsyncJwksFetcher("https://example.invalid/jwks")
        fetcher._async_client.get = AsyncMock(side_effect=RuntimeError("request failed"))

        with self.assertRaisesRegex(TokenValidationError, "RSA Public Key"):
            await fetcher.get_key("test-key")

    async def test_get_key_ignores_keys_that_are_not_rsa(self):
        fetcher = AsyncJwksFetcher("https://app.myhosting.com/.well-known/jwks.json")
        fetcher._async_client.get = AsyncMock(return_value=JWKS_RESPONSE_MIXED_KEYS)

        key_1 = await fetcher.get_key("test-key-1")

        self.assertEqual(
            sync_tests.TestJwksFetcher._get_pem_bytes(key_1), RSA_PUB_KEY_1_PEM
        )

    async def test_get_key_fails_with_not_found_for_a_key_that_is_not_rsa(self):
        fetcher = AsyncJwksFetcher("https://app.myhosting.com/.well-known/jwks.json")
        fetcher._async_client.get = AsyncMock(return_value=JWKS_RESPONSE_MIXED_KEYS)

        for key_id in SKIPPED_KEY_IDS:
            with self.assertRaises(TokenValidationError) as err:
                await fetcher.get_key(key_id)
            self.assertEqual(
                str(err.exception), f'RSA Public Key with ID "{key_id}" was not found.'
            )

    async def test_get_key_fails_with_not_found_when_the_jwks_has_no_rsa_key(self):
        fetcher = AsyncJwksFetcher("https://app.myhosting.com/.well-known/jwks.json")
        fetcher._async_client.get = AsyncMock(return_value=JWKS_RESPONSE_NO_RSA_KEY)

        with self.assertRaises(TokenValidationError) as err:
            await fetcher.get_key("test-key-akp")
        self.assertEqual(
            str(err.exception), 'RSA Public Key with ID "test-key-akp" was not found.'
        )
        # The JWKS was just fetched, so it is not fetched again when the key is not found
        self.assertEqual(fetcher._async_client.get.call_count, 1)
