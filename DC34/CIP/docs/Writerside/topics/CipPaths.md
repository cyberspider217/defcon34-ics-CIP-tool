# CIP Paths & Routing

CIP **paths** tell a message how to reach a target object — on the local device or across ports, backplanes, and even other networks.

Every explicit CIP message includes a path (logical segments for class/instance/attribute, and often **port segments** for routing).

## Why paths matter

On a modular PLC chassis you rarely talk only to “the Ethernet IP.” You talk to:

1. An Ethernet module (the IP you ping), then  
2. Across the **backplane** to a CPU or other card in a **slot**.

The CIP Tool accepts a simplified path string such as:

```text
10.0.0.50,1,0
```

Meaning: open EtherNet/IP to `10.0.0.50`, then route **port 1 → link address 0** (commonly backplane → slot 0).

## Path building blocks

### Logical segments

Address objects inside a device:

| Idea | Example |
|------|---------|
| Class | Identity = `0x01` |
| Instance | Usually `1` for the device identity instance |
| Attribute | Vendor ID = `1` |

On the wire these appear as compact binary segments (for example class segment `0x20`, instance `0x24`, attribute `0x30` with following IDs). You do not need to hand-encode them when using the CIP Tool — `msg` / `get-attr` build the request for you.

### Port segments

Used to leave one module and enter another:

* **Port number** — which port on the current module (backplane, Ethernet, ControlNet, …)  
* **Link address** — slot number, ControlNet node, IP address, etc., depending on the port type  

### Network segments

For crossing certain networks (node numbers, IP addresses as link addresses, and so on).

## Simple path example {collapsible="true"}

Path: `1,5`

```text
1 = Backplane port
5 = Slot 5 on that backplane
```

The originating module sends out port 1 (backplane); the chassis delivers the message to the card in slot 5.

In the CIP Tool, when the Ethernet module is at `10.0.0.50` and the target is slot 5:

```text
connect 10.0.0.50,1,5
```

## Complex path: multi-hop Ethernet {collapsible="true"}

Path: `1,2,2,192.168.1.2,1,5`

```text
1           = Backplane
2           = Slot 2 (network card)
2           = Port 2 (Ethernet port on that card)
192.168.1.2 = Next Ethernet module IP
1           = Backplane on the far chassis
5           = Slot 5
```

Flow: local backplane → slot 2 Ethernet card → out Ethernet → remote IP → remote backplane → slot 5.

## Complex path: ControlNet hop {collapsible="true"}

Path: `1,2,2,3,1,0`

```text
1 = Backplane
2 = Slot 2 (ControlNet card)
2 = ControlNet port
3 = ControlNet address of next card
1 = Backplane
0 = Slot 0
```

## Direct vs routed in the CIP Tool

| Connect string | Behavior |
|----------------|----------|
| `10.0.0.50` | Direct explicit messaging to that IP |
| `10.0.0.50,1,0` | Uses unconnected send + route path (needed for chassis routing) |

If a command works against a compact device at an IP but fails against a Logix CPU, try adding `,1,0` (or the correct slot for the processor).

## Practical tips

1. Start with **`discover`** to learn IPs and product names.  
2. Try **`connect <ip>`** then **`who`**.  
3. If Identity fails on a chassis, try **`connect <ip>,1,0`** (or other slots).  
4. Watch Wireshark: successful routed messages show path segments after the encapsulation header.  
5. Wrong slot → timeouts or routing errors, not necessarily a “dead” PLC.

## Related

* [CIP CTF overview](CIP-CTF.md)  
* [Tools](Tools.md)  
* [Identity Object](IdentityObject.md)
