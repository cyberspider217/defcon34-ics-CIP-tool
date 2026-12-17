"""Unit tests for CIP class catalog."""

from __future__ import annotations

import classes


class TestClasses:
    def test_identity(self):
        assert classes.class_name(0x01) == "Identity"

    def test_message_router(self):
        assert classes.class_name(0x02) == "Message Router"

    def test_tcp_ip_interface(self):
        assert classes.class_name(0xF5) == "TCP/IP Interface"

    def test_ethernet_link(self):
        assert classes.class_name(0xF6) == "Ethernet Link"

    def test_unknown(self):
        assert "Unknown" in classes.class_name(0xDEAD)

    def test_format_class_label(self):
        label = classes.format_class_label(0x01)
        assert "0x1" in label or "0x01" in label.upper() or "0x1" in label
        assert "Identity" in label

    def test_catalog_has_common_objects(self):
        for code in (0x01, 0x02, 0x04, 0x06, 0xF4, 0xF5, 0xF6):
            assert code in classes.CLASSES
