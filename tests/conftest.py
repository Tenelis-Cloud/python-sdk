from __future__ import annotations

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(__file__))

from fake_gateway import KEY, FakeGateway

from tenelis import ClientConfig


@pytest.fixture(scope="session")
def gw():
    g = FakeGateway().start()
    yield g
    g.stop()


@pytest.fixture(params=["curl_cffi", "standard"])
def cfg(gw, request):
    """Every offline test runs against both HTTP backends."""
    gw.fail_next.clear()
    return ClientConfig(api_key=KEY, api_url=gw.url, max_retries=2, backoff_factor=0.001, request_timeout=10, http_backend=request.param)
