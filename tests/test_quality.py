from wedding_gallery_toolkit import analyse_image, scan_folder


def test_sharp_scores_higher_than_blurry(sample_gallery):
    sharp = analyse_image(sample_gallery / "IMG_0001_sharp.jpg")
    blurry = analyse_image(sample_gallery / "IMG_0003_blurry.jpg")
    assert sharp.sharpness > blurry.sharpness
    assert sharp.score > blurry.score
    assert "possibly_blurry" in blurry.flags


def test_exposure_flags(sample_gallery):
    dark = analyse_image(sample_gallery / "IMG_0004_dark.jpg")
    bright = analyse_image(sample_gallery / "IMG_0005_bright.jpg")
    assert "underexposed" in dark.flags
    assert "overexposed" in bright.flags or "blown_highlights" in bright.flags


def test_resolution_and_metadata(sample_gallery):
    r = analyse_image(sample_gallery / "IMG_0006_small.jpg")
    assert (r.width, r.height) == (640, 427)
    assert "low_resolution" in r.flags
    assert r.orientation == "landscape"
    assert r.sha256 and r.dhash


def test_scan_folder(sample_gallery):
    reports = scan_folder(sample_gallery)
    assert len(reports) == 6
    assert all(0 <= r.score <= 100 for r in reports)
