#!/usr/bin/env python3
"""Build labelled contact sheets for locally reviewed story illustrations."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


def _font(size: int) -> ImageFont.ImageFont:
    for candidate in (
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ):
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def build_sheet(
    files: list[tuple[Path, str]], destination: Path, columns: int = 5
) -> None:
    thumb_size = (240, 320)
    label_height = 54
    gutter = 12
    rows = (len(files) + columns - 1) // columns
    sheet = Image.new(
        "RGB",
        (
            columns * thumb_size[0] + (columns + 1) * gutter,
            rows * (thumb_size[1] + label_height) + (rows + 1) * gutter,
        ),
        "#f5f1e8",
    )
    draw = ImageDraw.Draw(sheet)
    font = _font(15)

    for index, (path, label) in enumerate(files):
        row, column = divmod(index, columns)
        x = gutter + column * (thumb_size[0] + gutter)
        y = gutter + row * (thumb_size[1] + label_height + gutter)
        with Image.open(path) as source:
            thumb = ImageOps.fit(source.convert("RGB"), thumb_size, method=Image.Resampling.LANCZOS)
        sheet.paste(thumb, (x, y))
        draw.multiline_text((x, y + thumb_size[1] + 6), label, fill="#24211d", font=font, spacing=2)

    destination.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(destination, quality=92)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--manifest", type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    if args.manifest:
        entries = json.loads(args.manifest.read_text(encoding="utf-8"))
        for slot in (1, 2, 3):
            files: list[tuple[Path, str]] = []
            for entry in entries:
                if int(entry["selection_slot"]) != slot:
                    continue
                path = Path(entry["file"])
                if not path.is_absolute():
                    path = root.parents[1] / path
                files.append((path, f"{entry['title']}\np{entry['page_number']}"))
            if files:
                build_sheet(files, root / f"contact-slot-{slot}.jpg")
                print(f"slot {slot}: {len(files)} images")
        return

    for page in (1, 3, 6):
        paths = sorted(
            path
            for path in root.glob(f"*/page-{page}.png")
            if path.parent.name != "rejected"
        )
        files = [
            (path, path.parent.name.removeprefix("pallava-").replace("-", " "))
            for path in paths
        ]
        if files:
            build_sheet(files, root / f"contact-page-{page}.jpg")
            print(f"page {page}: {len(files)} images")


if __name__ == "__main__":
    main()
