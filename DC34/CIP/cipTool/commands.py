"""Interactive CIP tool commands — clean, labeled output (no raw dict dumps)."""

from __future__ import annotations

import data
import util
import classes
import services
from pycomm3 import CIPDriver, CommError, LogixDriver, Struct, DINT, INT, STRING


# ---------------------------------------------------------------------------
# Connection
# ---------------------------------------------------------------------------

PATH_EXAMPLES = """\
CIP path examples:
  10.0.0.50              Direct to device at that IP
  10.0.0.50,1,0          Backplane port 1, slot 0 (common ControlLogix CPU)
  10.0.0.50,1,1          Ethernet module path to slot 1

Use discover/scan first if you do not know the IP.
"""


def cmdConnect(args: list[str] | None = None) -> None:
    args = args or []
    if data.driver is not None:
        try:
            data.driver.close()
        except Exception:
            pass
        util.print_info(f"Disconnected from {data.cipPath}")
        data.driver = None

    if args:
        path = args[0]
    else:
        print(PATH_EXAMPLES)
        path = input("Enter PLC CIP Path: ").strip()

    if not path:
        util.print_error("No path provided.")
        return

    data.cipPath = path
    data.driver = CIPDriver(data.cipPath)
    data.lastError = None
    try:
        data.driver.open()
        routed = "routed" if util.is_routed_path(path) else "direct"
        util.print_section("Connected")
        util.print_kv("Path", data.cipPath)
        util.print_kv("Mode", routed)
        util.print_blank()
    except CommError as e:
        data.lastError = str(e)
        data.driver = None
        util.print_error(f"Failed to connect to {path}")
        util.print_info(f"  Detail: {e}")
        util.print_info("  Check IP, VLAN/Wi-Fi, and path (slot numbers).")


def cmdReconnect(args: list[str] | None = None) -> None:
    if data.cipPath is None:
        util.print_error("No previous path. Use: connect <cip-path>")
        return
    data.driver = CIPDriver(data.cipPath)
    try:
        data.driver.open()
        util.print_info(f"Reconnected to {data.cipPath}")
    except CommError as e:
        data.lastError = str(e)
        data.driver = None
        util.print_error(f"Reconnect failed: {e}")


def cmdDisconnect(args: list[str] | None = None) -> None:
    if data.driver is not None:
        try:
            data.driver.close()
        except Exception:
            pass
        data.driver = None
        util.print_info("Disconnected")
    else:
        util.print_info("Not connected to a device")


def cmdPrintCipPath(args: list[str] | None = None) -> None:
    if data.cipPath:
        util.print_section("CIP Path")
        util.print_kv("Path", data.cipPath)
        util.print_kv("Mode", "routed" if util.is_routed_path(data.cipPath) else "direct")
        util.print_blank()
    else:
        util.print_info("No CIP path set. Use: connect <cip-path>")


def cmdConnectionStatus(args: list[str] | None = None) -> None:
    util.print_section("Connection Status")
    if data.driver is None:
        util.print_kv("State", "Not connected")
        util.print_kv("Path", data.cipPath or "(none)")
    else:
        connected = bool(getattr(data.driver, "connected", True))
        util.print_kv("State", "Connected" if connected else "Driver present (may be stale)")
        util.print_kv("Path", data.cipPath or "(none)")
        util.print_kv("Mode", "routed" if util.is_routed_path(data.cipPath) else "direct")
    if data.lastError:
        util.print_kv("Last error", data.lastError)
    util.print_blank()


# ---------------------------------------------------------------------------
# Discovery & identity
# ---------------------------------------------------------------------------

def cmdDiscover(args: list[str] | None = None) -> None:
    util.print_info("Discovering EtherNet/IP devices on the local network...")
    try:
        devices = CIPDriver.discover()
    except Exception as e:
        util.print_error(f"Discovery failed: {e}")
        return

    if not devices:
        util.print_info("No devices discovered.")
        util.print_info("Confirm you are on the PLC network / village Wi-Fi.")
        return

    for idx, device in enumerate(devices):
        util.print_section(f"Device #{idx + 1}")
        util.print_kv("IP Address", device.get("ip_address", "N/A"))
        util.print_kv("Vendor", device.get("vendor", "N/A"))
        util.print_kv("Product Name", device.get("product_name", "N/A"))
        util.print_kv("Product Type", device.get("product_type", "N/A"))
        util.print_kv("Product Code", device.get("product_code", "N/A"))
        revision = device.get("revision", {}) or {}
        if isinstance(revision, dict):
            rev = f"{revision.get('major', '?')}.{revision.get('minor', '?')}"
        else:
            rev = str(revision)
        util.print_kv("Revision", rev)
        util.print_kv("Serial", device.get("serial", "N/A"))
        util.print_kv("State", device.get("state", "N/A"))
        status = device.get("status", b"")
        if isinstance(status, (bytes, bytearray)):
            status_hex = util.format_bytes_hex(status)
        else:
            status_hex = str(status)
        util.print_kv("Status", status_hex)
        util.print_kv("Encap Version", device.get("encap_protocol_version", "N/A"))

    util.print_blank()
    util.print_info(f"Discovery finished. Found {len(devices)} device(s).")
    util.print_info("Connect with: connect <ip>   or   connect <ip>,1,0")


def cmdWhoMsg(args: list[str] | None = None) -> None:
    """Get_Attributes_All on Identity Object (class 0x01, instance 1)."""
    if not util.require_connection():
        return

    result = util.send_request(0x01, 0x01, 0x01)
    if result.error is not None:
        util.print_error(result.error)
        return

    raw = result.value if hasattr(result, "value") else result
    device = None

    if isinstance(raw, (bytes, bytearray)):
        try:
            offset = 0
            vendor = int.from_bytes(raw[offset:offset + 2], "little"); offset += 2
            product_type = int.from_bytes(raw[offset:offset + 2], "little"); offset += 2
            product_code = int.from_bytes(raw[offset:offset + 2], "little"); offset += 2
            major = raw[offset]; minor = raw[offset + 1]; offset += 2
            status = raw[offset:offset + 2]; offset += 2
            serial = int.from_bytes(raw[offset:offset + 4], "little"); offset += 4
            name_len = raw[offset]; offset += 1
            product_name = raw[offset:offset + name_len].decode("utf-8", errors="replace")
            device = {
                "vendor": vendor,
                "product_type": product_type,
                "product_code": product_code,
                "revision": {"major": major, "minor": minor},
                "status": status,
                "serial": serial,
                "product_name": product_name,
            }
        except Exception:
            device = None
    elif isinstance(raw, dict):
        device = raw

    if not device:
        util.print_info("Raw CIP reply (fallback):")
        if isinstance(raw, (bytes, bytearray)):
            util.print_bytes(raw)
        else:
            util.print_info(repr(raw))
        return

    util.print_section("Device Identity (CIP Who)")
    util.print_kv("Vendor ID", device.get("vendor", "N/A"))
    util.print_kv("Product Type", device.get("product_type", "N/A"))
    util.print_kv("Product Code", device.get("product_code", "N/A"))
    revision = device.get("revision", {})
    if isinstance(revision, dict):
        util.print_kv("Revision", f"{revision.get('major', '?')}.{revision.get('minor', '?')}")
    else:
        util.print_kv("Revision", revision)
    status = device.get("status", b"")
    if isinstance(status, (bytes, bytearray)):
        util.print_kv("Status (hex)", util.format_bytes_hex(status))
    else:
        util.print_kv("Status", status)
    util.print_kv("Serial Number", device.get("serial", "N/A"))
    util.print_kv("Product Name", device.get("product_name", "N/A"))
    util.print_blank()


def cmdKeyPosMsg(args: list[str] | None = None) -> None:
    """Read Identity status attribute and interpret keyswitch-related bits."""
    if not util.require_connection():
        return

    result = util.send_request(0x0E, 0x01, 0x01, 0x05)
    if result.error is not None:
        util.print_error(result.error)
        return

    value = result.value
    if not value or len(value) < 2:
        util.print_error("Unexpected response length for status attribute.")
        if value:
            util.print_bytes(value)
        return

    mode_byte = value[0]
    key_byte = value[1]

    if mode_byte & 0b01110000 == 0b01110000:
        mode_name = "Program"
    elif mode_byte & 0b01100000 == 0b01100000:
        mode_name = "Run"
    else:
        mode_name = "Unknown / other"

    if key_byte & 0b00110000 == 0b00110000:
        key_name = "Remote"
    elif key_byte & 0b00100000 == 0b00100000:
        key_name = "Program"
    elif key_byte & 0b00010000 == 0b00010000:
        key_name = "Run"
    else:
        key_name = "Unknown / other"

    util.print_section("Controller Mode / Key Position")
    util.print_kv("Mode", mode_name)
    util.print_kv("Key Position", key_name)
    util.print_kv("Status bytes", util.format_bytes_hex(value[:2]))
    util.print_blank()


def cmdProgNameMsg(args: list[str] | None = None) -> None:
    """Get program name via Get_Attribute_List on vendor extended device object."""
    if not util.require_connection():
        return

    result = util.send_request(0x03, 0x64, 0x01, 0x00, b"\x01\x00\x01\x00")
    if result.error is not None:
        util.print_error(result.error)
        return

    raw = result.value
    name = None

    # Prefer struct decode when payload looks structured
    try:
        msg_struct = Struct(INT, DINT, STRING("name"))
        decoded = msg_struct.decode(raw)
        if isinstance(decoded, dict):
            name = decoded.get("name")
        else:
            name = getattr(decoded, "name", None)
    except Exception:
        name = None

    if name is None and isinstance(raw, dict):
        name = raw.get("name")

    util.print_section("Program Name")
    if name is not None:
        util.print_kv("Name", name)
    else:
        util.print_info("  Could not decode name; raw reply:")
        if isinstance(raw, (bytes, bytearray)):
            util.print_bytes(raw)
        else:
            util.print_info(f"  {raw!r}")
    util.print_blank()


# ---------------------------------------------------------------------------
# Tags
# ---------------------------------------------------------------------------

def cmdListTags(args: list[str] | None = None) -> None:
    if not util.require_connection():
        return
    if not data.cipPath:
        util.print_error("No CIP path set.")
        return

    try:
        with LogixDriver(data.cipPath) as plc:
            tag_list = plc.get_tag_list()
    except Exception as e:
        util.print_error(f"Tag list failed: {e}")
        return

    util.print_info(f"Found {len(tag_list)} tag(s).")

    for tag in tag_list:
        name = tag.get("tag_name", "N/A")
        dtype = tag.get("data_type_name", "N/A")
        ttype = tag.get("tag_type", "N/A")
        access = tag.get("external_access", "N/A")
        dims = tag.get("dimensions", [0, 0, 0])
        is_alias = tag.get("alias", False)

        util.print_section(f"Tag: {name}")
        util.print_kv("Type", f"{dtype} ({ttype})")
        if is_alias:
            util.print_kv("Alias", "Yes")
        util.print_kv("Access", access)
        util.print_kv("Dimensions", dims)

        if ttype == "struct" and "data_type" in tag:
            dt = tag["data_type"]
            if isinstance(dt, dict) and "attributes" in dt:
                attrs = dt["attributes"]
                shown = ", ".join(attrs[:8])
                if len(attrs) > 8:
                    shown += " ..."
                util.print_kv("Members", shown)

    util.print_blank()
    util.print_info("Tag list complete.")


def cmdTagRead(args: list[str] | None = None) -> None:
    args = args or []
    if not util.require_connection():
        return

    if args:
        tag_name = args[0]
    else:
        tag_name = input("Tag Name: ").strip()
    if not tag_name:
        util.print_error("No tag name provided.")
        return

    try:
        with LogixDriver(data.cipPath) as plc:
            value = plc.read(tag_name)
        util.print_tag_result(value, action="Read")
    except Exception as e:
        util.print_error(f"Read failed: {e}")


def _coerce_write_value(tag_type: str, tag_value: str):
    t = (tag_type or "").upper()
    if t in ("DINT", "INT", "SINT", "LINT", "UINT", "USINT", "UDINT", "ULINT"):
        return int(tag_value, 0)
    if t in ("REAL", "LREAL", "FLOAT"):
        return float(tag_value)
    if t in ("BOOL", "BOOLEAN"):
        return tag_value.strip().lower() in ("1", "true", "yes", "on")
    if t in ("STRING", "SHORT_STRING"):
        return tag_value
    # Try int then float then leave as string
    try:
        return int(tag_value, 0)
    except ValueError:
        pass
    try:
        return float(tag_value)
    except ValueError:
        return tag_value


def cmdTagWrite(args: list[str] | None = None) -> None:
    args = args or []
    if not util.require_connection():
        return

    if len(args) >= 2:
        tag_name = args[0]
        tag_value = " ".join(args[1:])
    else:
        tag_name = input("Tag Name: ").strip() if not args else args[0]
        tag_value = input("Tag Value: ").strip()

    if not tag_name:
        util.print_error("No tag name provided.")
        return

    try:
        with LogixDriver(data.cipPath) as plc:
            current = plc.read(tag_name)
            if getattr(current, "error", None):
                util.print_error(f"Cannot read tag before write: {current.error}")
                return
            tag_type = getattr(current, "type", None) or ""
            coerced = _coerce_write_value(tag_type, tag_value)
            result = plc.write((tag_name, coerced))
        util.print_tag_result(result, action="Write")
        util.print_kv("Coerced as", f"{tag_type} → {coerced!r}")
        util.print_blank()
    except Exception as e:
        util.print_error(f"Write failed: {e}")


# ---------------------------------------------------------------------------
# Custom / exploratory CIP
# ---------------------------------------------------------------------------

def cmdCustomMsg(args: list[str] | None = None) -> None:
    """Send a generic CIP message.

    Usage: msg <service> <class> <instance> [attribute] [hex-data]
    """
    args = args or []
    if not util.require_connection():
        return

    try:
        if len(args) >= 3:
            msg_service = util.parse_int(args[0])
            msg_class = util.parse_int(args[1])
            msg_instance = util.parse_int(args[2])
            msg_attribute = util.parse_int(args[3]) if len(args) >= 4 else 0
            msg_data = util.parse_hex_bytes(args[4]) if len(args) >= 5 else b""
        else:
            print("Custom CIP message (values may be decimal or 0x-hex)")
            print(services.format_services_help())
            msg_service = util.parse_int(input("Service: "))
            msg_class = util.parse_int(input("Class: "))
            msg_instance = util.parse_int(input("Instance: "))
            attr_raw = input("Attribute [0]: ").strip()
            msg_attribute = util.parse_int(attr_raw) if attr_raw else 0
            data_raw = input("Request data (hex, optional): ").strip()
            msg_data = util.parse_hex_bytes(data_raw) if data_raw else b""
    except ValueError as e:
        util.print_error(str(e))
        return

    util.print_section("CIP Request")
    util.print_kv("Service", f"0x{msg_service:02X} — {services.service_name(msg_service)}")
    util.print_kv("Class", classes.format_class_label(msg_class))
    util.print_kv("Instance", msg_instance)
    util.print_kv("Attribute", msg_attribute)
    util.print_kv("Data", util.format_bytes_hex(msg_data))

    result = util.send_request(msg_service, msg_class, msg_instance, msg_attribute, msg_data)
    util.print_section("CIP Response")
    if result.error is not None:
        util.print_error(result.error)
        if result.value:
            util.print_bytes(result.value)
    else:
        util.print_kv("Status", "OK")
        if isinstance(result.value, (bytes, bytearray)):
            util.print_bytes(result.value)
        else:
            util.print_kv("Value", result.value)
    util.print_blank()


def cmdGetAttr(args: list[str] | None = None) -> None:
    """Get_Attribute_Single (0x0E).

    Usage: get-attr <class> <instance> <attribute>
    """
    args = args or []
    if not util.require_connection():
        return

    try:
        if len(args) >= 3:
            class_id = util.parse_int(args[0])
            instance_id = util.parse_int(args[1])
            attribute_id = util.parse_int(args[2])
        else:
            class_id = util.parse_int(input("Class: "))
            instance_id = util.parse_int(input("Instance: "))
            attribute_id = util.parse_int(input("Attribute: "))
    except ValueError as e:
        util.print_error(str(e))
        return

    util.print_section("Get_Attribute_Single")
    util.print_kv("Class", classes.format_class_label(class_id))
    util.print_kv("Instance", instance_id)
    util.print_kv("Attribute", attribute_id)

    result = util.send_request(0x0E, class_id, instance_id, attribute_id)
    if result.error is not None:
        util.print_error(result.error)
    elif isinstance(result.value, (bytes, bytearray)):
        util.print_bytes(result.value)
    else:
        util.print_kv("Value", result.value)
    util.print_blank()


def cmdGetAll(args: list[str] | None = None) -> None:
    """Get_Attributes_All (0x01).

    Usage: get-all <class> <instance>
    """
    args = args or []
    if not util.require_connection():
        return

    try:
        if len(args) >= 2:
            class_id = util.parse_int(args[0])
            instance_id = util.parse_int(args[1])
        else:
            class_id = util.parse_int(input("Class: "))
            instance_id = util.parse_int(input("Instance: "))
    except ValueError as e:
        util.print_error(str(e))
        return

    util.print_section("Get_Attributes_All")
    util.print_kv("Class", classes.format_class_label(class_id))
    util.print_kv("Instance", instance_id)

    result = util.send_request(0x01, class_id, instance_id)
    if result.error is not None:
        util.print_error(result.error)
    elif isinstance(result.value, (bytes, bytearray)):
        util.print_bytes(result.value)
    else:
        util.print_kv("Value", result.value)
    util.print_blank()


def cmdListClasses(args: list[str] | None = None) -> None:
    """List object classes reported by the Message Router (class 0x02)."""
    if not util.require_connection():
        return

    util.print_section("Message Router — supported classes")
    result = util.send_request(0x01, 0x02, 0x01)
    if result.error is not None:
        util.print_error(result.error)
        util.print_info("Device may not support Get_Attributes_All on the Message Router.")
        return

    raw = result.value
    if not isinstance(raw, (bytes, bytearray)) or len(raw) < 2:
        util.print_info("Unexpected response:")
        util.print_info(repr(raw))
        return

    # First UINT is often the count of class codes (little-endian)
    count = raw[0] + (raw[1] << 8)
    util.print_kv("Count field", count)

    found = 0
    for i in range(2, len(raw) - 1, 2):
        class_code = raw[i] + (raw[i + 1] << 8)
        util.print_info(f"  {classes.format_class_label(class_code)}")
        found += 1

    util.print_blank()
    util.print_info(f"Listed {found} class code(s). Names are educational guesses.")


def cmdClassInfo(args: list[str] | None = None) -> None:
    """Query class-level attributes (instance 0) via Get_Attribute_List.

    Usage: class-info <class>
    """
    args = args or []
    if not util.require_connection():
        return

    try:
        if args:
            class_id = util.parse_int(args[0])
        else:
            class_id = util.parse_int(input("Class: "))
    except ValueError as e:
        util.print_error(str(e))
        return

    # Request class attrs 2 (max instance) and 3 (number of instances) when present
    util.print_section("Class Info")
    util.print_kv("Class", classes.format_class_label(class_id))

    result = util.send_request(
        0x03, class_id, 0x00, 0x00, b"\x02\x00\x02\x00\x03\x00"
    )
    if result.error is not None:
        util.print_error(result.error)
        util.print_info("Trying Get_Attributes_All on class instance 0...")
        result = util.send_request(0x01, class_id, 0x00)
        if result.error is not None:
            util.print_error(result.error)
            return

    if isinstance(result.value, (bytes, bytearray)):
        util.print_bytes(result.value)
    else:
        util.print_kv("Value", result.value)
    util.print_blank()


def cmdDebug(args: list[str] | None = None) -> None:
    args = args or []
    if not args:
        util.print_info(f"Debug is {'ON' if data.debug else 'OFF'}")
        util.print_info("Usage: debug on | debug off")
        return
    mode = args[0].lower()
    if mode in ("on", "1", "true"):
        data.debug = True
        util.print_info("Debug ON — full tracebacks will be shown.")
    elif mode in ("off", "0", "false"):
        data.debug = False
        util.print_info("Debug OFF.")
    else:
        util.print_error("Usage: debug on | debug off")


def cmdServicesHelp(args: list[str] | None = None) -> None:
    print(services.format_services_help())
