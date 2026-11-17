"""Isolated Codex-assisted classification benchmarks."""

import sys
from pathlib import Path

vendor = Path(__file__).resolve().parent / "vendor"
if vendor.exists():
    sys.path.insert(0, str(vendor))
