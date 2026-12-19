# Wedding Gallery Quality Skill

A Claude / Codex **skill** (plus standalone Python tool) that scans a wedding
or event gallery, scores every frame for sharpness, exposure, resolution and
colour, groups exact and near duplicates, organises frames into
**selects / review / duplicates**, and writes CSV + HTML quality reports.

Built by John Durojaye (Cameraboss Multimedia) — 15+ years, 400+ weddings.
Original work, MIT licensed. Download it, use it in your own workflow.

## Install as a skill

**Claude Code / Claude skills:** copy this folder into your skills directory
(e.g. `~/.claude/skills/wedding-gallery-quality/`) — `SKILL.md` is picked up
automatically. Then ask: *"Cull and organise the gallery in ~/photos/wedding"*.

**Codex:** copy this folder into your Codex skills/prompts directory, or point
Codex at `SKILL.md` in this repo and ask it to follow the workflow.

## Run standalone (no AI needed)

```bash
git clone https://github.com/<your-username>/wedding-gallery-quality-skill.git
cd wedding-gallery-quality-skill
pip install -e .            # Pillow + NumPy; optional: pip install -e ".[opencv]"

python scripts/gallery_quality.py scan "/photos/wedding" --csv report.csv --html report.html
python scripts/gallery_quality.py organise "/photos/wedding" organised/ --dry-run
python scripts/gallery_quality.py organise "/photos/wedding" organised/ --min-score 60
```

Originals are never overwritten; organise copies by default (`--move` only
if you ask). Scores are a triage aid, not a substitute for the
photographer's eye.

## Tests

```bash
pip install -e ".[dev]"
python -m pytest -q
```

## Licence
MIT — see LICENSE.
