#!/usr/bin/env python3
"""Compress Superhive 1200x600 gallery banners without visible quality loss.

Preserves Superhive-compatible PNG/JPG gallery formats by default:
  - PNG: strips metadata, drops opaque alpha, saves lossless optimize=True (level 9).
         If still larger than --target-kb (default 350 KB), applies high-quality
         quantization (pngquant 80-95 if installed, else Pillow fast-octree/median-cut)
         unless --lossless-only is set.
  - JPG: strips metadata, saves progressive 4:4:4 JPEG (subsampling=0, quality=88)
         so banner typography and UI accents stay crisp without chroma bleed.
  - Optional --format jpg: converts heavy 3D-render PNGs to crisp progressive 4:4:4 JPG.
  - Optional --format webp: converts description stills to high-quality static WebP.

Requires Pillow (`pip install pillow`). Falls back gracefully with a clear message.

Examples:
  python compress_banners.py "superhive_banners"
  python compress_banners.py "superhive_banners" --format jpg --quality 88
  python compress_banners.py "superhive_banners" --lossless-only --dry-run
"""

from __future__ import annotations

import argparse
import io
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Optional, Tuple

try:
    from PIL import Image
except ImportError:
    print("ERROR: Pillow is required. Install it with: python -m pip install pillow", file=sys.stderr)
    raise SystemExit(2)

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def is_opaque(img: Image.Image) -> bool:
    if img.mode in ("RGB", "L"):
        return True
    if img.mode in ("RGBA", "LA"):
        alpha = img.getchannel("A")
        lo, _ = alpha.getextrema()
        return lo == 255
    return False


def encode_png_lossless(img: Image.Image) -> bytes:
    work = img.convert("RGB") if is_opaque(img) else img.convert("RGBA")
    buf = io.BytesIO()
    work.save(buf, format="PNG", optimize=True, compress_level=9)
    return buf.getvalue()


def encode_png_quantized(img: Image.Image, raw_png_bytes: bytes) -> bytes:
    pngquant = shutil.which("pngquant")
    if pngquant:
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "in.png"
            dst = Path(td) / "out.png"
            src.write_bytes(raw_png_bytes)
            res = subprocess.run(
                [pngquant, "--quality=82-96", "--speed=1", "--strip", "--output", str(dst), str(src)],
                capture_output=True,
            )
            if res.returncode == 0 and dst.is_file():
                return dst.read_bytes()

    # Pillow high-quality quantization fallback
    if is_opaque(img):
        q = img.convert("RGB").quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG)
    else:
        q = img.convert("RGBA").quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG)
    buf = io.BytesIO()
    q.save(buf, format="PNG", optimize=True, compress_level=9)
    return buf.getvalue()


def encode_jpg(img: Image.Image, quality: int) -> bytes:
    rgb = img.convert("RGB")
    buf = io.BytesIO()
    # subsampling=0 (4:4:4) keeps dark-UI banner text & thin accent lines razor sharp
    rgb.save(buf, format="JPEG", quality=quality, optimize=True, progressive=True, subsampling=0)
    return buf.getvalue()


def encode_webp(img: Image.Image, quality: int) -> bytes:
    work = img.convert("RGB") if is_opaque(img) else img.convert("RGBA")
    buf = io.BytesIO()
    work.save(buf, format="WEBP", quality=quality, method=6)
    return buf.getvalue()


def compress_file(
    path: Path,
    target_format: str,
    quality: int,
    target_kb: int,
    lossless_only: bool,
) -> Tuple[Path, bytes, str]:
    orig_bytes = path.read_bytes()
    with Image.open(io.BytesIO(orig_bytes)) as img:
        img.load()
        ext = path.suffix.lower()
        out_fmt = target_format if target_format != "keep" else ("jpg" if ext in (".jpg", ".jpeg") else ext.lstrip("."))

        if out_fmt == "png":
            best = encode_png_lossless(img)
            note = "png-lossless"
            if not lossless_only and len(best) > target_kb * 1024:
                quant = encode_png_quantized(img, best)
                if len(quant) < len(best):
                    best = quant
                    note = "png-quant256"
            out_path = path.with_suffix(".png")
            return out_path, best, note

        if out_fmt == "jpg":
            best = encode_jpg(img, quality=quality)
            out_path = path.with_suffix(".jpg")
            return out_path, best, f"jpg-q{quality}-444"

        if out_fmt == "webp":
            best = encode_webp(img, quality=quality)
            out_path = path.with_suffix(".webp")
            return out_path, best, f"webp-q{quality}"

        raise ValueError(f"Unsupported output format: {out_fmt}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Auto-compress Superhive 1200x600 banners for fast loading.")
    parser.add_argument("directory", help="Directory containing banners (e.g., superhive_banners).")
    parser.add_argument(
        "--format",
        choices=("keep", "png", "jpg", "webp"),
        default="keep",
        help="Output format (default: keep existing PNG/JPG for Superhive gallery compatibility).",
    )
    parser.add_argument("--quality", type=int, default=88, help="Quality for JPG/WebP (default: 88).")
    parser.add_argument(
        "--target-kb",
        type=int,
        default=350,
        help="PNG size threshold in KB above which near-lossless 256-color quantization is tried (default: 350).",
    )
    parser.add_argument(
        "--lossless-only",
        action="store_true",
        help="For PNGs, only strip metadata and apply lossless compression (skip quantization).",
    )
    parser.add_argument(
        "--output-dir",
        help="Write compressed files to a separate directory instead of updating in place.",
    )
    parser.add_argument("--dry-run", action="store_true", help="Report potential savings without modifying files.")
    args = parser.parse_args()

    src_dir = Path(args.directory)
    if not src_dir.is_dir():
        print(f"ERROR: Directory not found: {src_dir}", file=sys.stderr)
        return 2

    out_dir: Optional[Path] = Path(args.output_dir) if args.output_dir else None
    if out_dir and not args.dry_run:
        out_dir.mkdir(parents=True, exist_ok=True)

    files = sorted(p for p in src_dir.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXTS)
    if not files:
        print(f"No banner images found in {src_dir}")
        return 1

    print(f"{'File':<26} {'Before':>8} {'After':>8} {'Saved':>8}  Method")
    print("-" * 74)

    total_before = 0
    total_after = 0

    for src in files:
        orig_size = src.stat().st_size
        total_before += orig_size
        dest_path, new_bytes, method = compress_file(
            src,
            target_format=args.format,
            quality=args.quality,
            target_kb=args.target_kb,
            lossless_only=args.lossless_only,
        )
        if out_dir:
            dest_path = out_dir / dest_path.name

        same_format = dest_path.suffix.lower() == src.suffix.lower()
        if same_format and len(new_bytes) >= orig_size:
            final_size = orig_size
            method = "kept-original (already optimal)"
            if out_dir and not args.dry_run:
                shutil.copy2(src, dest_path)
        else:
            final_size = len(new_bytes)
            if not args.dry_run:
                dest_path.write_bytes(new_bytes)
                if not out_dir and dest_path != src and src.exists():
                    src.unlink()

        total_after += final_size
        pct = ((orig_size - final_size) / orig_size * 100.0) if orig_size else 0.0
        print(f"{src.name:<26} {orig_size/1024:7.1f}K {final_size/1024:7.1f}K {pct:6.1f}%   {method}")

    total_pct = ((total_before - total_after) / total_before * 100.0) if total_before else 0.0
    print("-" * 74)
    label = "DRY RUN" if args.dry_run else "DONE"
    print(f"{label:<26} {total_before/1024:7.1f}K {total_after/1024:7.1f}K {total_pct:6.1f}%   total")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
