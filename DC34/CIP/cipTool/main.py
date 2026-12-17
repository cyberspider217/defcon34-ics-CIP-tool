"""ICS Village CIP Tool (DC34) — interactive REPL for EtherNet/IP / CIP."""

from __future__ import annotations

import shlex
import traceback

import data
import commands


def cmdHelp(args: list[str] | None = None) -> None:
    args = args or []
    if args:
        name = args[0].lower()
        # resolve alias
        target = None
        for key, meta in COMMANDS.items():
            if name == key or name in meta.get("alias", []):
                target = (key, meta)
                break
        if not target:
            print(f"Unknown command: {name}")
            print("Type 'help' for a list of commands.")
            return
        key, meta = target
        print("")
        print(f"{key}" + (f"  (aliases: {', '.join(meta['alias'])})" if meta.get("alias") else ""))
        print(f"  {meta['desc']}")
        if meta.get("usage"):
            print(f"  Usage : {meta['usage']}")
        if meta.get("examples"):
            print("  Examples:")
            for ex in meta["examples"]:
                print(f"    {ex}")
        if meta.get("notes"):
            for note in meta["notes"]:
                print(f"  Note  : {note}")
        print("")
        return

    print("")
    print(f"{data.versionName}  v{data.versionString}")
    print("Type 'help <command>' for details. Optional args shown in [brackets].")
    print("")

    groups = [
        ("Connection", ["connect", "disconnect", "reconnect", "status", "path"]),
        ("Discovery & identity", ["discover", "who", "key-pos", "prog-name"]),
        ("Tags (Logix)", ["tag-list", "tag-read", "tag-write"]),
        ("CIP messaging", ["msg", "get-attr", "get-all", "list-classes", "class-info", "services"]),
        ("Utility", ["help", "debug", "exit"]),
    ]

    for title, keys in groups:
        print(f"  {title}")
        for key in keys:
            meta = COMMANDS[key]
            alias = f" [{', '.join(meta['alias'])}]" if meta.get("alias") else ""
            usage = f"  {meta['usage']}" if meta.get("usage") else ""
            print(f"    {key}{alias}")
            print(f"      {meta['desc']}")
            if usage.strip():
                print(f"     {usage}")
        print("")


COMMANDS = {
    "help": {
        "alias": ["h", "?"],
        "desc": "Show help, or help for one command",
        "usage": "help [command]",
        "examples": ["help", "help connect", "help msg"],
        "func": cmdHelp,
    },
    "exit": {
        "alias": ["quit", "q"],
        "desc": "Exit the program",
        "usage": "exit",
        "func": None,  # handled in cli()
    },
    "connect": {
        "alias": ["c"],
        "desc": "Connect to a CIP device",
        "usage": "connect [cip-path]",
        "examples": ["connect 10.0.0.50", "connect 10.0.0.50,1,0"],
        "notes": ["If path is omitted, you will be prompted with examples."],
        "func": commands.cmdConnect,
    },
    "disconnect": {
        "alias": ["d"],
        "desc": "Disconnect from the current device",
        "usage": "disconnect",
        "func": commands.cmdDisconnect,
    },
    "reconnect": {
        "alias": ["r"],
        "desc": "Reconnect using the last CIP path",
        "usage": "reconnect",
        "func": commands.cmdReconnect,
    },
    "status": {
        "alias": ["s"],
        "desc": "Show connection status",
        "usage": "status",
        "func": commands.cmdConnectionStatus,
    },
    "path": {
        "alias": [],
        "desc": "Show the current CIP path",
        "usage": "path",
        "func": commands.cmdPrintCipPath,
    },
    "discover": {
        "alias": ["scan"],
        "desc": "Broadcast-discover EtherNet/IP devices on the LAN",
        "usage": "discover",
        "func": commands.cmdDiscover,
    },
    "who": {
        "alias": ["msg-who"],
        "desc": "Read Identity Object (device who / Get_Attributes_All)",
        "usage": "who",
        "func": commands.cmdWhoMsg,
    },
    "key-pos": {
        "alias": ["msg-key-position"],
        "desc": "Interpret controller mode / key position from Identity status",
        "usage": "key-pos",
        "func": commands.cmdKeyPosMsg,
    },
    "prog-name": {
        "alias": ["msg-prog-name"],
        "desc": "Read the controller program name (when supported)",
        "usage": "prog-name",
        "func": commands.cmdProgNameMsg,
    },
    "tag-list": {
        "alias": ["msg-tag-list", "tags"],
        "desc": "List Logix program tags (summarized, not raw dumps)",
        "usage": "tag-list",
        "func": commands.cmdListTags,
    },
    "tag-read": {
        "alias": ["read", "msg-tag-read"],
        "desc": "Read a Logix tag",
        "usage": "tag-read [tag-name]",
        "examples": ["tag-read MyTag", "read Program:MainProgram.Count"],
        "func": commands.cmdTagRead,
    },
    "tag-write": {
        "alias": ["write", "msg-tag-write"],
        "desc": "Write a Logix tag",
        "usage": "tag-write [tag-name] [value]",
        "examples": ["write MyDint 42", "write MyBool true"],
        "func": commands.cmdTagWrite,
    },
    "msg": {
        "alias": [],
        "desc": "Send a custom CIP message",
        "usage": "msg <service> <class> <instance> [attribute] [hex-data]",
        "examples": [
            "msg 0x0E 0x01 1 1",
            "msg 0x01 0x01 1",
            "msg 0x0E 0xF5 1 3",
        ],
        "notes": [
            "Service/class/instance/attribute accept decimal or 0x-hex.",
            "Request data is hex bytes (e.g. 0100). Use 'services' for codes.",
        ],
        "func": commands.cmdCustomMsg,
    },
    "get-attr": {
        "alias": ["getattr", "ga-single"],
        "desc": "Get_Attribute_Single (service 0x0E)",
        "usage": "get-attr <class> <instance> <attribute>",
        "examples": ["get-attr 0x01 1 1", "get-attr 0xF5 1 3"],
        "func": commands.cmdGetAttr,
    },
    "get-all": {
        "alias": ["getall", "ga"],
        "desc": "Get_Attributes_All (service 0x01)",
        "usage": "get-all <class> <instance>",
        "examples": ["get-all 0x01 1", "get-all 0xF6 1"],
        "func": commands.cmdGetAll,
    },
    "list-classes": {
        "alias": ["classes"],
        "desc": "List classes reported by the Message Router",
        "usage": "list-classes",
        "func": commands.cmdListClasses,
    },
    "class-info": {
        "alias": [],
        "desc": "Query class-level info (instance 0 attributes)",
        "usage": "class-info <class>",
        "examples": ["class-info 0x01", "class-info 0x04"],
        "func": commands.cmdClassInfo,
    },
    "services": {
        "alias": ["svc"],
        "desc": "List common CIP service codes",
        "usage": "services",
        "func": commands.cmdServicesHelp,
    },
    "debug": {
        "alias": [],
        "desc": "Toggle full Python tracebacks on errors",
        "usage": "debug [on|off]",
        "func": commands.cmdDebug,
    },
}


def print_banner() -> None:
    print("")
    print("=" * 60)
    print(f"  {data.versionName}")
    print(f"  Version {data.versionString} (build {data.versionId})")
    print("=" * 60)
    print("  Quick start:")
    print("    1. discover          — find devices on the network")
    print("    2. connect <path>    — e.g. connect 10.0.0.50,1,0")
    print("    3. who               — read Identity Object")
    print("    4. help              — list all commands")
    print("")
    print("  Educational tool for CIP / EtherNet/IP exploration.")
    print("  Does not document CTF flags or challenge solutions.")
    print("=" * 60)
    print("")


def resolve_command(token: str):
    token = token.lower()
    for key, meta in COMMANDS.items():
        if token == key or token in meta.get("alias", []):
            return key, meta
    return None, None


def cli() -> None:
    print_banner()
    while True:
        try:
            raw = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("")
            print("Bye.")
            break

        if not raw:
            continue

        try:
            parts = shlex.split(raw)
        except ValueError as e:
            print(f"Could not parse input: {e}")
            continue

        cmd_token, *args = parts
        key, meta = resolve_command(cmd_token)
        if meta is None:
            print(f"Unknown command: {cmd_token}")
            print("Type 'help' for a list of commands.")
            continue

        if key == "exit":
            print("Bye.")
            break

        try:
            meta["func"](args)
        except SystemExit:
            print("Bye.")
            break
        except Exception as e:
            print(f"An error occurred running '{key}': {e}")
            if data.debug:
                traceback.print_exc()
            else:
                print("  (Type 'debug on' for a full traceback.)")


if __name__ == "__main__":
    cli()
