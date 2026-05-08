from pathlib import Path

from scripts.export_pages import export_pages


def test_export_pages_creates_cloudflare_static_bundle(tmp_path):
    output_dir = export_pages(tmp_path)

    assert output_dir == tmp_path
    assert (tmp_path / "index.html").exists()
    assert (tmp_path / "static" / "pages-app.js").exists()
    assert (tmp_path / "static" / "styles.css").exists()
    assert "pages-app.js" in (tmp_path / "index.html").read_text(encoding="utf-8")


def test_pages_app_is_browser_only_and_generates_audio():
    app_js = Path("pages/static/pages-app.js").read_text(encoding="utf-8")

    assert "function makePodcastScript" in app_js
    assert "function createWavBlob" in app_js
    assert "fetch(" not in app_js
    assert "URL.createObjectURL" in app_js
