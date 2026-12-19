#!/usr/bin/env python3
"""Wrapper so Claude/Codex can run the toolkit without installing it.

Adds the bundled src/ to sys.path, then delegates to the toolkit CLI:
  python scripts/gallery_quality.py scan <folder> [--csv r.csv --html r.html --videos]
  python scripts/gallery_quality.py organise <folder> <out> [--dry-run --min-score 60 --move]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from wedding_gallery_toolkit.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
