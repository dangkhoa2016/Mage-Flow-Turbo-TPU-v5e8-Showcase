#!/usr/bin/env python3
"""Run the CPU-safe public showcase publication contract."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    return subprocess.call(
        [sys.executable, "tests/test_publication.py"],
        cwd=ROOT,
    )


if __name__ == "__main__":
    raise SystemExit(main())
