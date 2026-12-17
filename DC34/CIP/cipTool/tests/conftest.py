"""Shared fixtures for CIP tool tests."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

# Ensure cipTool package root is importable (flat modules: data, commands, …)
TOOL_ROOT = Path(__file__).resolve().parents[1]
if str(TOOL_ROOT) not in sys.path:
    sys.path.insert(0, str(TOOL_ROOT))

import data  # noqa: E402


# ---------------------------------------------------------------------------
# Defaults for live lab network (override with env vars)
# ---------------------------------------------------------------------------

DEFAULT_LIVE_PATHS = [
    os.environ.get("CIP_TEST_PATH", "10.0.0.100,1,0"),
    os.environ.get("CIP_TEST_PATH_DIRECT", "10.0.0.100"),
    os.environ.get("CIP_TEST_PATH_AENTR", "10.0.0.102"),
    os.environ.get("CIP_TEST_PATH_DRIVE", "10.0.0.109"),
]


@pytest.fixture(autouse=True)
def reset_session_state():
    """Reset global connection state between every test."""
    old = {
        "driver": data.driver,
        "cipPath": data.cipPath,
        "debug": data.debug,
        "lastError": data.lastError,
    }
    data.driver = None
    data.cipPath = None
    data.debug = False
    data.lastError = None
    yield
    if data.driver is not None:
        try:
            data.driver.close()
        except Exception:
            pass
    data.driver = old["driver"]
    data.cipPath = old["cipPath"]
    data.debug = old["debug"]
    data.lastError = old["lastError"]


@pytest.fixture
def mock_result():
    """Factory for pycomm3-like Tag/generic_message results."""

    def _make(value=b"", error=None, **extra):
        ns = SimpleNamespace(value=value, error=error, **extra)
        return ns

    return _make


@pytest.fixture
def identity_payload():
    """Build a minimal Identity Get_Attributes_All reply (little-endian)."""

    def _build(
        vendor: int = 1,
        product_type: int = 14,
        product_code: int = 54,
        major: int = 32,
        minor: int = 11,
        status: bytes = b"\x60\x00",
        serial: int = 0x00561789,
        product_name: str = "TestController",
    ) -> bytes:
        name = product_name.encode("utf-8")
        return (
            vendor.to_bytes(2, "little")
            + product_type.to_bytes(2, "little")
            + product_code.to_bytes(2, "little")
            + bytes([major, minor])
            + status
            + serial.to_bytes(4, "little")
            + bytes([len(name)])
            + name
        )

    return _build


@pytest.fixture
def mock_cip_driver(mock_result):
    """A MagicMock CIPDriver with context-manager and generic_message."""
    driver = MagicMock()
    driver.connected = True
    driver.__enter__ = MagicMock(return_value=driver)
    driver.__exit__ = MagicMock(return_value=False)
    driver.generic_message.return_value = mock_result(value=b"\x01\x00", error=None)
    driver.open = MagicMock()
    driver.close = MagicMock()
    return driver


@pytest.fixture
def connected_session(mock_cip_driver):
    """Session with a fake connected driver at a routed path."""
    data.driver = mock_cip_driver
    data.cipPath = "10.0.0.100,1,0"
    data.lastError = None
    return mock_cip_driver


def _path_reachable(path: str, timeout: float = 3.0) -> bool:
    """Return True if Identity Get_Attributes_All succeeds on path."""
    try:
        from pycomm3 import CIPDriver

        with CIPDriver(path) as plc:
            # open happens in context; try a light identity read
            result = plc.generic_message(
                service=0x01,
                class_code=0x01,
                instance=0x01,
            )
            return result is not None and result.error is None
    except Exception:
        return False


@pytest.fixture(scope="session")
def live_paths():
    """CIP paths that answer Identity on the lab network."""
    available = [p for p in DEFAULT_LIVE_PATHS if p and _path_reachable(p)]
    return available


@pytest.fixture(scope="session")
def live_path(live_paths):
    """Primary live path or skip the test if none reachable."""
    if not live_paths:
        pytest.skip("No live CIP devices reachable (set CIP_TEST_PATH or join 10.0.0.x)")
    return live_paths[0]


@pytest.fixture
def live_connected(live_path):
    """Open a real CIPDriver session; always closed afterward."""
    from pycomm3 import CIPDriver

    driver = CIPDriver(live_path)
    try:
        driver.open()
    except Exception as e:
        pytest.skip(f"Could not open {live_path}: {e}")
    data.driver = driver
    data.cipPath = live_path
    try:
        yield live_path
    finally:
        try:
            driver.close()
        except Exception:
            pass
        data.driver = None
        data.cipPath = None
