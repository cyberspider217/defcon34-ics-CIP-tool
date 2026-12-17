# Tools

Engineers and researchers use several tools to browse CIP networks and talk to devices. At the ICS Village you will mainly use the **Python CIP Tool** from this repository, optionally alongside commercial or free vendor utilities.

## ICS Village CIP Tool (recommended for this CTF)

Source: `DC34/CIP/cipTool` in the [ICS Village CTF GitHub](https://github.com/ICSVillage/ctf) repository.

### Install

Python 3.11+ and `pycomm3`:

```bash
# from repository root
uv sync
# or
pip install pycomm3
```

### Run

```bash
cd DC34/CIP/cipTool
python main.py
```

### Quick start

```
> discover
> connect 10.0.0.50,1,0
> who
> help
```

The tool prints **labeled, human-readable** results (device fields, tag summaries, errors). It avoids dumping raw Python dictionaries as the main output style.

### Useful commands

| Goal | Command |
|------|---------|
| Find devices | `discover` / `scan` |
| Open session | `connect <path>` |
| Device identity | `who` |
| List Logix tags | `tag-list` |
| Read / write tag | `read <tag>` / `write <tag> <value>` |
| One attribute | `get-attr <class> <instance> <attr>` |
| All attributes | `get-all <class> <instance>` |
| Classes on device | `list-classes` |
| Arbitrary CIP | `msg <service> <class> <instance> [attr] [hex-data]` |
| Service codes | `services` |
| Details | `help` or `help <command>` |

### Example clean output

```
Device Identity (CIP Who):
  Vendor ID           : 1
  Product Type        : 14
  Product Code        : ...
  Revision            : 32.11
  Serial Number       : ...
  Product Name        : ...
```

### CIP paths in the tool

* `10.0.0.50` — direct to the IP  
* `10.0.0.50,1,0` — backplane port 1, slot 0 (very common for Logix CPUs)

More detail: [CIP Paths](CipPaths.md).

### Advanced scanners

`fuzzing.py` can sweep classes/services. That traffic is **noisy**. Prefer `list-classes`, `get-attr`, and `get-all` in the main REPL first. Only use scanners on lab/CTF networks you are allowed to stress.

Full participant README: `DC34/CIP/cipTool/README.md` in the repo.

---

## RSLinx / FactoryTalk Linx

Rockwell’s stack for browsing networks and talking to Logix / CIP devices. A free Lite edition is available (account required):

[RSLinx Free Download (Rockwell Compatibility & Downloads)](https://compatibility.rockwellautomation.com/Pages/MultiProductFindDownloads.aspx?crumb=112&mode=3&refSoft=1&versions=59075)

Useful when you want a GUI tree of drivers, Ethernet cards, and chassis slots.

## Molex EIP Tool

Free EtherNet/IP utility (no account required) for identity, connections, and basic explicit messaging:

[Molex EIP Tool v2.6.1](https://tools.molex.com/webdocs/mysst/EIP%20Tool%20v2.6.1.zip)

## Packet capture

If the village provides a **mirror/SPAN** port (often marked, e.g. a green cable), connect a laptop and capture with Wireshark. Filter ideas:

* `enip` — EtherNet/IP  
* `cip` — CIP dissector (when available)

Captures help you correlate tool actions with on-the-wire service codes and paths.

## When to use what

| Need | Tool |
|------|------|
| Learn CIP + scripted exploration | ICS Village CIP Tool |
| GUI browse of Rockwell tree | RSLinx / FT Linx |
| Quick third-party ENIP checks | Molex EIP Tool |
| See bytes on the wire | Wireshark + mirror port |

Event USB / download mirrors may also ship these tools — ask staff if links are blocked on conference Wi‑Fi.
