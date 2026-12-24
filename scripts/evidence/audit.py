"""Verify the archived course cards without Git, Chrome or the original host."""

from __future__ import annotations

from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import struct
from tempfile import TemporaryDirectory

from .record import load_manifest, safe_path
from .render import render_report


def require(condition: bool, path: Path, reason: str) -> None:
    if not condition:
        raise ValueError(f"{path.name} — {reason}")


def check_png(path: Path, meta: dict) -> None:
    data = safe_path(path).read_bytes()
    require(data.startswith(b"\x89PNG\r\n\x1a\n") and len(data) >= 24, path, "неверный PNG")
    require(struct.unpack(">II", data[16:24]) == (meta["width"], meta["height"]), path, "размер")
    require(meta["png_file"] == path.name, path, "имя файла")
    require(hashlib.sha256(data).hexdigest() == meta["png_sha256"], path, "контрольная сумма")


def read_meta(png: Path) -> dict:
    return json.loads(safe_path(png.with_suffix(".png.json")).read_text(encoding="utf-8"))


def audit(root: Path) -> tuple[int, int, int, int]:
    """Only follow the explicit local PNG links in the course index."""
    index = safe_path(root / "СКРИНШОТЫ.md")
    links = re.findall(r"\]\(<([^>]+\.png)>\)", index.read_text(encoding="utf-8"))
    require(bool(links) and len(links) == len(set(links)), index, "пустой список или повтор снимка")
    manifests = set()
    commands = frames = 0
    with TemporaryDirectory() as temporary:
        for i, link in enumerate(links):
            require(bool(re.fullmatch(
                r"(?:Семинар|Зачёт) \d\d\.\d\d\.\d{4}/screenshots/[\w-]+\.png", link
            )), index, "недопустимый путь к снимку")
            png = root / link
            meta = read_meta(png)
            require(meta["kind"] in {"archive_render", "report_capture"} and meta["width"] == 1440, png, "формат")
            require(datetime.fromisoformat(meta["started_at"]) <= datetime.fromisoformat(meta["finished_at"]),
                    png, "время оформления")
            check_png(png, meta)
            relative = meta["source_html"]
            require(bool(re.fullmatch(r"evidence/[\w-]+/[\w-]+\.html", relative)), png, "путь HTML")
            page = safe_path(png.parent.parent / relative)
            text = page.read_text(encoding="utf-8")
            require(hashlib.sha256(text.encode()).hexdigest() == meta["html_sha256"], page, "изменён HTML")
            require(not re.search(r"\b[a-zA-Z]:[\\/]|Рабочий каталог:|Сформировано:|Git: |HEAD (до|после) команды:", text),
                    page, "локальный путь или служебная подпись")
            manifest = page.parent / "manifest.json"
            if manifest not in manifests:
                load_manifest(manifest)
                manifests.add(manifest)
            if "browser_png" in meta:
                name = meta["browser_png"]
                require(bool(re.fullmatch(r"[\w-]+-browser\.png", name)), page, "имя исходного PNG")
                browser = page.parent / name
                original = read_meta(browser)
                check_png(browser, original)
                require(f'src="{name}"' in text and original["started_at"] in text, page, "источник снимка")
                frames += 1
            else:
                rendered = render_report(
                    manifest, Path(temporary) / f"{i}.html", title=meta["page_title"],
                    description=meta["description"], labels=meta["labels"], tail=meta["tail"],
                )
                require(rendered.read_text(encoding="utf-8") == text, page, "расхождение с журналом")
                commands += len(meta["labels"])
    return len(links), len(manifests), commands, frames


if __name__ == "__main__":
    cards, records, shown, browser_frames = audit(Path(__file__).resolve().parents[2])
    print(f"Проверено снимков — {cards}, журналов — {records}, "
          f"команд на карточках — {shown}, снимков браузера — {browser_frames}.")
