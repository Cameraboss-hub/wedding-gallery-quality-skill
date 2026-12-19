"""Organise a wedding gallery into selects / review / duplicates."""
from __future__ import annotations

import shutil
from pathlib import Path

from .duplicates import find_duplicate_groups, keeper_paths
from .quality import ImageReport


def organise(reports: list[ImageReport], output: str | Path, *,
             min_score: float = 55.0, move: bool = False,
             dry_run: bool = False) -> dict[str, list[str]]:
    """Copy (default) or move files into selects/, review/, duplicates/.

    Selects: score >= min_score and not a non-keeper duplicate.
    Duplicates: non-keeper frames from a duplicate group.
    Review: everything else (blurry, exposure or resolution flags, low score).
    Originals are never modified unless move=True is explicitly passed.
    """
    output = Path(output)
    groups = find_duplicate_groups(reports)
    keepers = keeper_paths(groups)
    duplicate_paths = {r.path for g in groups for r in g} - keepers

    plan: dict[str, list[str]] = {"selects": [], "review": [], "duplicates": []}
    for r in reports:
        if r.path in duplicate_paths:
            bucket = "duplicates"
        elif r.score >= min_score and not r.flags:
            bucket = "selects"
        elif r.score >= min_score and set(r.flags) <= {"low_saturation"}:
            bucket = "selects"
        else:
            bucket = "review"
        plan[bucket].append(r.path)

    if not dry_run:
        for bucket, paths in plan.items():
            dest_dir = output / bucket
            dest_dir.mkdir(parents=True, exist_ok=True)
            for src in paths:
                dest = dest_dir / Path(src).name
                if dest.exists():  # never overwrite
                    dest = dest_dir / f"{Path(src).stem}_{abs(hash(src)) % 99999}{Path(src).suffix}"
                (shutil.move if move else shutil.copy2)(src, dest)
    return plan
