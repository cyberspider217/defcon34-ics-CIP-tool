"""Common CIP service codes for help text and educational use."""

SERVICES = {
    0x01: "Get_Attributes_All",
    0x02: "Set_Attributes_All",
    0x03: "Get_Attribute_List",
    0x04: "Set_Attribute_List",
    0x05: "Reset",
    0x06: "Start",
    0x07: "Stop",
    0x08: "Create",
    0x09: "Delete",
    0x0A: "Multiple_Service_Packet",
    0x0D: "Apply_Attributes",
    0x0E: "Get_Attribute_Single",
    0x10: "Set_Attribute_Single",
    0x11: "Find_Next_Object_Instance",
    0x14: "Error_Response",
    0x15: "Restore",
    0x16: "Save",
    0x17: "No_Operation (NOP)",
    0x18: "Get_Member",
    0x19: "Set_Member",
    0x1A: "Insert_Member",
    0x1B: "Remove_Member",
    0x1C: "Group_Sync",
    0x4B: "Execute_PCCC (vendor)",
    0x4C: "Read_Tag (Logix)",
    0x4D: "Write_Tag (Logix)",
    0x52: "Read_Tag_Fragmented (Logix)",
    0x53: "Write_Tag_Fragmented (Logix)",
    0x54: "Read_Modify_Write_Tag (Logix)",
}


def service_name(service_id: int) -> str:
    return SERVICES.get(service_id, "Unknown / vendor-specific")


def format_services_help() -> str:
    lines = ["Common CIP service codes:", ""]
    for code in sorted(SERVICES.keys()):
        lines.append(f"  0x{code:02X} ({code:3d})  {SERVICES[code]}")
    lines.append("")
    lines.append("Tip: pass values as decimal or 0x-hex (e.g. 0x0E or 14).")
    return "\n".join(lines)
