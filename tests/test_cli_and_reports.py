from wedding_gallery_toolkit import scan_folder, write_csv, write_html
from wedding_gallery_toolkit.cli import main
from wedding_gallery_toolkit.video import probe_video


def test_reports_written(sample_gallery, tmp_path):
    reports = scan_folder(sample_gallery)
    csv_path = write_csv(reports, tmp_path / "r.csv")
    html_path = write_html(reports, tmp_path / "r.html")
    assert "IMG_0001_sharp.jpg" in csv_path.read_text()
    assert "Duplicate groups" in html_path.read_text()


def test_cli_scan_and_organise(sample_gallery, tmp_path, capsys):
    assert main(["scan", str(sample_gallery),
                 "--csv", str(tmp_path / "a.csv"),
                 "--html", str(tmp_path / "a.html")]) == 0
    assert main(["organise", str(sample_gallery),
                 str(tmp_path / "out"), "--dry-run"]) == 0
    assert "6 images" in capsys.readouterr().out


def test_probe_video_graceful(tmp_path):
    fake = tmp_path / "clip.mp4"
    fake.write_bytes(b"not a video")
    # Returns None (no ffprobe / unreadable) rather than raising.
    assert probe_video(fake) is None
