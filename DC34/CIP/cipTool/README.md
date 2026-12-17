# ICS Village CIP Tool (DC34)

Interactive command-line tool for messaging EtherNet/IP / CIP devices (including ControlLogix-style paths). Built for learning CIP and for the ICS Village CTF — **not** a full commercial engineering suite.

This tool prints **clean, labeled output**. It does **not** dump raw Python dicts/JSON as the primary result format (that was hard to read in older versions).

> **Spoiler policy:** This README and the tool do **not** document CTF flags, challenge solutions, or intended tag names. Learn the protocol; earn the flags yourself.

## Requirements

- Python **3.11+**
- Network access to the PLC / lab VLAN (village Wi‑Fi at the event)
- Dependency: [pycomm3](https://github.com/ottowayi/pycomm3)

## Install

From the **repository root** (recommended if using `uv`):

```bash
uv sync
```

Or with pip:

```bash
pip install pycomm3
```

## Run

```bash
cd DC34/CIP/cipTool
python main.py
```

With uv from repo root:

```bash
uv run python DC34/CIP/cipTool/main.py
```

## Quick start

```
> discover
> connect 10.0.0.50,1,0
> who
> help
```

Typical flow:

1. **`discover`** / **`scan`** — find EtherNet/IP devices on the LAN  
2. **`connect <path>`** — open a session (see paths below)  
3. **`who`** — Identity Object (vendor, product name, serial, …)  
4. Explore tags, attributes, or custom CIP messages  

## CIP path primer

| Path | Meaning |
|------|---------|
| `10.0.0.50` | Talk directly to the device at that IP |
| `10.0.0.50,1,0` | Port 1 (backplane) → slot 0 (common CPU slot) |
| `10.0.0.50,1,1` | Backplane → slot 1 |

Comma-separated segments are a simple way to express **CIP port/link routing** used heavily on modular Logix chassis. See the Writerside docs (`CipPaths.md`) for multi-hop examples.

## Commands (summary)

Type **`help`** in the tool for the full grouped list, or **`help <command>`** for usage.

| Command | Aliases | Purpose |
|---------|---------|---------|
| `connect [path]` | `c` | Connect to a device |
| `disconnect` | `d` | Close session |
| `reconnect` | `r` | Reopen last path |
| `status` | `s` | Connection status |
| `path` | | Show current path |
| `discover` | `scan` | LAN broadcast discovery |
| `who` | `msg-who` | Identity Get_Attributes_All |
| `key-pos` | | Mode / key position interpretation |
| `prog-name` | | Program name (when supported) |
| `tag-list` | `tags` | Summarized Logix tag list |
| `tag-read [name]` | `read` | Read a tag |
| `tag-write [name] [value]` | `write` | Write a tag |
| `msg ...` | | Custom CIP service/class/instance |
| `get-attr ...` | | Get_Attribute_Single (0x0E) |
| `get-all ...` | | Get_Attributes_All (0x01) |
| `list-classes` | `classes` | Classes from Message Router |
| `class-info <class>` | | Class-level (instance 0) probe |
| `services` | `svc` | Common service code cheat sheet |
| `debug on\|off` | | Full tracebacks |
| `help [cmd]` | `h`, `?` | Help |
| `exit` | `quit`, `q` | Leave |

### Example: custom message

```
> msg 0x0E 0x01 1 1
```

Sends **Get_Attribute_Single** to Identity class `0x01`, instance `1`, attribute `1` (Vendor ID).  
Service/class IDs accept decimal or `0x` hex. Optional request data is hex bytes (`0100` or `01 00`).

## Output style

Successful commands look like:

```
Device Identity (CIP Who):
  Vendor ID           : 1
  Product Name        : Example Controller
  ...
```

Advanced CIP replies may still show a **hex dump** of the payload (that is intentional for learning packet layout). You should **not** see a wall of raw Python dicts for discover/tags.

## Advanced: fuzzing.py

`fuzzing.py` contains **noisy** scanners for lab exploration (class sweeps, etc.).

```bash
python fuzzing.py 10.0.0.50,1,0
```

- Prefer the main tool’s `list-classes`, `get-attr`, and `get-all` first.  
- Confirm with `YES` before noisy scans.  
- **Do not** run against production plants or networks you do not own/authorize.

## Other useful tools

- Rockwell **RSLinx / FactoryTalk Linx** (browse networks, drivers)  
- **Molex EIP Tool** (free EtherNet/IP utility)  
- Wireshark with the village mirror port (when provided)

## Tests

From the **repository root**:

```bash
# Unit tests only (mocked — no PLC required)
uv run pytest -m "not integration"

# Full suite including live 10.0.0.x PLCs
uv run pytest

# Live integration only
uv run pytest -m integration
```

Optional env overrides for the lab network:

| Variable | Default | Purpose |
|----------|---------|---------|
| `CIP_TEST_PATH` | `10.0.0.100,1,0` | Primary routed path |
| `CIP_TEST_PATH_DIRECT` | `10.0.0.100` | Module IP only |
| `CIP_TEST_PATH_AENTR` | `10.0.0.102` | POINT I/O adapter |
| `CIP_TEST_PATH_DRIVE` | `10.0.0.109` | Drive |

## Project layout

| File | Role |
|------|------|
| `main.py` | REPL entry point |
| `commands.py` | Command implementations |
| `util.py` | Messaging + clean print helpers |
| `classes.py` / `services.py` | Educational ID catalogs |
| `fuzzing.py` | Optional advanced scanners |
| `structs.py` | pycomm3 struct definitions |
| `tests/` | Unit + live integration tests |

## License / use

Provided for ICS Village education and CTF use. Be excellent to networks that are not yours.
