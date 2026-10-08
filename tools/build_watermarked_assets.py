#!/usr/bin/env python3
"""Build deterministic public watermarked derivatives from frozen original PNGs."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

CORNER_TEXT = "© Đăng Khoa · dangkhoa.dev"
CORNER_FONT_SIZE = 13
CORNER_FONT_WEIGHT = "regular"
CORNER_ICON = False
DIAGONAL_TEXT = "MAGE-FLOW TURBO · TPU v5e-8 SHOWCASE"
DIAGONAL_OPACITY = 42
DIAGONAL_ANGLE = 18
DEFAULT_REGULAR_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
DEFAULT_BOLD_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def watermark_image(src: Path, dst: Path, regular_font_path: Path, bold_font_path: Path) -> None:
    from PIL import Image, ImageDraw, ImageFont

    im = Image.open(src).convert("RGBA")
    w, h = im.size
    overlay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    corner_font = ImageFont.truetype(str(regular_font_path), CORNER_FONT_SIZE)
    bbox = draw.textbbox((0, 0), CORNER_TEXT, font=corner_font, stroke_width=1)
    text_w, text_h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad = max(14, w // 70)
    box_w = text_w + pad * 2
    box_h = text_h + pad * 2
    x = w - box_w - pad
    y = h - box_h - pad
    draw.rounded_rectangle(
        (x, y, x + box_w, y + box_h),
        radius=max(10, pad),
        fill=(0, 0, 0, 132),
        outline=(255, 255, 255, 70),
        width=1,
    )
    draw.text(
        (x + pad, y + (box_h - text_h) // 2 - 2),
        CORNER_TEXT,
        font=corner_font,
        fill=(255, 255, 255, 238),
        stroke_width=1,
        stroke_fill=(0, 0, 0, 150),
    )

    diag_font = ImageFont.truetype(str(bold_font_path), max(34, w // 22))
    diag_bbox = draw.textbbox((0, 0), DIAGONAL_TEXT, font=diag_font)
    diag_w, diag_h = diag_bbox[2] - diag_bbox[0], diag_bbox[3] - diag_bbox[1]
    layer = Image.new("RGBA", (max(diag_w + 80, 1), max(diag_h + 60, 1)), (0, 0, 0, 0))
    layer_draw = ImageDraw.Draw(layer)
    layer_draw.text(
        (40, 25),
        DIAGONAL_TEXT,
        font=diag_font,
        fill=(255, 255, 255, DIAGONAL_OPACITY),
        stroke_width=1,
        stroke_fill=(0, 0, 0, 24),
    )
    rotated = layer.rotate(DIAGONAL_ANGLE, expand=True, resample=Image.Resampling.BICUBIC)
    overlay.alpha_composite(rotated, ((w - rotated.width) // 2, (h - rotated.height) // 2))

    dst.parent.mkdir(parents=True, exist_ok=True)
    Image.alpha_composite(im, overlay).convert("RGB").save(dst, format="PNG", optimize=True)


def build(args: argparse.Namespace) -> dict[str, Any]:
    from PIL import Image, __version__ as pillow_version

    source_root = Path(args.source_root).resolve()
    output_root = Path(args.output_root).resolve()
    regular_font = Path(args.regular_font).resolve()
    bold_font = Path(args.bold_font).resolve()
    catalog = json.loads(Path(args.catalog).read_text(encoding="utf-8"))

    if output_root == source_root:
        raise ValueError("output_root must differ from source_root")
    if not regular_font.is_file() or not bold_font.is_file():
        raise FileNotFoundError("required watermark font file missing")

    entries: list[dict[str, Any]] = []
    seen_paths: set[str] = set()
    for item in catalog["sets"]:
        selection_index = item["selection_index"]
        for image in item["images"]:
            rel = image["image_src"]
            if rel in seen_paths:
                raise ValueError(f"duplicate catalog image path: {rel}")
            seen_paths.add(rel)
            src = source_root / rel
            dst = output_root / rel
            if not src.is_file():
                raise FileNotFoundError(rel)
            original_sha = sha256_file(src)
            if original_sha != image["sha256"]:
                raise ValueError(f"original SHA mismatch for {rel}: {original_sha} != {image['sha256']}")
            with Image.open(src) as probe:
                if probe.format != "PNG" or probe.size != (1024, 1024):
                    raise ValueError(f"unexpected original format/size for {rel}: {probe.format} {probe.size}")
            watermark_image(src, dst, regular_font, bold_font)
            with Image.open(dst) as probe:
                if probe.format != "PNG" or probe.size != (1024, 1024):
                    raise ValueError(f"unexpected derivative format/size for {rel}: {probe.format} {probe.size}")
            public_sha = sha256_file(dst)
            if public_sha == original_sha:
                raise ValueError(f"derivative SHA unexpectedly equals original for {rel}")
            image["public_sha256"] = public_sha
            entries.append({
                "selection_index": selection_index,
                "path": rel,
                "original_bytes": src.stat().st_size,
                "original_sha256": original_sha,
                "public_bytes": dst.stat().st_size,
                "public_sha256": public_sha,
            })

    catalog["asset_policy"] = {
        "public_full_resolution": "watermarked-derivatives",
        "original_outputs": "privately-preserved-authority",
        "hash_fields": {
            "sha256": "original-model-output",
            "public_sha256": "public-watermarked-derivative",
        },
    }

    manifest = {
        "schema_version": 2,
        "release": "v1.0.0",
        "artifact": "Mage-Flow-Turbo-TPU-v5e8-Showcase-v1.0.0-full-resolution.tar.gz",
        "artifact_role": "public-watermarked-derivatives",
        "original_outputs": "privately-preserved-authority",
        "layout_root": "assets/images/sets",
        "image_positions": len(entries),
        "unique_original_sha256": len({e["original_sha256"] for e in entries}),
        "unique_public_sha256": len({e["public_sha256"] for e in entries}),
        "watermark": {
            "corner_icon": CORNER_ICON,
            "corner_text": CORNER_TEXT,
            "corner_font_px": CORNER_FONT_SIZE,
            "corner_font_weight": CORNER_FONT_WEIGHT,
            "corner_font_file": regular_font.name,
            "corner_font_sha256": sha256_file(regular_font),
            "diagonal_text": DIAGONAL_TEXT,
            "diagonal_angle_degrees": DIAGONAL_ANGLE,
            "diagonal_opacity": DIAGONAL_OPACITY,
            "diagonal_font_file": bold_font.name,
            "diagonal_font_sha256": sha256_file(bold_font),
            "pillow_version": pillow_version,
        },
        "entries": entries,
    }
    Path(args.manifest).write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.catalog_out:
        Path(args.catalog_out).write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--source-root", required=True)
    p.add_argument("--catalog", required=True)
    p.add_argument("--output-root", required=True)
    p.add_argument("--manifest", required=True)
    p.add_argument("--catalog-out")
    p.add_argument("--regular-font", default=DEFAULT_REGULAR_FONT)
    p.add_argument("--bold-font", default=DEFAULT_BOLD_FONT)
    return p.parse_args()


def main() -> int:
    manifest = build(parse_args())
    print(json.dumps({
        "status": "PASS",
        "image_positions": manifest["image_positions"],
        "unique_original_sha256": manifest["unique_original_sha256"],
        "unique_public_sha256": manifest["unique_public_sha256"],
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
