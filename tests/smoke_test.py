from __future__ import annotations

import json
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"


class AuditParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: list[str] = []
        self.refs: list[str] = []
        self.inline_script = ""
        self.in_script = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if "id" in values and values["id"]:
            self.ids.append(values["id"])
        for key in ("href", "src"):
            value = values.get(key)
            if value and value.startswith("./"):
                self.refs.append(value)
        if tag == "script" and not values.get("src"):
            self.in_script = True

    def handle_endtag(self, tag: str) -> None:
        if tag == "script":
            self.in_script = False

    def handle_data(self, data: str) -> None:
        if self.in_script:
            self.inline_script += data


def main() -> None:
    assert INDEX.is_file(), "index.html is missing"
    source = INDEX.read_text(encoding="utf-8")
    parser = AuditParser()
    parser.feed(source)
    duplicates = sorted({item for item in parser.ids if parser.ids.count(item) > 1})
    assert not duplicates, f"Duplicate HTML ids: {duplicates}"
    assert len(parser.ids) >= 20, "Expected the full app sections and controls"
    assert len(parser.inline_script.strip()) > 1000, "Inline app script is missing"
    assert "serviceWorker" in source, "PWA service worker registration is missing"

    for ref in parser.refs:
        target = (ROOT / ref.removeprefix("./")).resolve()
        assert target.is_relative_to(ROOT.resolve()), f"Unsafe local path: {ref}"
        assert target.is_file(), f"Missing local asset: {ref}"

    manifest = json.loads((ROOT / "manifest.webmanifest").read_text(encoding="utf-8"))
    assert manifest["start_url"] == "./index.html"
    assert manifest["scope"] == "./"

    wallpapers = sorted((ROOT / "wallpapers").glob("*.svg"))
    assert len(wallpapers) == 8, f"Expected 8 wallpapers, found {len(wallpapers)}"
    for wallpaper in wallpapers:
        ET.parse(wallpaper)

    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as handle:
        handle.write(parser.inline_script)
        script_path = Path(handle.name)
    try:
        subprocess.run(["node", "--check", str(script_path)], check=True, capture_output=True, text=True)
    finally:
        script_path.unlink(missing_ok=True)

    print("AFTERHOURS CHECKS: OK")


if __name__ == "__main__":
    main()
