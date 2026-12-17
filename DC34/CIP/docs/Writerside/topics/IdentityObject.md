# Identity Object (0x01)

The CIP **Device Identity** object — the first object you should read on an unfamiliar device.

## Overview

- **Class Code**: `0x01`
- **Purpose**: Device identification and general status
- **Instances**: Typically one device instance — **Instance 1**
- **Access**: Attributes are generally read-only; **Reset** is a separate service

## Attributes (common)

| Attribute ID | Name | Data Type | Description | Access |
|--------------|------|-----------|-------------|--------|
| 1 | Vendor ID | UINT | ODVA vendor number | Read |
| 2 | Device Type | UINT | Device profile / type | Read |
| 3 | Product Code | UINT | Vendor product code | Read |
| 4 | Revision | STRUCT of USINT | Major.Minor revision | Read |
| 5 | Status | WORD | Owned, configured, faulted, mode bits, … | Read |
| 6 | Serial Number | UDINT | Unique serial | Read |
| 7 | Product Name | SHORT_STRING | Human-readable name | Read |

### Notes

- **Vendor ID** — assigned by ODVA (Open DeviceNet Vendors Association).  
- **Device Type** — maps to CIP device profiles (drives, adapters, controllers, …).  
- **Revision** — major/minor firmware or product revision fields.  
- **Status** — bitfield; interpretation is partly profile-specific. The CIP Tool `key-pos` command attempts a Logix-oriented decode of mode/key related bits for learning.  
- **Serial Number** — unique within a vendor’s product line expectations.  
- **Product Name** — short string (often up to 32 characters).

## Services

| Service Code | Name | Description |
|--------------|------|-------------|
| `0x01` | Get_Attributes_All | All identity attributes in one response |
| `0x05` | Reset | Device reset (type in request data) |
| `0x0E` | Get_Attribute_Single | One attribute |
| `0x10` | Set_Attribute_Single | Write if any writable attrs exist |

### Reset types (typical)

- **Type 0** — power-cycle style reset  
- **Type 1** — out-of-box / factory style reset (destructive — lab only)  
- Additional types may be vendor-specific  

Do **not** send Reset against equipment you are not allowed to reboot.

## Class vs instance

- **Instance 1** — the device identity you care about day to day.  
- **Class (instance 0)** — metadata such as revision of the object definition / instance count (when implemented).  
- Attributes **1–7** are the usual mandatory set for CIP identity compliance.  
- Vendors may add optional attributes at higher IDs.

## Using the CIP Tool

```text
connect 10.0.0.50,1,0
who                 # Get_Attributes_All → labeled fields
get-attr 0x01 1 7   # Product Name only
get-all 0x01 1      # Same service as who, hex-oriented dump
key-pos             # Interpret status-related mode/key bits when applicable
```

Example clean `who` output shape:

```text
Device Identity (CIP Who):
  Vendor ID           : ...
  Product Type        : ...
  Product Code        : ...
  Revision            : ...
  Status (hex)        : ...
  Serial Number       : ...
  Product Name        : ...
```

## Why it matters

Network tools, HMIs, and controllers use Identity during discovery, inventory, and diagnostics. If you can read Identity reliably, your path, VLAN, and basic explicit messaging stack are working — a solid baseline before deeper object exploration or CTF challenges.

## Related

* [Common Objects](CommonObjects.md)  
* [Services Cheat Sheet](ServicesCheatSheet.md)  
* [Tools](Tools.md)
