"""Exact and near-duplicate grouping (burst frames, re-exports)."""
from __future__ import annotations

from .quality import ImageReport, hamming


def find_duplicate_groups(reports: list[ImageReport],
                          max_distance: int = 5) -> list[list[ImageReport]]:
    """Group reports whose dHash distance <= max_distance (or identical SHA)."""
    groups: list[list[ImageReport]] = []
    used: set[int] = set()
    valid = [r for r in reports if r.dhash]
    for i, a in enumerate(valid):
        if i in used:
            continue
        group = [a]
        used.add(i)
        for j in range(i + 1, len(valid)):
            if j in used:
                continue
            b = valid[j]
            if a.sha256 == b.sha256 or hamming(a.dhash, b.dhash) <= max_distance:
                group.append(b)
                used.add(j)
        if len(group) > 1:
            groups.append(sorted(group, key=lambda r: r.score, reverse=True))
    return groups


def keeper_paths(groups: list[list[ImageReport]]) -> set[str]:
    """Best-scoring frame of each duplicate group is the keeper."""
    return {g[0].path for g in groups}
