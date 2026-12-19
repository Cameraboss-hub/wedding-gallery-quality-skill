"""Command-line interface: scan, organise, demo."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .duplicates import find_duplicate_groups
from .gallery import organise
from .quality import scan_folder
from .report import write_csv, write_html
from .video import VIDEO_EXTENSIONS, probe_video


def _summary(reports) -> str:
    if not reports:
        return "No images found."
    flagged = sum(1 for r in reports if r.flags)
    groups = find_duplicate_groups(reports)
    best = max(reports, key=lambda r: r.score)
    return (f"{len(reports)} images · {flagged} flagged · "
            f"{len(groups)} duplicate group(s) · "
            f"top score {best.score} ({best.filename})")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="wedding-gallery",
        description="Wedding gallery automation + image quality checker")
    sub = parser.add_subparsers(dest="command", required=True)

    p_scan = sub.add_parser("scan", help="Scan a folder and write reports")
    p_scan.add_argument("folder")
    p_scan.add_argument("--csv", default="quality-report.csv")
    p_scan.add_argument("--html", default="quality-report.html")
    p_scan.add_argument("--no-recursive", action="store_true")
    p_scan.add_argument("--videos", action="store_true",
                        help="Also probe videos with ffprobe if available")

    p_org = sub.add_parser("organise", help="Copy selects/review/duplicates")
    p_org.add_argument("folder")
    p_org.add_argument("output")
    p_org.add_argument("--min-score", type=float, default=55.0)
    p_org.add_argument("--move", action="store_true",
                       help="Move instead of copy (originals are removed)")
    p_org.add_argument("--dry-run", action="store_true")

    args = parser.parse_args(argv)
    reports = scan_folder(args.folder, recursive=not getattr(args, "no_recursive", False))
    print(_summary(reports))

    if args.command == "scan":
        print("CSV :", write_csv(reports, args.csv))
        print("HTML:", write_html(reports, args.html))
        if args.videos:
            for p in sorted(Path(args.folder).rglob("*")):
                if p.suffix.lower() in VIDEO_EXTENSIONS:
                    info = probe_video(p)
                    print(json.dumps(info) if info else f"{p.name}: ffprobe unavailable")
    elif args.command == "organise":
        plan = organise(reports, args.output, min_score=args.min_score,
                        move=args.move, dry_run=args.dry_run)
        for bucket, paths in plan.items():
            print(f"{bucket}: {len(paths)}")
        if args.dry_run:
            print("(dry run — nothing copied)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
