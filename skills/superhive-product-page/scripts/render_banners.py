#!/usr/bin/env python3
"""Render 5 exact 1200x600px SkdSam Dark-Studio Superhive banners from JSON.

Uses Playwright (preferred, pixel-exact) or local headless Chrome/Edge fallback,
then automatically runs compress_banners.py and verify_banners.py.

Subcommands:
  render       Render all banners defined in banners.json -> superhive_banners/*.png
  init-config  Write a starter 5-banner storyboard banners.json

Examples:
  python render_banners.py init-config --output superhive/banners.json
  python render_banners.py render --config superhive/banners.json --output-dir superhive_banners
  python render_banners.py render --config superhive/banners.json --output-dir superhive_banners --format jpg
"""

from __future__ import annotations

import argparse
import html
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Optional

DEFAULT_ACCENTS = ["#ff9c48", "#5ca8ff", "#5de0c0", "#b599ff", "#f5b841"]


def find_browser() -> Optional[Path]:
    for name in ("chrome", "google-chrome", "chromium", "msedge"):
        found = shutil.which(name)
        if found:
            return Path(found)
    for p in (
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    ):
        if p.is_file():
            return p
    return None


def build_right_panel(banner: Dict, config_dir: Path, accent: str) -> str:
    img_rel = banner.get("image", "").strip()
    footer_left = html.escape(banner.get("footer_left", ""))
    footer_right = html.escape(banner.get("footer_right", ""))

    footer_html = ""
    if footer_left or footer_right:
        footer_html = f"""
        <div class="card-footer">
          <div class="foot-left"><span class="dot" style="background:{accent};"></span>{footer_left}</div>
          <div class="foot-right">{footer_right} <span style="color:{accent};font-weight:800;">&#10003;</span></div>
        </div>
        """

    if img_rel:
        img_path = Path(img_rel)
        if not img_path.is_absolute():
            img_path = (config_dir / img_rel).resolve()
        img_uri = img_path.as_uri()
        fit = banner.get("image_fit", "cover")
        return f"""
        <div class="visual-card">
          <div class="media-wrap">
            <img src="{img_uri}" alt="" style="object-fit:{fit};" />
          </div>
          {footer_html}
        </div>
        """

    # Stylized Blender-native UI card fallback/mode
    panel_title = html.escape(banner.get("panel_title", "3D Viewport Panel"))
    rows = banner.get("rows", [])
    rows_html = []
    for r in rows:
        label = html.escape(r.get("label", ""))
        badge = html.escape(r.get("badge", ""))
        tag_color = html.escape(r.get("color", accent))
        active = " active" if r.get("active") else ""
        dim = " dim" if r.get("dim") else ""
        indent = int(r.get("indent", 0)) * 22
        rows_html.append(
            f'<div class="ui-row{active}{dim}" style="padding-left:{18 + indent}px;">'
            f'<span class="swatch" style="background:{tag_color};"></span>'
            f'<span class="row-label">{label}</span>'
            f'<span class="row-badge">{badge}</span>'
            f"</div>"
        )
    return f"""
    <div class="visual-card ui-card">
      <div class="ui-header">
        <span class="ui-title">{panel_title}</span>
        <span class="ui-pill">Blender</span>
      </div>
      <div class="ui-body">{''.join(rows_html)}</div>
      {footer_html}
    </div>
    """


def build_banner_html(product_name: str, category_label: str, banner: Dict, idx: int, total: int, config_dir: Path) -> str:
    accent = html.escape(banner.get("accent", DEFAULT_ACCENTS[(idx - 1) % len(DEFAULT_ACCENTS)]))
    headline_lines = banner.get("headline_lines")
    if not headline_lines:
        headline_lines = banner.get("headline", "Feature Title").split("\n")
    headline_html = "<br>".join(html.escape(line) for line in headline_lines)
    subcopy = html.escape(banner.get("subcopy", ""))
    counter = f"{idx:02d} / {total:02d}"
    right_html = build_right_panel(banner, config_dir, accent)

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1200px;
    height: 600px;
    overflow: hidden;
    background: #0b0e14;
    font-family: "Segoe UI", "Inter", Arial, Helvetica, sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  .canvas {{
    position: relative;
    width: 1200px;
    height: 600px;
    padding: 56px 60px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 44px;
    background:
      radial-gradient(circle at 86% 48%, {accent}2e 0%, transparent 48%),
      radial-gradient(rgba(255,255,255,0.06) 1px, transparent 1px),
      linear-gradient(135deg, #0b0e14 0%, #0f1520 100%);
    background-size: 100% 100%, 24px 24px, 100% 100%;
  }}
  .left {{
    width: 470px;
    height: 100%;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    z-index: 2;
  }}
  .eyebrow {{
    display: flex;
    align-items: center;
    gap: 12px;
    font-size: 15px;
    font-weight: 800;
    letter-spacing: 2.2px;
    text-transform: uppercase;
    color: {accent};
  }}
  .mark {{
    width: 24px;
    height: 24px;
    border-radius: 6px;
    border: 2px solid {accent};
    box-shadow: inset 0 -6px 0 {accent}44;
    display: inline-block;
  }}
  .copy-mid {{
    margin-top: -10px;
  }}
  h1 {{
    font-size: 66px;
    font-weight: 900;
    line-height: 1.01;
    letter-spacing: -2.2px;
    color: #ffffff;
    margin-bottom: 22px;
  }}
  .sub {{
    font-size: 21px;
    line-height: 1.48;
    color: #b8c4d6;
    max-width: 430px;
  }}
  .counter {{
    font-size: 14px;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: #7c8ba3;
  }}
  .counter span {{
    color: {accent};
    margin-right: 16px;
  }}
  .right {{
    flex: 1;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 2;
  }}
  .visual-card {{
    width: 100%;
    height: 484px;
    border-radius: 16px;
    border: 1px solid #2b3546;
    background: #171b22;
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.55);
    overflow: hidden;
    display: flex;
    flex-direction: column;
  }}
  .media-wrap {{
    flex: 1;
    min-height: 0;
    background: #11161e;
    overflow: hidden;
  }}
  .media-wrap img {{
    width: 100%;
    height: 100%;
    display: block;
  }}
  .ui-header {{
    height: 54px;
    padding: 0 20px;
    background: #1d222b;
    border-bottom: 1px solid #2b3443;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }}
  .ui-title {{
    color: #e9f0fa;
    font-size: 16px;
    font-weight: 700;
  }}
  .ui-pill {{
    font-size: 12px;
    font-weight: 700;
    color: #9ab0cc;
    background: #13171e;
    border: 1px solid #2c3748;
    border-radius: 999px;
    padding: 4px 12px;
  }}
  .ui-body {{
    flex: 1;
    padding: 12px 0;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }}
  .ui-row {{
    height: 46px;
    padding: 0 20px;
    display: flex;
    align-items: center;
    gap: 12px;
    color: #e6edf8;
    font-size: 17px;
    border-left: 3px solid transparent;
  }}
  .ui-row.active {{
    background: #2b4c73;
    border-left-color: {accent};
    font-weight: 700;
  }}
  .ui-row.dim {{
    color: #7c899c;
  }}
  .swatch {{
    width: 12px;
    height: 12px;
    border-radius: 3px;
    flex-shrink: 0;
  }}
  .row-label {{
    flex: 1;
  }}
  .row-badge {{
    font-size: 14px;
    color: #9cb0c9;
  }}
  .card-footer {{
    height: 54px;
    padding: 0 20px;
    background: #141922;
    border-top: 1px solid #273140;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 16px;
  }}
  .foot-left {{
    color: {accent};
    font-weight: 800;
    display: flex;
    align-items: center;
    gap: 10px;
  }}
  .dot {{
    width: 10px;
    height: 10px;
    border-radius: 3px;
    display: inline-block;
  }}
  .foot-right {{
    color: #dbe5f4;
    font-weight: 600;
  }}
</style>
</head>
<body>
  <div class="canvas">
    <div class="left">
      <div class="eyebrow"><span class="mark"></span>{html.escape(product_name)}</div>
      <div class="copy-mid">
        <h1>{headline_html}</h1>
        <p class="sub">{subcopy}</p>
      </div>
      <div class="counter"><span>{counter}</span>{html.escape(category_label)}</div>
    </div>
    <div class="right">
      {right_html}
    </div>
  </div>
</body>
</html>
"""


def render_html_files(pairs: List[tuple[Path, Path]]) -> None:
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1200, "height": 600}, device_scale_factor=1)
            for html_file, out_png in pairs:
                page.goto(html_file.as_uri(), wait_until="networkidle")
                page.screenshot(path=str(out_png), full_page=False)
            browser.close()
        return
    except Exception:
        pass

    browser_exe = find_browser()
    if not browser_exe:
        raise RuntimeError("Neither Playwright nor Chrome/Edge was found to render banners.")

    for html_file, out_png in pairs:
        cmd = [
            str(browser_exe),
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--window-size=1200,600",
            f"--screenshot={out_png}",
            html_file.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0 or not out_png.is_file():
            raise RuntimeError(f"Headless browser screenshot failed for {html_file}: {res.stderr}")


def cmd_render(args: argparse.Namespace) -> int:
    cfg_path = Path(args.config).resolve()
    if not cfg_path.is_file():
        print(f"ERROR: Config not found: {cfg_path}", file=sys.stderr)
        return 2

    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    product_name = cfg.get("product_name", "MY ADD-ON")
    category_label = cfg.get("category_label", "BLENDER ADD-ON")
    banners = cfg.get("banners", [])
    if not banners:
        print("ERROR: No banners defined in config.", file=sys.stderr)
        return 2

    out_dir = Path(args.output_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    total = len(banners)

    with tempfile.TemporaryDirectory(prefix="superhive_banners_") as td:
        td_path = Path(td)
        pairs = []
        for idx, b in enumerate(banners, start=1):
            slug = b.get("slug", f"{idx:02d}-banner")
            if not slug[:2].isdigit():
                slug = f"{idx:02d}-{slug}"
            html_text = build_banner_html(product_name, category_label, b, idx, total, cfg_path.parent)
            h_file = td_path / f"{slug}.html"
            h_file.write_text(html_text, encoding="utf-8")
            out_png = out_dir / f"{slug}.png"
            pairs.append((h_file, out_png))

        render_html_files(pairs)
        print(f"Rendered {len(pairs)} banner(s) -> {out_dir}")

    script_dir = Path(__file__).resolve().parent
    if not args.no_compress:
        comp_cmd = [
            sys.executable,
            str(script_dir / "compress_banners.py"),
            str(out_dir),
            "--format", args.format,
            "--quality", str(args.quality),
            "--target-kb", str(args.target_kb),
        ]
        subprocess.run(comp_cmd, check=True)

    ver_cmd = [sys.executable, str(script_dir / "verify_banners.py"), str(out_dir)]
    res = subprocess.run(ver_cmd)
    return res.returncode


def cmd_init_config(args: argparse.Namespace) -> int:
    starter = {
        "product_name": "MY BLENDER ADD-ON",
        "category_label": "BLENDER ADD-ON",
        "banners": [
            {
                "slug": "01-hero",
                "accent": "#ff9c48",
                "headline_lines": ["Core Feature", "in One Click"],
                "subcopy": "Lead with the clearest visual benefit artists notice immediately.",
                "image": "",
                "panel_title": "3D Viewport · My Add-on",
                "rows": [
                    {"label": "Primary Action", "badge": "Active", "active": True},
                    {"label": "Non-destructive Backup", "badge": "Saved", "color": "#5de0c0"},
                    {"label": "Blender 3.6 – 5.2", "badge": "Unified ZIP", "color": "#5ca8ff"},
                ],
                "footer_left": "Ready to blend",
                "footer_right": "1-click workflow",
            },
            {
                "slug": "02-workflow-a",
                "accent": "#5ca8ff",
                "headline_lines": ["Signature", "Workflow"],
                "subcopy": "Show the daily task this tool speeds up dramatically.",
                "image": "",
                "panel_title": "Workflow Tools",
                "rows": [
                    {"label": "Target Selection", "badge": "Isolated", "active": True},
                    {"label": "Surrounding Scene", "badge": "Protected", "dim": True},
                ],
                "footer_left": "Fast focus",
                "footer_right": "Reversible",
            },
            {
                "slug": "03-smart-tools",
                "accent": "#5de0c0",
                "headline_lines": ["Smart", "Automation"],
                "subcopy": "Rule-based presets and batch actions without repetitive clicks.",
                "image": "",
                "panel_title": "Smart Rules",
                "rows": [
                    {"label": "Rule Match", "badge": "Auto", "active": True},
                    {"label": "Batch Apply", "badge": "Instant"},
                ],
                "footer_left": "Smart Rules",
                "footer_right": "Zero clutter",
            },
            {
                "slug": "04-safety",
                "accent": "#b599ff",
                "headline_lines": ["Safe &", "Reversible"],
                "subcopy": "Save snapshots and step back whenever you test changes.",
                "image": "",
                "panel_title": "Snapshots & History",
                "rows": [
                    {"label": "Checkpoint Saved", "badge": "v1", "active": True},
                    {"label": "Restore Originals", "badge": "1 click"},
                ],
                "footer_left": "Snapshots",
                "footer_right": "Non-destructive",
            },
            {
                "slug": "05-ecosystem",
                "accent": "#f5b841",
                "headline_lines": ["Built for", "Blender 3.6–5.2"],
                "subcopy": "One installable ZIP supporting Blender 4.2+ Extensions and Legacy add-ons.",
                "image": "",
                "panel_title": "Unified Package",
                "rows": [
                    {"label": "Blender 4.2 – 5.2", "badge": "Extension", "active": True},
                    {"label": "Blender 3.6 – 4.1", "badge": "Legacy"},
                ],
                "footer_left": "SkdSam",
                "footer_right": "Single ZIP",
            },
        ],
    }
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(starter, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote starter 5-banner config: {out}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Render 5 exact 1200x600 Superhive banners.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_ren = sub.add_parser("render", help="Render banners from JSON, compress, and verify.")
    p_ren.add_argument("--config", required=True, help="Path to banners.json.")
    p_ren.add_argument("--output-dir", required=True, help="Output directory (e.g., superhive_banners).")
    p_ren.add_argument("--format", choices=("keep", "png", "jpg"), default="keep")
    p_ren.add_argument("--quality", type=int, default=88)
    p_ren.add_argument("--target-kb", type=int, default=350)
    p_ren.add_argument("--no-compress", action="store_true")
    p_ren.set_defaults(func=cmd_render)

    p_init = sub.add_parser("init-config", help="Create a starter 5-banner banners.json.")
    p_init.add_argument("--output", required=True, help="Output JSON path.")
    p_init.set_defaults(func=cmd_init_config)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
