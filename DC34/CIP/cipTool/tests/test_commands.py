"""Unit tests for commands module (mocked drivers — no live PLC required)."""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest
from pycomm3 import CommError

import commands
import data


# ---------------------------------------------------------------------------
# Connection lifecycle
# ---------------------------------------------------------------------------

class TestConnect:
    @patch("commands.CIPDriver")
    def test_connect_success_direct(self, mock_cls, capsys):
        instance = MagicMock()
        mock_cls.return_value = instance

        commands.cmdConnect(["10.0.0.100"])

        mock_cls.assert_called_once_with("10.0.0.100")
        instance.open.assert_called_once()
        assert data.cipPath == "10.0.0.100"
        assert data.driver is instance
        out = capsys.readouterr().out
        assert "Connected" in out
        assert "direct" in out

    @patch("commands.CIPDriver")
    def test_connect_success_routed(self, mock_cls, capsys):
        instance = MagicMock()
        mock_cls.return_value = instance

        commands.cmdConnect(["10.0.0.100,1,0"])

        out = capsys.readouterr().out
        assert "routed" in out
        assert data.cipPath == "10.0.0.100,1,0"

    @patch("commands.CIPDriver")
    def test_connect_failure(self, mock_cls, capsys):
        instance = MagicMock()
        instance.open.side_effect = CommError("timeout")
        mock_cls.return_value = instance

        commands.cmdConnect(["10.0.0.250"])

        assert data.driver is None
        assert data.lastError is not None
        out = capsys.readouterr().out
        assert "Failed to connect" in out

    def test_connect_empty_path(self, capsys):
        commands.cmdConnect([""])
        out = capsys.readouterr().out
        assert "No path" in out

    @patch("commands.CIPDriver")
    def test_connect_closes_previous(self, mock_cls, connected_session):
        old = connected_session
        new = MagicMock()
        mock_cls.return_value = new

        commands.cmdConnect(["10.0.0.102"])

        old.close.assert_called()
        assert data.driver is new


class TestDisconnectReconnectStatus:
    def test_disconnect_when_connected(self, connected_session, capsys):
        commands.cmdDisconnect()
        connected_session.close.assert_called()
        assert data.driver is None
        assert "Disconnected" in capsys.readouterr().out

    def test_disconnect_when_not_connected(self, capsys):
        commands.cmdDisconnect()
        assert "Not connected" in capsys.readouterr().out

    @patch("commands.CIPDriver")
    def test_reconnect(self, mock_cls, connected_session, capsys):
        data.cipPath = "10.0.0.100,1,0"
        new = MagicMock()
        mock_cls.return_value = new

        commands.cmdReconnect()

        new.open.assert_called_once()
        assert "Reconnected" in capsys.readouterr().out

    def test_reconnect_without_path(self, capsys):
        data.cipPath = None
        commands.cmdReconnect()
        assert "No previous path" in capsys.readouterr().out

    def test_status_not_connected(self, capsys):
        commands.cmdConnectionStatus()
        out = capsys.readouterr().out
        assert "Not connected" in out

    def test_status_connected(self, connected_session, capsys):
        commands.cmdConnectionStatus()
        out = capsys.readouterr().out
        assert "Connected" in out
        assert "10.0.0.100,1,0" in out

    def test_path_command(self, connected_session, capsys):
        commands.cmdPrintCipPath()
        out = capsys.readouterr().out
        assert "10.0.0.100,1,0" in out
        assert "routed" in out


# ---------------------------------------------------------------------------
# Discovery / identity
# ---------------------------------------------------------------------------

class TestDiscover:
    @patch("commands.CIPDriver.discover")
    def test_discover_formats_devices(self, mock_discover, capsys):
        mock_discover.return_value = [
            {
                "ip_address": "10.0.0.100",
                "vendor": "Rockwell Automation/Allen-Bradley",
                "product_name": "1756-ENBT/A",
                "product_type": "Communications Adapter",
                "product_code": 58,
                "revision": {"major": 6, "minor": 6},
                "serial": "00561789",
                "state": 3,
                "status": b"`\x00",
                "encap_protocol_version": 1,
            }
        ]
        commands.cmdDiscover()
        out = capsys.readouterr().out
        assert "10.0.0.100" in out
        assert "1756-ENBT/A" in out
        assert "6.6" in out
        assert "Found 1 device" in out
        # Must not dump raw dict repr as primary UX
        assert "[{'ip_address'" not in out

    @patch("commands.CIPDriver.discover")
    def test_discover_empty(self, mock_discover, capsys):
        mock_discover.return_value = []
        commands.cmdDiscover()
        out = capsys.readouterr().out
        assert "No devices" in out

    @patch("commands.CIPDriver.discover")
    def test_discover_exception(self, mock_discover, capsys):
        mock_discover.side_effect = OSError("network down")
        commands.cmdDiscover()
        assert "Discovery failed" in capsys.readouterr().out


class TestWho:
    def test_who_requires_connection(self, capsys):
        commands.cmdWhoMsg()
        assert "Not connected" in capsys.readouterr().out

    def test_who_parses_identity(self, connected_session, mock_result, identity_payload, capsys):
        payload = identity_payload(product_name="LabPLC", vendor=1, major=5, minor=2)
        connected_session.generic_message.return_value = mock_result(value=payload, error=None)

        commands.cmdWhoMsg()
        out = capsys.readouterr().out
        assert "Device Identity" in out
        assert "LabPLC" in out
        assert "5.2" in out
        assert "Vendor ID" in out
        assert "{'vendor'" not in out

    def test_who_error(self, connected_session, mock_result, capsys):
        connected_session.generic_message.return_value = mock_result(
            value=None, error="Path destination unknown"
        )
        commands.cmdWhoMsg()
        assert "Path destination unknown" in capsys.readouterr().out

    def test_who_fallback_raw(self, connected_session, mock_result, capsys):
        connected_session.generic_message.return_value = mock_result(value=b"\x00", error=None)
        commands.cmdWhoMsg()
        out = capsys.readouterr().out
        assert "fallback" in out.lower() or "Raw" in out


class TestKeyPos:
    def test_key_pos_run_remote(self, connected_session, mock_result, capsys):
        # mode run-ish: bits 01100000, key remote: bits 00110000
        connected_session.generic_message.return_value = mock_result(
            value=bytes([0b01100000, 0b00110000]), error=None
        )
        commands.cmdKeyPosMsg()
        out = capsys.readouterr().out
        assert "Mode" in out
        assert "Run" in out
        assert "Remote" in out
        # should not spam duplicate unlabeled binary-only lines as primary
        assert "Controller Mode" in out

    def test_key_pos_short_payload(self, connected_session, mock_result, capsys):
        connected_session.generic_message.return_value = mock_result(value=b"\x01", error=None)
        commands.cmdKeyPosMsg()
        assert "Unexpected" in capsys.readouterr().out


class TestProgName:
    def test_prog_name_error(self, connected_session, mock_result, capsys):
        connected_session.generic_message.return_value = mock_result(
            value=None, error="Object does not exist"
        )
        commands.cmdProgNameMsg()
        assert "Object does not exist" in capsys.readouterr().out


# ---------------------------------------------------------------------------
# Tags
# ---------------------------------------------------------------------------

class TestTags:
    def test_list_tags_format(self, connected_session, capsys):
        tags = [
            {
                "tag_name": "Counter",
                "data_type_name": "DINT",
                "tag_type": "atomic",
                "external_access": "Read/Write",
                "dimensions": [0, 0, 0],
                "alias": False,
            },
            {
                "tag_name": "Motor",
                "data_type_name": "MOTOR_UDT",
                "tag_type": "struct",
                "external_access": "Read Only",
                "dimensions": [0, 0, 0],
                "alias": False,
                "data_type": {"attributes": ["Speed", "Enable", "Fault", "a", "b", "c", "d", "e", "f"]},
            },
        ]
        plc = MagicMock()
        plc.get_tag_list.return_value = tags
        plc.__enter__ = MagicMock(return_value=plc)
        plc.__exit__ = MagicMock(return_value=False)

        with patch("commands.LogixDriver", return_value=plc):
            commands.cmdListTags()

        out = capsys.readouterr().out
        assert "Counter" in out
        assert "DINT" in out
        assert "Motor" in out
        assert "Members" in out
        assert "{'tag_name'" not in out
        assert "Tag list complete" in out

    def test_tag_read(self, connected_session, capsys):
        tag = SimpleNamespace(tag="Counter", value=7, type="DINT", error=None)
        plc = MagicMock()
        plc.read.return_value = tag
        plc.__enter__ = MagicMock(return_value=plc)
        plc.__exit__ = MagicMock(return_value=False)

        with patch("commands.LogixDriver", return_value=plc):
            commands.cmdTagRead(["Counter"])

        out = capsys.readouterr().out
        assert "Counter" in out
        assert "7" in out
        plc.read.assert_called_with("Counter")

    def test_tag_write_dint(self, connected_session, capsys):
        current = SimpleNamespace(tag="Counter", value=1, type="DINT", error=None)
        written = SimpleNamespace(tag="Counter", value=42, type="DINT", error=None)
        plc = MagicMock()
        plc.read.return_value = current
        plc.write.return_value = written
        plc.__enter__ = MagicMock(return_value=plc)
        plc.__exit__ = MagicMock(return_value=False)

        with patch("commands.LogixDriver", return_value=plc):
            commands.cmdTagWrite(["Counter", "42"])

        plc.write.assert_called_once()
        args = plc.write.call_args[0][0]
        assert args == ("Counter", 42)
        out = capsys.readouterr().out
        assert "Write" in out

    def test_coerce_write_value_types(self):
        assert commands._coerce_write_value("DINT", "10") == 10
        assert commands._coerce_write_value("DINT", "0x10") == 16
        assert commands._coerce_write_value("REAL", "1.5") == 1.5
        assert commands._coerce_write_value("BOOL", "true") is True
        assert commands._coerce_write_value("BOOL", "0") is False
        assert commands._coerce_write_value("STRING", "hello") == "hello"


# ---------------------------------------------------------------------------
# Custom CIP messaging
# ---------------------------------------------------------------------------

class TestMessaging:
    def test_msg_with_args(self, connected_session, mock_result, capsys):
        connected_session.generic_message.return_value = mock_result(
            value=b"\x01\x00", error=None
        )
        commands.cmdCustomMsg(["0x0E", "0x01", "1", "1"])
        out = capsys.readouterr().out
        assert "CIP Request" in out
        assert "Get_Attribute_Single" in out
        assert "Identity" in out
        assert "CIP Response" in out
        assert "OK" in out

        kwargs = connected_session.generic_message.call_args.kwargs
        assert kwargs["service"] == 0x0E
        assert kwargs["class_code"] == 0x01
        assert kwargs["instance"] == 1
        assert kwargs["attribute"] == 1

    def test_msg_with_hex_data(self, connected_session, mock_result):
        connected_session.generic_message.return_value = mock_result(value=b"", error=None)
        commands.cmdCustomMsg(["0x03", "0x01", "1", "0", "01 00 01 00"])
        kwargs = connected_session.generic_message.call_args.kwargs
        assert kwargs["request_data"] == b"\x01\x00\x01\x00"

    def test_get_attr(self, connected_session, mock_result, capsys):
        connected_session.generic_message.return_value = mock_result(
            value=b"\x01\x00", error=None
        )
        commands.cmdGetAttr(["0x01", "1", "1"])
        out = capsys.readouterr().out
        assert "Get_Attribute_Single" in out
        kwargs = connected_session.generic_message.call_args.kwargs
        assert kwargs["service"] == 0x0E

    def test_get_all(self, connected_session, mock_result, capsys):
        connected_session.generic_message.return_value = mock_result(
            value=b"\x00\x01", error=None
        )
        commands.cmdGetAll(["0xF5", "1"])
        out = capsys.readouterr().out
        assert "Get_Attributes_All" in out
        assert "TCP/IP" in out
        kwargs = connected_session.generic_message.call_args.kwargs
        assert kwargs["service"] == 0x01
        assert kwargs["class_code"] == 0xF5

    def test_list_classes(self, connected_session, mock_result, capsys):
        # count=2, then class 0x01 and 0x02
        payload = b"\x02\x00" + b"\x01\x00" + b"\x02\x00"
        connected_session.generic_message.return_value = mock_result(
            value=payload, error=None
        )
        commands.cmdListClasses()
        out = capsys.readouterr().out
        assert "Identity" in out
        assert "Message Router" in out
        assert "Listed 2" in out

    def test_class_info_fallback(self, connected_session, mock_result, capsys):
        # first call fails, second (get all) succeeds
        connected_session.generic_message.side_effect = [
            mock_result(value=None, error="Attribute not supported"),
            mock_result(value=b"\x01\x02", error=None),
        ]
        commands.cmdClassInfo(["0x01"])
        out = capsys.readouterr().out
        assert "Class Info" in out
        assert connected_session.generic_message.call_count == 2


class TestDebugAndServices:
    def test_debug_toggle(self, capsys):
        commands.cmdDebug(["on"])
        assert data.debug is True
        commands.cmdDebug(["off"])
        assert data.debug is False
        commands.cmdDebug([])
        out = capsys.readouterr().out
        assert "OFF" in out or "ON" in out

    def test_services_help(self, capsys):
        commands.cmdServicesHelp()
        out = capsys.readouterr().out
        assert "0x0E" in out
