"""Shared helpers for run.py."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def default_merge_input_dir() -> Path:
    raw = ROOT / "data" / "raw"
    return raw if any(raw.glob("*_kg.json")) else ROOT / "data" / "input"


def run_script(script: Path, argv: list[str]) -> int:
    if not script.is_file():
        print(f"ERROR missing: {script}", file=sys.stderr)
        return 1
    cmd = [sys.executable, str(script), *argv]
    print("$", " ".join(cmd))
    return subprocess.run(cmd, cwd=ROOT).returncode


def copy_to_latest(src_dir: Path, filenames: list[str]) -> None:
    latest = ROOT / "data" / "output" / "latest"
    latest.mkdir(parents=True, exist_ok=True)
    for name in filenames:
        src = src_dir / name
        if src.is_file():
            (latest / name).write_bytes(src.read_bytes())
