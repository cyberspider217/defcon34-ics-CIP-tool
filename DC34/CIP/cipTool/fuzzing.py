"""
Advanced CIP exploration / scanning helpers (opt-in).

WARNING
-------
These routines can generate a large volume of traffic and may disturb
production control systems. Use only on lab / CTF networks you are
authorized to test.

Run from this directory:

    python fuzzing.py
    python fuzzing.py 10.0.0.50,1,0

Or set CIP_PATH environment variable.
"""

from __future__ import annotations

import os
import sys

from pycomm3 import CIPDriver

from classes import CLASSES, class_name

# Target path: CLI arg > env > prompt (no silent hardcoded production IP)
address: str = ""


def resolve_address() -> str:
    global address
    if len(sys.argv) > 1:
        address = sys.argv[1]
    elif os.environ.get("CIP_PATH"):
        address = os.environ["CIP_PATH"]
    elif not address:
        address = input("CIP path (e.g. 10.0.0.50,1,0): ").strip()
    if not address:
        raise SystemExit("No CIP path provided.")
    return address


def print_bytes(value: bytes | bytearray) -> None:
    count = len(value)
    print(f"Result: {count} bytes")
    print("      0  1  2  3  4  5  6  7  8  9 ")
    print("    +-----------------------------+")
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
    print("    +-----------------------------+")
    ascii_preview = "".join(chr(b) if 32 <= b < 127 else "." for b in value)
    print(f"ASCII: {ascii_preview}")


def _class_label(class_id: int) -> str:
    return f"0x{class_id:X}: {class_name(class_id)}"


def cip_list_classes() -> None:
    """List supported CIP classes from the Message Router."""
    with CIPDriver(address) as plc:
        result = plc.generic_message(
            service=0x01,
            class_code=0x02,
            instance=0x01,
            attribute=0x00,
            connected=False,
            unconnected_send=True,
            route_path=True,
        )
        if result.error is not None:
            print(result.error)
            return

        print_bytes(result.value)
        print(f"Num of Classes field: {result.value[0] + result.value[1] * 0x100}")
        for i in range(2, len(result.value) - 1, 2):
            class_code = result.value[i] + result.value[i + 1] * 0x100
            print(f"Class: {_class_label(class_code)}")


def cip_find_class_versions_service3() -> None:
    """Probe class instance 0 with Get_Attribute_List for revision-ish data."""
    with CIPDriver(address) as plc:
        for class_id in range(1, 1000):
            result = plc.generic_message(
                service=0x03,
                class_code=class_id,
                instance=0x00,
                attribute=0x00,
                request_data=b"\x01\x00\x01\x00",
                connected=False,
                unconnected_send=True,
                route_path=True,
            )

            version = 0
            if result.error is None and result.value and len(result.value) > 0:
                print_bytes(result.value)
                version = (
                    result.value[2] + result.value[3] * 0x100
                    if len(result.value) > 3
                    else 0
                )

            if result.error is None:
                print(f"Class: {_class_label(class_id)} v{version}")
            else:
                print(f"?Class: {_class_label(class_id)} = {result.error}")

    print("Done!")


def cip_find_classes_service1() -> None:
    """Probe Get_Attributes_All on instance 1 for class codes 1..0xFF."""
    with CIPDriver(address) as plc:
        for class_id in range(1, 0x100):
            result = plc.generic_message(
                service=0x01,
                class_code=class_id,
                instance=0x01,
                attribute=0x00,
                request_data=b"",
                connected=False,
                unconnected_send=True,
                route_path=True,
            )

            if result.error is None:
                print(f"Class: {_class_label(class_id)}")
                print_bytes(result.value)
            elif result.value and len(result.value) > 1 and result.value[0] != 0x00:
                print(f"?Class: {_class_label(class_id)}")
                print_bytes(result.value)
            else:
                print(f"XClass: {_class_label(class_id)}: {result.error}")

    print("Done!")


def cip_get_class_instance_info() -> None:
    class_code_str = input("Class Code: ")
    class_code = int(class_code_str, 0)

    with CIPDriver(address) as plc:
        result = plc.generic_message(
            service=0x03,
            class_code=class_code,
            instance=0x00,
            attribute=0x00,
            request_data=b"\x02\x00\x02\x00\x03\x00",
            connected=False,
            unconnected_send=True,
            route_path=True,
        )
        if result.error:
            print(result.error)
        if result.value:
            print_bytes(result.value)


def cip_get_all_attributes() -> None:
    class_code = int(input("Class Code: "), 0)
    instance_code = int(input("Instance Code: "), 0)

    with CIPDriver(address) as plc:
        result = plc.generic_message(
            service=0x01,
            class_code=class_code,
            instance=instance_code,
            attribute=0x00,
            connected=False,
            unconnected_send=True,
            route_path=True,
        )
        if result.error:
            print(result.error)
        if result.value:
            print_bytes(result.value)


def cip_get_info() -> None:
    """Identity Get_Attributes_All — same idea as main tool 'who'."""
    with CIPDriver(address) as plc:
        result = plc.generic_message(
            service=0x01,
            class_code=0x01,
            instance=0x01,
            attribute=0x00,
            connected=False,
            unconnected_send=True,
            route_path=True,
        )
        if result.error:
            print(result.error)
        if result.value:
            print_bytes(result.value)


MENU = """
Advanced CIP scanners (lab / CTF only)

  1) Identity info (safe)
  2) List classes via Message Router (usually safe)
  3) Class instance info (prompt)
  4) Get_Attributes_All for class/instance (prompt)
  5) Find classes service 0x01 (NOISY — scans 1..0xFF)
  6) Find class versions service 0x03 (NOISY — scans 1..999)
  q) Quit
"""


def main() -> None:
    resolve_address()
    print(f"Target: {address}")
    print(f"Known class labels loaded: {len(CLASSES)}")

    while True:
        print(MENU)
        choice = input("Select: ").strip().lower()
        if choice in ("q", "quit", "exit"):
            break
        try:
            if choice == "1":
                cip_get_info()
            elif choice == "2":
                cip_list_classes()
            elif choice == "3":
                cip_get_class_instance_info()
            elif choice == "4":
                cip_get_all_attributes()
            elif choice == "5":
                confirm = input("This is noisy. Type YES to continue: ")
                if confirm == "YES":
                    cip_find_classes_service1()
            elif choice == "6":
                confirm = input("This is very noisy. Type YES to continue: ")
                if confirm == "YES":
                    cip_find_class_versions_service3()
            else:
                print("Unknown option.")
        except KeyboardInterrupt:
            print("\nInterrupted.")
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()
