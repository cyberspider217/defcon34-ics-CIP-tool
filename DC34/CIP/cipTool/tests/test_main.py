"""Unit tests for REPL command registry and help."""

from __future__ import annotations

import main


class TestResolveCommand:
    def test_primary_name(self):
        key, meta = main.resolve_command("connect")
        assert key == "connect"
        assert meta is not None

    def test_alias(self):
        key, meta = main.resolve_command("c")
        assert key == "connect"

    def test_scan_alias(self):
        key, _ = main.resolve_command("scan")
        assert key == "discover"

    def test_read_alias(self):
        key, _ = main.resolve_command("read")
        assert key == "tag-read"

    def test_case_insensitive(self):
        key, _ = main.resolve_command("WHO")
        assert key == "who"

    def test_unknown(self):
        key, meta = main.resolve_command("nope")
        assert key is None
        assert meta is None


class TestCommandRegistry:
    def test_all_commands_have_desc(self):
        for name, meta in main.COMMANDS.items():
            assert meta.get("desc"), f"{name} missing desc"
            assert "alias" in meta
            assert "func" in meta or name == "exit"

    def test_help_lists_groups(self, capsys):
        main.cmdHelp([])
        out = capsys.readouterr().out
        assert "Connection" in out
        assert "connect" in out
        assert "discover" in out
        assert "msg" in out
        assert "tag-list" in out

    def test_help_single_command(self, capsys):
        main.cmdHelp(["connect"])
        out = capsys.readouterr().out
        assert "connect" in out
        assert "Usage" in out
        assert "10.0.0.50" in out

    def test_help_alias(self, capsys):
        main.cmdHelp(["c"])
        out = capsys.readouterr().out
        assert "connect" in out

    def test_help_unknown(self, capsys):
        main.cmdHelp(["not-a-cmd"])
        out = capsys.readouterr().out
        assert "Unknown command" in out

    def test_banner(self, capsys):
        main.print_banner()
        out = capsys.readouterr().out
        assert "DC34" in out
        assert "discover" in out
        assert "flags" in out.lower() or "CTF" in out
