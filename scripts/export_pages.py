from __future__ import annotations

import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PAGES_DIR = ROOT / "pages"


def export_pages(output_dir: str | Path | None = None) -> Path:
    """Export the browser-only Cloudflare Pages bundle."""
    output = Path(output_dir) if output_dir is not None else ROOT / "dist"
    output.mkdir(parents=True, exist_ok=True)

    shutil.copy2(PAGES_DIR / "index.html", output / "index.html")
    static_out = output / "static"
    static_out.mkdir(exist_ok=True)
    for asset in (PAGES_DIR / "static").iterdir():
        if asset.is_file():
            shutil.copy2(asset, static_out / asset.name)
    return output


if __name__ == "__main__":
    print(export_pages())
