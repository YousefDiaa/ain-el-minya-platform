"""Pytest Configuration and Shared Fixtures for Ain El Minya E2E Test Suite."""
from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import AsyncGenerator

import pytest
import pytest_asyncio

# Ensure working directory root is in sys.path
WORKSPACE_DIR = Path(__file__).resolve().parent.parent
if str(WORKSPACE_DIR) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_DIR))

from e2e_tests.helpers.api_client import AinElMinyaClient
from e2e_tests.helpers.contract_mock_app import (
    create_jwt_token,
    mock_app,
    state,
)
from e2e_tests.helpers.data_generators import SEED_USERS

# Determine target application or live URL
E2E_BASE_URL = os.environ.get("E2E_BASE_URL")


@pytest_asyncio.fixture(autouse=True)
async def clean_state() -> AsyncGenerator[None, None]:
    """Ensure a pristine test state before and after each test execution."""
    state.reset()
    yield
    state.reset()


@pytest_asyncio.fixture
async def unauth_client() -> AsyncGenerator[AinElMinyaClient, None]:
    """Client with no credentials attached."""
    if E2E_BASE_URL:
        client = AinElMinyaClient(base_url=E2E_BASE_URL)
    else:
        client = AinElMinyaClient(app=mock_app)
    try:
        yield client
    finally:
        await client.aclose()


def _make_auth_client(user_key: str) -> AinElMinyaClient:
    """Helper to instantiate client authenticated as specified seed user."""
    user = SEED_USERS[user_key]
    token = create_jwt_token({
        "sub": user["id"],
        "role": user["role"],
        "type": "access",
    })
    refresh = create_jwt_token({
        "sub": user["id"],
        "role": user["role"],
        "type": "refresh",
    })

    if E2E_BASE_URL:
        return AinElMinyaClient(
            base_url=E2E_BASE_URL,
            access_token=token,
            refresh_token=refresh,
        )
    return AinElMinyaClient(
        app=mock_app,
        access_token=token,
        refresh_token=refresh,
    )


@pytest_asyncio.fixture
async def citizen_client() -> AsyncGenerator[AinElMinyaClient, None]:
    """Client authenticated as standard citizen."""
    client = _make_auth_client("citizen")
    try:
        yield client
    finally:
        await client.aclose()


@pytest_asyncio.fixture
async def neighbor_client() -> AsyncGenerator[AinElMinyaClient, None]:
    """Client authenticated as neighboring citizen."""
    client = _make_auth_client("citizen_neighbor")
    try:
        yield client
    finally:
        await client.aclose()


@pytest_asyncio.fixture
async def upvoter_client() -> AsyncGenerator[AinElMinyaClient, None]:
    """Client authenticated as third citizen upvoter."""
    client = _make_auth_client("citizen_upvoter")
    try:
        yield client
    finally:
        await client.aclose()


@pytest_asyncio.fixture
async def field_tech_client() -> AsyncGenerator[AinElMinyaClient, None]:
    """Client authenticated as field technician."""
    client = _make_auth_client("field_tech")
    try:
        yield client
    finally:
        await client.aclose()


@pytest_asyncio.fixture
async def officer_client() -> AsyncGenerator[AinElMinyaClient, None]:
    """Client authenticated as government authority officer."""
    client = _make_auth_client("authority_officer")
    try:
        yield client
    finally:
        await client.aclose()


@pytest_asyncio.fixture
async def supervisor_client() -> AsyncGenerator[AinElMinyaClient, None]:
    """Client authenticated as governorate supervisor."""
    client = _make_auth_client("supervisor")
    try:
        yield client
    finally:
        await client.aclose()


@pytest_asyncio.fixture
async def moderator_client() -> AsyncGenerator[AinElMinyaClient, None]:
    """Client authenticated as content & fraud moderator."""
    client = _make_auth_client("moderator")
    try:
        yield client
    finally:
        await client.aclose()


@pytest_asyncio.fixture
async def admin_client() -> AsyncGenerator[AinElMinyaClient, None]:
    """Client authenticated as super admin."""
    client = _make_auth_client("super_admin")
    try:
        yield client
    finally:
        await client.aclose()
