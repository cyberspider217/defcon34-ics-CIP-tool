"""Unit tests for util helpers (parsing, formatting, routing, send_request)."""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

import data
import util


class TestParseInt:
    def test_decimal(self):
        assert util.parse_int("14") == 14

    def test_hex_0x(self):
        assert util.parse_int("0x0E") == 0x0E
        assert util.parse_int("0X0e") == 0x0E

    def test_hex_bare_prefix_required_for_hex_letters(self):
        assert util.parse_int("16") == 16

    def test_strips_whitespace(self):
        assert util.parse_int("  0x01  ") == 1

    def test_invalid_raises(self):
        with pytest.raises(ValueError):
            util.parse_int("not-a-number")


class TestParseHexBytes:
    def test_empty(self):
        assert util.parse_hex_bytes("") == b""
        assert util.parse_hex_bytes("   ") == b""

    def test_contiguous(self):
        assert util.parse_hex_bytes("0100") == b"\x01\x00"

    def test_spaced(self):
        assert util.parse_hex_bytes("01 00") == b"\x01\x00"

    def test_0x_prefixed_parts(self):
        assert util.parse_hex_bytes("0x01 0x00") == b"\x01\x00"

    def test_text_prefix(self):
        assert util.parse_hex_bytes("text:hi") == b"hi"

    def test_invalid_raises(self):
        with pytest.raises(ValueError, match="hex"):
            util.parse_hex_bytes("zz qq")


class TestIsRoutedPath:
    def test_none_and_empty(self):
        assert util.is_routed_path(None) is False
        assert util.is_routed_path("") is False

    def test_direct_ip(self):
        assert util.is_routed_path("10.0.0.100") is False

    def test_comma_route(self):
        assert util.is_routed_path("10.0.0.100,1,0") is True

    def test_slash_route(self):
        assert util.is_routed_path("10.0.0.100/1") is True


class TestFormatBytesHex:
    def test_empty(self):
        assert util.format_bytes_hex(b"") == "(empty)"

    def test_short(self):
        assert util.format_bytes_hex(b"\x01\x02") == "01 02"

    def test_truncation(self):
        payload = bytes(range(80))
        out = util.format_bytes_hex(payload, max_len=8)
        assert "..." in out
        assert "80 bytes total" in out


class TestRequireConnection:
    def test_false_when_no_driver(self, capsys):
        data.driver = None
        assert util.require_connection() is False
        captured = capsys.readouterr().out
        assert "Not connected" in captured

    def test_true_when_driver_set(self):
        data.driver = MagicMock()
        assert util.require_connection() is True


class TestPrintHelpers:
    def test_print_kv(self, capsys):
        util.print_kv("Path", "10.0.0.1")
        out = capsys.readouterr().out
        assert "Path" in out
        assert "10.0.0.1" in out

    def test_print_error_sets_last_error(self, capsys):
        util.print_error("boom")
        assert data.lastError == "boom"
        assert "Error: boom" in capsys.readouterr().out

    def test_print_section(self, capsys):
        util.print_section("Title")
        assert "Title" in capsys.readouterr().out

    def test_print_bytes(self, capsys):
        util.print_bytes(b"ABC")
        out = capsys.readouterr().out
        assert "Result: 3 bytes" in out
        assert "41 42 43" in out
        assert "ASCII: ABC" in out

    def test_print_result_ok_bytes(self, capsys, mock_result):
        util.print_result(mock_result(value=b"\x01\x02", error=None))
        out = capsys.readouterr().out
        assert "01 02" in out or "Result:" in out

    def test_print_result_error(self, capsys, mock_result):
        util.print_result(mock_result(value=None, error="Service not supported"))
        out = capsys.readouterr().out
        assert "Service not supported" in out
        assert data.lastError == "Service not supported"

    def test_print_tag_result_ok(self, capsys):
        tag = SimpleNamespace(tag="MyTag", value=42, type="DINT", error=None)
        util.print_tag_result(tag, action="Read")
        out = capsys.readouterr().out
        assert "MyTag" in out
        assert "42" in out
        assert "DINT" in out
        assert "OK" in out

    def test_print_tag_result_error(self, capsys):
        tag = SimpleNamespace(tag="Bad", value=None, type="DINT", error="Path segment error")
        util.print_tag_result(tag)
        out = capsys.readouterr().out
        assert "Path segment error" in out


class TestSendRequest:
    def test_direct_path_no_route_flags(self, mock_result):
        driver = MagicMock()
        driver.__enter__ = MagicMock(return_value=driver)
        driver.__exit__ = MagicMock(return_value=False)
        driver.generic_message.return_value = mock_result(value=b"\x00")
        data.driver = driver
        data.cipPath = "10.0.0.100"

        util.send_request(0x0E, 0x01, 1, 1)

        kwargs = driver.generic_message.call_args.kwargs
        assert kwargs["service"] == 0x0E
        assert kwargs["class_code"] == 0x01
        assert kwargs["instance"] == 1
        assert kwargs["attribute"] == 1
        assert "unconnected_send" not in kwargs
        assert "route_path" not in kwargs

    def test_routed_path_sets_unconnected_send(self, mock_result):
        driver = MagicMock()
        driver.__enter__ = MagicMock(return_value=driver)
        driver.__exit__ = MagicMock(return_value=False)
        driver.generic_message.return_value = mock_result(value=b"\x00")
        data.driver = driver
        data.cipPath = "10.0.0.100,1,0"

        util.send_request(0x01, 0x01, 1, 0, b"\x01\x00")

        kwargs = driver.generic_message.call_args.kwargs
        assert kwargs["connected"] is False
        assert kwargs["unconnected_send"] is True
        assert kwargs["route_path"] is True
        assert kwargs["request_data"] == b"\x01\x00"
