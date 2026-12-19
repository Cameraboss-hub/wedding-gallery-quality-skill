from wedding_gallery_toolkit import find_duplicate_groups, organise, scan_folder


def test_duplicate_detection(sample_gallery):
    groups = find_duplicate_groups(scan_folder(sample_gallery))
    names = [{r.filename for r in g} for g in groups]
    assert any("IMG_0001_sharp.jpg" in n and "IMG_0002_sharp_copy.jpg" in n
               for n in names)


def test_organise_copies_and_keeps_originals(sample_gallery, tmp_path):
    out = tmp_path / "organised"
    plan = organise(scan_folder(sample_gallery), out)
    assert sum(len(v) for v in plan.values()) == 6
    assert len(plan["duplicates"]) >= 1
    assert (out / "selects").is_dir()
    assert (sample_gallery / "IMG_0001_sharp.jpg").exists()  # copy, not move


def test_organise_dry_run_writes_nothing(sample_gallery, tmp_path):
    out = tmp_path / "dry"
    plan = organise(scan_folder(sample_gallery), out, dry_run=True)
    assert sum(len(v) for v in plan.values()) == 6
    assert not out.exists()
