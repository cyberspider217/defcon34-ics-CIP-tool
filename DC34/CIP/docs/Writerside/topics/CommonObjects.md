# Common CIP Objects

Beyond the [Identity Object](IdentityObject.md), a few objects show up constantly when exploring EtherNet/IP devices. This page is a **learning map**, not a full ODVA specification reprint and not a CTF solution guide.

Class codes are hex. Support varies by product.

## Message Router (0x02)

| | |
|--|--|
| **Class** | `0x02` |
| **Role** | Entry point for explicit messaging; can report which object classes exist |

Typical use while learning:

* Ask the router what classes it knows (the CIP Tool: `list-classes`).  
* Understand that most explicit messages are delivered *through* routing to other classes.

Instance `1` is commonly used for Get_Attributes_All style queries where supported.

## Assembly (0x04)

| | |
|--|--|
| **Class** | `0x04` |
| **Role** | Bundles I/O or configuration data for implicit (and sometimes explicit) access |

Assemblies are central to I/O connections. Exploring assembly instances is a common reverse-engineering step on adapters and drives — always on systems you are allowed to test.

## Connection Manager (0x06)

| | |
|--|--|
| **Class** | `0x06` |
| **Role** | Opens/closes CIP connections (Forward_Open / Forward_Close, large forward open, …) |

You touch this indirectly whenever a stack establishes a **connected** explicit or I/O session. Many diagnostic tools stay on **unconnected** messaging to avoid connection resource limits.

## TCP/IP Interface (0xF5)

| | |
|--|--|
| **Class** | `0xF5` |
| **Role** | IP configuration and interface-level Ethernet settings exposed via CIP |

Interesting attributes often include interface status, configuration control, and path to the related Ethernet Link object. Exact attribute IDs and writability are product-specific — read before write.

Example exploration with the CIP Tool (read-only style):

```text
get-all 0xF5 1
get-attr 0xF5 1 1
```

## Ethernet Link (0xF6)

| | |
|--|--|
| **Class** | `0xF6` |
| **Role** | Link-layer Ethernet status: speed, duplex, counters, interface label, … |

Useful for validating that you are on the expected port or for inventorying MAC / interface data when the product exposes it.

```text
get-all 0xF6 1
```

## Port Object (0xF4)

| | |
|--|--|
| **Class** | `0xF4` |
| **Role** | Describes ports available for CIP routing (backplane, Ethernet, …) |

Helps explain why paths like `1,0` work: port `1` may be the chassis backplane.

## Vendor-specific classes

Rockwell and others use classes in vendor ranges (often `0x64` and above, plus extended codes) for programs, symbols, tasks, and product features.

The CIP Tool labels many known IDs in `classes.py` as educational hints. A label of “Unknown / vendor-specific” does **not** mean the class is unused — only that our catalog has no friendly name.

## Safe exploration pattern

1. `who` — confirm the device.  
2. `list-classes` — see what the Message Router advertises (if supported).  
3. `get-all` / `get-attr` on **standard** classes first (`0x01`, `0xF5`, `0xF6`).  
4. Prefer reads over writes.  
5. Keep noisy sweeps (`fuzzing.py`) for lab/CTF only.

## Related

* [Services Cheat Sheet](ServicesCheatSheet.md)  
* [CIP Paths](CipPaths.md)  
* [Tools](Tools.md)
