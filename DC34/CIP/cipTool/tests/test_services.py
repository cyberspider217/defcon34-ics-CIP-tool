"""Unit tests for services catalog."""

from __future__ import annotations

import services


class TestServices:
    def test_known_get_attribute_single(self):
        assert services.service_name(0x0E) == "Get_Attribute_Single"

    def test_known_get_attributes_all(self):
        assert services.service_name(0x01) == "Get_Attributes_All"

    def test_known_set_attribute_single(self):
        assert services.service_name(0x10) == "Set_Attribute_Single"

    def test_logix_read_tag(self):
        assert "Read_Tag" in services.service_name(0x4C)

    def test_unknown(self):
        assert "Unknown" in services.service_name(0xEE)

    def test_format_services_help_contains_codes(self):
        text = services.format_services_help()
        assert "0x0E" in text
        assert "Get_Attribute_Single" in text
        assert "0x01" in text
        assert "decimal or 0x-hex" in text

    def test_services_dict_non_empty(self):
        assert len(services.SERVICES) >= 15
