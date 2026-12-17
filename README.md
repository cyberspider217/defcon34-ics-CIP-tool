# ICS Village CTF Repository

Code and documentation for ICS Village CTF challenges.

## Current year (DC34)

- **CIP / EtherNet/IP tool:** [`DC34/CIP/cipTool`](DC34/CIP/cipTool) — interactive Python REPL (`python main.py`)
- **CIP documentation (Writerside):** [`DC34/CIP/docs/Writerside`](DC34/CIP/docs/Writerside)

Quick start:

```bash
uv sync
# or: pip install pycomm3
cd DC34/CIP/cipTool
python main.py
```

## Prior year (DC33)

Previous DEF CON materials remain under [`DC33/`](DC33/) for reference.

## Dependency

Python 3.11+ with [`pycomm3`](https://github.com/ottowayi/pycomm3) (see root `pyproject.toml`).

## Tests (CIP tool)

```bash
uv sync --group dev
uv run pytest -m "not integration"   # mocked unit tests
uv run pytest -m integration         # live 10.0.0.x PLCs
uv run pytest                        # both
```
