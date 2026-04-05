from __future__ import annotations

import os

import pytest
import requests
from qa_api.client import AvitoQAClient


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--base-url",
        action="store",
        default=os.environ.get("AVITO_QA_BASE_URL", "https://qa-internship.avito.com"),
        help="Base URL for QA internship API",
    )


@pytest.fixture(scope="session")
def base_url(pytestconfig: pytest.Config) -> str:
    return str(pytestconfig.getoption("--base-url")).rstrip("/")


@pytest.fixture(scope="session")
def http_session() -> requests.Session:
    s = requests.Session()
    s.headers.setdefault("Accept", "application/json")
    return s


@pytest.fixture
def api(base_url: str, http_session: requests.Session) -> AvitoQAClient:
    return AvitoQAClient(base_url, http_session)
