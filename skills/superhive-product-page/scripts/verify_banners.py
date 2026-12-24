#!/usr/bin/env python3
"""Verify Superhive product gallery banners (5 x 1200x600px, <5MB, static #1).

Zero third-party dependencies (Python 3.10+ standard library only).

Usage:
  python verify_banners.py "path/to/superhive_banners"
  python verify_banners.py "path/to/superhive_banners" --allow-larger-2to1
"""

from __future__ import annotations

import argparse
import struct
import sys
from pathlib import Path
from typing import Optional, Tuple

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp"}
MAX_BYTES = 5 * 1024 * 1024  # 5 MB Superhive limit
RECOMMENDED_MAX_KB = 450     # Target soft limit for fast gallery loading


def read_image_info(path: Path) -> Tuple[str, Optional[int], Optional[int], bool]:
    data = path.read_bytes()

    # PNG
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24:
        w, h = struct.unpack(">II", data[16:24])
        is_anim = b"acTL" in data[:128]
        return "PNG", w, h, is_anim

    # GIF
    if data[:6] in (b"GIF87a", b"GIF89a") and len(data) >= 10:
        w, h = struct.unpack("<HH", data[6:10])
        return "GIF", w, h, True

    # WEBP
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP" and len(data) >= 30:
        chunk = data[12:16]
        is_anim = b"ANIM" in data[:128]
        if chunk == b"VP8X":
            w = 1 + int.from_bytes(data[24:27], "little")
            h = 1 + int.from_bytes(data[27:30], "little")
            return "WEBP", w, h, is_anim
        if chunk == b"VP8 ":
            w, h = struct.unpack("<HH", data[26:30])
            return "WEBP", w & 0x3FFF, h & 0x3FFF, is_anim
        if chunk == b"VP8L":
            bits = struct.unpack("<I", data[21:25])[0]
            w = (bits & 0x3FFF) + 1
            h = ((bits >> 14) & 0x3FFF) + 1
            return "WEBP", w, h, is_anim
        return "WEBP", None, None, is_anim

    # JPEG
    if data[:2] == b"\xff\xd8":
        idx = 2
        while idx < len(data) - 9:
            if data[idx] != 0xFF:
                idx += 1
                continue
            marker = data[idx + 1]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack(">HH", data[idx + 5 : idx + 9])
                return "JPEG", w, h, False
            if marker in (0xD8, 0xD9) or (0xD0 <= marker <= 0xD7):
                idx += 2
                continue
            seg_len = struct.unpack(">H", data[idx + 2 : idx + 4])[0]
            if seg_len < 2:
                break
            idx += 2 + seg_len
        return "JPEG", None, None, False

    return "UNKNOWN", None, None, False


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify Superhive 5-banner (1200x600px) requirements.")
    parser.add_argument("directory", help="Directory containing product banners.")
    parser.add_argument("--expected-count", type=int, default=5, help="Expected banner count (default: 5).")
    parser.add_argument(
        "--allow-larger-2to1",
        action="store_true",
        help="Allow images larger than 1200x600 if exact 2:1 aspect ratio.",
    )
    args = parser.parse_args()

    banner_dir = Path(args.directory)
    if not banner_dir.is_dir():
        print(f"ERROR: Directory not found: {banner_dir}", file=sys.stderr)
        return 2

    files = sorted(p for p in banner_dir.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXTS)
    errors = []

    if len(files) < args.expected_count:
        errors.append(f"Found {len(files)} banner(s), expected at least {args.expected_count}.")
    elif len(files) != args.expected_count:
        print(f"NOTE: Found {len(files)} images (default target is {args.expected_count}).")

    print(f"{'File':<28} {'Fmt':<6} {'Size':<11} {'KB':>7}  Status")
    print("-" * 68)

    for idx, f in enumerate(files, start=1):
        fmt, w, h, is_anim = read_image_info(f)
        size_bytes = f.stat().st_size
        size_kb = size_bytes / 1024
        issues = []

        if w is None or h is None:
            issues.append("unreadable dimensions")
        else:
            if args.allow_larger_2to1:
                if w < 1200 or h < 600 or w != h * 2:
                    issues.append(f"must be >=1200x600 with 2:1 ratio (got {w}x{h})")
            else:
                if (w, h) != (1200, 600):
                    issues.append(f"must be exact 1200x600 (got {w}x{h})")

        if size_bytes > MAX_BYTES:
            issues.append(f"exceeds 5MB ({size_kb/1024:.2f}MB)")

        if idx == 1 and (fmt == "GIF" or is_anim):
            issues.append("featured banner #1 must be a static image (not GIF/animated)")

        dim_str = f"{w}x{h}" if w and h else "unknown"
        if issues:
            status = "FAIL: " + "; ".join(issues)
        elif size_kb > RECOMMENDED_MAX_KB:
            status = f"PASS (heavy: >{RECOMMENDED_MAX_KB}KB — run compress_banners.py)"
        else:
            status = "PASS"
        print(f"{f.name:<28} {fmt:<6} {dim_str:<11} {size_kb:7.1f}  {status}")

        for issue in issues:
            errors.append(f"{f.name}: {issue}")

    print("-" * 68)
    if errors:
        print(f"FAILED with {len(errors)} error(s):")
        for e in errors:
            print(f"  - {e}")
        return 1

    print(f"PASS: All {len(files)} banners meet Superhive requirements.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
