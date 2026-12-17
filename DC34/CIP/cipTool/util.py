"""Shared CIP request helpers and clean console formatting."""

from __future__ import annotations

import data


def print_blank() -> None:
    print("")


def print_section(title: str) -> None:
    print("")
    print(title)


def print_kv(label: str, value, width: int = 20) -> None:
    print(f"  {label:<{width}}: {value}")


def print_error(message: str) -> None:
    data.lastError = str(message)
    print(f"Error: {message}")


def print_info(message: str) -> None:
    print(message)


def require_connection() -> bool:
    if data.driver is None:
        print("Not connected. Use: connect <cip-path>")
        print("Example: connect 10.0.0.50   or   connect 10.0.0.50,1,0")
        return False
    return True


def is_routed_path(path: str | None) -> bool:
    if not path:
        return False
    return "," in path or "/" in path


def parse_int(value: str) -> int:
    """Parse decimal or 0x-hex integer strings."""
    return int(value.strip(), 0)


def parse_hex_bytes(value: str) -> bytes:
    """Parse hex payload: '0100', '01 00', '0x01 0x00', or empty."""
    value = value.strip()
    if not value:
        return b""
    # Allow plain UTF-8 escape if user prefixes with text:
    if value.startswith("text:"):
        return value[5:].encode("utf-8")
    cleaned = value.replace("0x", "").replace("0X", "").replace(",", " ")
    parts = cleaned.split()
    if len(parts) == 1 and len(parts[0]) % 2 == 0:
        try:
            return bytes.fromhex(parts[0])
        except ValueError:
            pass
    try:
        return bytes(int(p, 16) for p in parts)
    except ValueError as e:
        raise ValueError(
            f"Could not parse data as hex bytes: {value!r}. "
            "Use e.g. 0100 or 01 00, or text:hello"
        ) from e


def format_bytes_hex(value: bytes | bytearray, max_len: int = 64) -> str:
    if not value:
        return "(empty)"
    shown = value[:max_len]
    hex_str = " ".join(f"{b:02x}" for b in shown)
    if len(value) > max_len:
        hex_str += f" ... ({len(value)} bytes total)"
    return hex_str


def print_bytes(value: bytes | bytearray) -> None:
    count = len(value)
    print(f"Result: {count} bytes")
    print("      0  1  2  3  4  5  6  7  8  9 ")
    print("     +----------------------------+")
    for r in range(0, count, 10):
        packed = ""
        max_range = r + 10 if r + 10 < count else count
        for c in range(r, max_range):
            packed += f"{value[c]:02x}"
            if c < max_range - 1:
                packed += " "
        if max_range - r < 10:
            for _ in range(max_range, r + 10):
                packed += "   "
        print(f"{r:04d}|{packed}|")
    print("     +----------------------------+")
    ascii_preview = "".join(chr(b) if 32 <= b < 127 else "." for b in value)
    print(f"ASCII: {ascii_preview}")


def print_result(result, struct=None) -> None:
    if result.error is None:
        if struct is None:
            if isinstance(result.value, (bytes, bytearray)):
                print_bytes(result.value)
            else:
                print(f"Value: {result.value}")
        else:
            print(struct.decode(result.value))
    else:
        print_error(result.error)


def print_tag_result(tag_result, action: str = "Read") -> None:
    """Format a pycomm3 Tag / TagResult-like object for humans."""
    print_section(f"Tag {action}")
    name = getattr(tag_result, "tag", None) or getattr(tag_result, "name", "N/A")
    value = getattr(tag_result, "value", tag_result)
    dtype = getattr(tag_result, "type", None) or getattr(tag_result, "data_type", "N/A")
    error = getattr(tag_result, "error", None)

    print_kv("Tag", name)
    print_kv("Type", dtype if dtype is not None else "N/A")
    if error:
        print_kv("Status", f"Error — {error}")
    else:
        print_kv("Value", value)
        print_kv("Status", "OK")
    print_blank()


def send_request(service_id, class_id, instance_id, attribute_id=0x00, source_buffer=b""):
    with data.driver as plc:
        if is_routed_path(data.cipPath):
            return plc.generic_message(
                service=service_id,
                class_code=class_id,
                instance=instance_id,
                attribute=attribute_id,
                request_data=source_buffer,
                connected=False,
                unconnected_send=True,
                route_path=True,
            )
        return plc.generic_message(
            service=service_id,
            class_code=class_id,
            instance=instance_id,
            attribute=attribute_id,
            request_data=source_buffer,
        )


# Back-compat aliases used by older call sites
printBytes = print_bytes
printResult = print_result
sendRequest = send_request
