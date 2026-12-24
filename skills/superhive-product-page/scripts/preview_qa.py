#!/usr/bin/env python3
"""Headless Desktop (1200px) + Mobile (390px) Visual QA for Superhive HTML files.

Checks every target HTML file (product page index.html, faq-superhive-inner.html,
docs-superhive-inner.html, email-preview.html) for:
  - Horizontal overflow (scrollWidth > clientWidth) at Desktop and Mobile widths
  - Broken or zero-width <img> elements
  - Saves full-page PNG screenshots for visual inspection (e.g., ui-visual-validator)

Examples:
  python preview_qa.py superhive/index.html --out-dir superhive/_qa
  python preview_qa.py superhive/index.html superhive/faq-superhive-inner.html superhive/docs-superhive-inner.html
"""

from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path
from typing import List

VIEWPORTS = [
    ("desktop", 1240, 900),
    ("mobile", 390, 844),
]


def wrap_if_fragment(src: Path, temp_dir: Path) -> Path:
    text = src.read_text(encoding="utf-8")
    if "<html" in text.lower() or "<!doctype" in text.lower():
        return src
    base_href = src.parent.resolve().as_uri().rstrip("/") + "/"
    wrapped = (
        f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
        f'<meta name="viewport" content="width=device-width, initial-scale=1">'
        f'<base href="{base_href}"></head>'
        f'<body style="margin:0;padding:12px;background:#060a11;">{text}</body></html>'
    )
    out = temp_dir / f"wrapped-{src.name}"
    out.write_text(wrapped, encoding="utf-8")
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Desktop + Mobile visual QA for Superhive HTML.")
    parser.add_argument("files", nargs="+", help="HTML files to inspect.")
    parser.add_argument("--out-dir", default="superhive_qa", help="Folder for Desktop/Mobile QA screenshots.")
    parser.add_argument("--no-screenshots", action="store_true", help="Run DOM overflow/image checks only.")
    args = parser.parse_args()

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("ERROR: Playwright is required for preview_qa.py (pip install playwright).", file=sys.stderr)
        return 2

    out_dir = Path(args.out_dir).resolve()
    if not args.no_screenshots:
        out_dir.mkdir(parents=True, exist_ok=True)

    failures: List[str] = []

    with tempfile.TemporaryDirectory(prefix="superhive_qa_") as td:
        td_path = Path(td)
        with sync_playwright() as p:
            browser = p.chromium.launch()
            for raw_file in args.files:
                src = Path(raw_file).resolve()
                if not src.is_file():
                    failures.append(f"Missing file: {src}")
                    continue
                target = wrap_if_fragment(src, td_path)

                for vp_name, vw, vh in VIEWPORTS:
                    page = browser.new_page(viewport={"width": vw, "height": vh}, device_scale_factor=1)
                    page.goto(target.as_uri(), wait_until="networkidle")
                    # Force loading="lazy" images to decode so offscreen checks & full-page screenshots are accurate
                    page.evaluate(
                        """async () => {
                            const imgs = Array.from(document.querySelectorAll('img'));
                            for (const img of imgs) {
                                if (img.getAttribute('loading') === 'lazy') {
                                    img.setAttribute('loading', 'eager');
                                }
                            }
                            await Promise.all(imgs.map(img => {
                                if (img.complete && img.naturalWidth > 0) return Promise.resolve();
                                return new Promise(resolve => {
                                    const done = () => resolve();
                                    img.addEventListener('load', done, { once: true });
                                    img.addEventListener('error', done, { once: true });
                                    setTimeout(done, 4000);
                                });
                            }));
                        }"""
                    )
                    page.wait_for_timeout(150)

                    metrics = page.evaluate(
                        """() => {
                            const sw = document.documentElement.scrollWidth;
                            const cw = document.documentElement.clientWidth;
                            const sh = document.documentElement.scrollHeight;
                            const imgs = Array.from(document.querySelectorAll('img'));
                            const broken = imgs
                                .filter(i => !i.complete || i.naturalWidth === 0)
                                .map(i => i.getAttribute('src') || '(empty)');
                            return { sw, cw, sh, imgCount: imgs.length, broken };
                        }"""
                    )

                    overflow = metrics["sw"] > metrics["cw"] + 2
                    broken = metrics["broken"]
                    status = "PASS"
                    if overflow or broken:
                        status = "FAIL"
                        if overflow:
                            failures.append(
                                f"{src.name} [{vp_name} {vw}px]: horizontal overflow (scrollWidth={metrics['sw']} > clientWidth={metrics['cw']})"
                            )
                        if broken:
                            failures.append(
                                f"{src.name} [{vp_name} {vw}px]: {len(broken)} broken image(s): {', '.join(broken[:5])}"
                            )

                    shot_note = ""
                    if not args.no_screenshots:
                        shot_path = out_dir / f"{src.stem}-{vp_name}.png"
                        page.screenshot(path=str(shot_path), full_page=True)
                        shot_note = f" -> {shot_path.name}"

                    print(
                        f"[{status}] {src.name:<34} {vp_name:<7} ({vw}px) "
                        f"sw={metrics['sw']}/{metrics['cw']} h={metrics['sh']}px imgs={metrics['imgCount']} broken={len(broken)}{shot_note}"
                    )
                    page.close()
            browser.close()

    if failures:
        print(f"\nQA FAILED with {len(failures)} issue(s):")
        for f in failures:
            print(f"  - {f}")
        return 1

    print("\nPASS: All desktop & mobile QA checks succeeded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
