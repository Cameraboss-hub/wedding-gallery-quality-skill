---
name: wedding-gallery-quality
description: Scan a wedding/event photo gallery, score image quality (sharpness, exposure, resolution, colour), group exact and near duplicates, organise into selects/review/duplicates, and produce CSV/HTML reports. Use when a photographer asks to cull, check, organise or quality-check a folder of images.
---

# Wedding Gallery Quality

Original skill by John Durojaye (Cameraboss Multimedia), built from 15+ years
and 400+ weddings of post-production experience.

## When to use
- "Cull / organise / check this wedding gallery"
- "Find blurry, dark, blown-out or duplicate frames in this folder"
- "Which frames are the selects?"

## Workflow
1. Confirm the folder path. Never move or delete originals without explicit
   approval; default is copy + `--dry-run` preview first.
2. Install once: `pip install -e .` from this repo (Pillow + NumPy; OpenCV and
   FFmpeg optional).
3. Scan: `python scripts/gallery_quality.py scan "<folder>" --csv report.csv --html report.html`
4. Summarise for the photographer: total frames, flagged count, duplicate
   groups, top-scoring frames, and what the flags mean.
5. Organise only on approval:
   `python scripts/gallery_quality.py organise "<folder>" organised/ --dry-run`
   then without `--dry-run` (copy mode) once they confirm.
6. Remind them: scores are triage, not taste. Flagged frames go to `review/`,
   never the bin — a soft emotional frame can be the best image of the day.

## Scoring (0–100)
Resolution 25 · Sharpness 35 (variance of Laplacian) · Exposure 25
(mid-luminance distance minus clipping) · Colour 15 (saturation).
Flags: possibly_blurry, underexposed, overexposed, blown_highlights,
crushed_shadows, low_resolution, low_saturation.
Duplicates: SHA-256 exact + dHash near-duplicates; best frame is keeper.
