"""
Live integration tests against PLCs on the lab network (typically 10.0.0.x).

Run only these:
    uv run pytest -m integration

Skip them (default offline CI style still runs unit tests if you exclude marker):
    uv run pytest -m "not integration"

Environment overrides:
    CIP_TEST_PATH          default routed path (e.g. 10.0.0.100,1,0)
    CIP_TEST_PATH_DIRECT   ENBT/module IP only
    CIP_TEST_PATH_AENTR    POINT I/O adapter
    CIP_TEST_PATH_DRIVE    PowerFlex / drive
"""

from __future__ import annotations

import os
import re

import pytest

from pycomm3 import CIPDriver

import commands
import data
import util

pytestmark = pytest.mark.integration


# ---------------------------------------------------------------------------
# Discovery
# ---------------------------------------------------------------------------

class TestLiveDiscover:
    def test_discover_finds_ten_dot_devices(self, capsys):
        commands.cmdDiscover()
        out = capsys.readouterr().out
        assert "Discovery finished" in out
        # Lab inventory from prior probe; at least one 10.0.0.x should appear
        assert re.search(r"10\.0\.0\.\d+", out), out
        assert "IP Address" in out
        assert "Product Name" in out
        # Clean output — no raw list-of-dicts dump
        assert "[{'encap_protocol_version'" not in out


# ---------------------------------------------------------------------------
# Connection + Identity on primary path
# ---------------------------------------------------------------------------

class TestLiveConnectAndWho:
    def test_connect_and_who(self, live_path, capsys):
        commands.cmdConnect([live_path])
        out = capsys.readouterr().out
        assert "Connected" in out
        assert live_path in out
        assert data.driver is not None

        commands.cmdWhoMsg()
        out = capsys.readouterr().out
        assert "Device Identity" in out
        assert "Vendor ID" in out
        assert "Product Name" in out
        assert "Serial Number" in out
        # No raw dict primary output
        assert "{'vendor'" not in out

        commands.cmdConnectionStatus()
        status_out = capsys.readouterr().out
        assert "Connected" in status_out or live_path in status_out

        commands.cmdDisconnect()
        assert data.driver is None

    def test_get_attr_vendor_id(self, live_connected, capsys):
        commands.cmdGetAttr(["0x01", "1", "1"])
        out = capsys.readouterr().out
        assert "Get_Attribute_Single" in out
        # Vendor ID is a UINT — expect some hex dump or value, not a hard failure
        assert "Error:" not in out or "Result:" in out

    def test_get_all_identity(self, live_connected, capsys):
        commands.cmdGetAll(["0x01", "1"])
        out = capsys.readouterr().out
        assert "Get_Attributes_All" in out
        assert "Identity" in out

    def test_msg_get_attribute_single(self, live_connected, capsys):
        commands.cmdCustomMsg(["0x0E", "0x01", "1", "7"])
        out = capsys.readouterr().out
        assert "CIP Request" in out
        assert "CIP Response" in out


# ---------------------------------------------------------------------------
# Multiple known lab endpoints
# ---------------------------------------------------------------------------

class TestLiveKnownDevices:
    @pytest.mark.parametrize(
        "path,name_fragment",
        [
            ("10.0.0.100", "ENBT"),
            ("10.0.0.102", "1734"),
            ("10.0.0.109", "PowerFlex"),
        ],
    )
    def test_who_on_known_device(self, path, name_fragment, capsys):
        if not _reachable(path):
            pytest.skip(f"{path} not reachable")
        commands.cmdConnect([path])
        if data.driver is None:
            pytest.skip(f"connect failed for {path}")
        try:
            commands.cmdWhoMsg()
            out = capsys.readouterr().out
            assert "Device Identity" in out
            # Product name often includes the fragment; if parse fails we still want no crash
            assert "Product Name" in out or "fallback" in out.lower()
        finally:
            commands.cmdDisconnect()

    def test_routed_backplane_path(self, capsys):
        path = os.environ.get("CIP_TEST_PATH", "10.0.0.100,1,0")
        if not _reachable(path):
            pytest.skip(f"{path} not reachable")
        commands.cmdConnect([path])
        assert data.driver is not None
        try:
            assert util.is_routed_path(path)
            commands.cmdWhoMsg()
            out = capsys.readouterr().out
            assert "Device Identity" in out or "Error:" in out
        finally:
            commands.cmdDisconnect()


class TestLiveKeyPosAndListClasses:
    def test_key_pos_does_not_crash(self, live_connected, capsys):
        commands.cmdKeyPosMsg()
        out = capsys.readouterr().out
        # Either interpreted mode or a clean error — never a traceback
        assert "Controller Mode" in out or "Error:" in out or "Unexpected" in out

    def test_list_classes_or_graceful_error(self, live_connected, capsys):
        commands.cmdListClasses()
        out = capsys.readouterr().out
        assert (
            "class code" in out.lower()
            or "Identity" in out
            or "Error:" in out
            or "may not support" in out.lower()
        )


class TestLiveSendRequestRouting:
    def test_send_request_identity_bytes(self, live_connected):
        result = util.send_request(0x01, 0x01, 0x01)
        assert result.error is None
        assert isinstance(result.value, (bytes, bytearray))
        assert len(result.value) >= 10


def _reachable(path: str) -> bool:
    try:
        with CIPDriver(path) as plc:
            r = plc.generic_message(service=0x01, class_code=0x01, instance=0x01)
            return r is not None and r.error is None
    except Exception:
        return False
