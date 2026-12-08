import pytest
import random
import inspect
from unittest.mock import Mock

import aioresponses.core
from aiohttp import ClientResponse

@pytest.fixture(autouse=True)
def set_random_seed():
    random.seed(42)
    print("Random seeded to 42")


class _ClientResponseWithStreamWriter(ClientResponse):
    # aiohttp 3.14 requires a stream_writer argument that aioresponses 0.7.x does not pass.
    # Remove once aioresponses supports aiohttp 3.14 (pnuckowski/aioresponses#289).
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("stream_writer", Mock(output_size=0))
        super().__init__(*args, **kwargs)


@pytest.fixture(autouse=True)
def aioresponses_aiohttp_314_compat(monkeypatch):
    if "stream_writer" in inspect.signature(ClientResponse).parameters:
        monkeypatch.setattr(aioresponses.core, "ClientResponse", _ClientResponseWithStreamWriter)
