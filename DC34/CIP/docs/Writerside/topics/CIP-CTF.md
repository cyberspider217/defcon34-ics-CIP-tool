# CIP CTF (DC34)

This section of the ICS Village CTF is a guided introduction to the **Common Industrial Protocol (CIP)** and practical ways to explore it on EtherNet/IP networks.

> **No spoilers:** These pages teach CIP concepts and tooling. They do **not** publish CTF flags, challenge answers, or step-by-step solutions for scoring challenges. Explore, learn, and earn flags yourself.

## Intro to CIP

CIP is used by many industrial devices — Programmable Logic Controllers (PLCs), Variable Frequency Drives (VFDs), I/O adapters, and more.

CIP itself is a **universal application protocol** for data and commands. It needs an underlying network. Common CIP networks include:

* **DeviceNet** — CIP over CAN
* **ControlNet** — CIP over coax / fiber
* **EtherNet/IP** — CIP over Ethernet (what you will use most at the village)

Networks that carry CIP are designed for **interoperability**: the same CIP object service can traverse different media when routing is set up correctly.

## Getting started at the village

1. Connect to the village PLC network (SSID / password **provided at the booth** — check signage or staff if unsure).
2. Install the provided [Tools](Tools.md), especially the ICS Village **CIP Tool**.
3. Optional: use the mirror / TAP port (often a green Ethernet cable) for packet captures of the switch.

## CIP object model

CIP behaves like a remote object system (similar in spirit to RPC):

Every CIP request names a **Service** to run on an **Object** addressed by **Class**, **Instance**, and often **Attribute**.

* **Class** — defined by a Class ID (for example `0x01` Identity). Class instance `0` is the static class object.
* **Instance** — a concrete object of that class (Identity is usually instance `1`).
* **Attribute** — a data field on the class or instance (Vendor ID, Product Name, …).
* **Service** — the operation (read attribute, write attribute, reset, …).

<tabs>
    <tab title="Class">
        A class is the type definition for a CIP object (think: the blueprint).
        Each class has a unique Class ID.
    </tab>
    <tab title="Instance">
        An instance is one living object of a class. Instance 0 is usually the
        class-level object; instance 1+ are device/runtime instances.
    </tab>
    <tab title="Attribute">
        Attributes store data. Some are read-only; some may be writable or
        persistent (vendor-dependent).
    </tab>
    <tab title="Service">
        Services are the verbs: Get_Attribute_Single, Set_Attribute_Single,
        Reset, and many vendor-specific codes.
    </tab>
</tabs>

A foundational example is Class `0x01`, the [Identity Object](IdentityObject.md).

See also:

* [CIP Paths & Routing](CipPaths.md)
* [Common Objects](CommonObjects.md)
* [Common Services](ServicesCheatSheet.md)
* [Tools](Tools.md)

## Common CIP services (overview)

Many objects implement the same service IDs. Objects do not have to behave identically, but the specification assigns well-known meanings to several codes.

**Get_Attribute_Single (0x0E)** — read one attribute.

```
Service : 0x0E
Path    : Class 0x01, Instance 1, Attribute 1
Data    : (none)
Result  : Vendor ID (UINT), e.g. Rockwell = 0x0001
```

**Get_Attributes_All (0x01)** — read all attributes of the target instance/class in one reply.

```
Service : 0x01
Path    : Class 0x01, Instance 1
Data    : (none)
Result  : Vendor, type, product code, revision, status, serial, name, …
```

**Get_Attribute_List (0x03)** — read a list of attribute IDs you specify.

**Set_Attribute_Single (0x10)** — write one attribute (if writable).

**Set_Attribute_List (0x04)** — write several attributes.

Full table: [Services Cheat Sheet](ServicesCheatSheet.md).

In the CIP Tool these map cleanly to:

* `who` → Get_Attributes_All on Identity
* `get-attr 0x01 1 1` → Get_Attribute_Single
* `get-all 0x01 1` → Get_Attributes_All
* `msg ...` → any service/class/instance

## CIP routing (short)

CIP includes a powerful **path/route** model so messages can cross backplanes and networks (EtherNet/IP → backplane → another module, or multi-hop through linking devices).

Details and examples: [CIP Paths & Routing](CipPaths.md).

## CIP connections (short)

* **UCMM / unconnected** — one-shot explicit messages; no long-lived connection. Great for tooling and diagnostics.
* **Connected explicit (Class 3)** — request/response after Forward_Open.
* **Implicit I/O (Class 0/1)** — cyclic real-time data; different from the explicit messages this CTF emphasizes.

The village CIP Tool uses **explicit** messaging (including unconnected send when a route path is present).

## Suggested learning path

1. Read this page + [Identity Object](IdentityObject.md).
2. Install and run the [CIP Tool](Tools.md); use `discover` → `connect` → `who`.
3. Study [paths](CipPaths.md) until `ip,1,0` makes sense.
4. Browse [common objects](CommonObjects.md) and try `get-attr` / `list-classes` safely on lab devices.
5. Tackle CTF challenges using protocol knowledge — not spoilers.
