#!/usr/bin/env python3
"""Validate and compile Superhive (Blender Market) product page and email HTML.

Zero third-party dependencies (Python 3.10+ standard library only).

Examples:
  python validate_superhive_html.py check path/to/product-superhive-inner.html
  python validate_superhive_html.py check path/to/index.html --allow-local-images
  python validate_superhive_html.py check path/to/faq-superhive-inner.html
  python validate_superhive_html.py check path/to/docs-superhive-inner.html
  python validate_superhive_html.py check path/to/email-campaign-inner.html --mode email
  python validate_superhive_html.py check-meta \\
      --tags path/to/tags.txt \\
      --social path/to/social-excerpt.txt
  python validate_superhive_html.py init-mapping \\
      --input path/to/index.html \\
      --output path/to/superhive-image-mapping.json
  python validate_superhive_html.py extract-urls \\
      --input path/to/index.html \\
      --pasted-html path/to/superhive-upload-dump.html \\
      --output path/to/superhive-image-mapping.json
  python validate_superhive_html.py compile \\
      --input path/to/index.html \\
      --mapping path/to/superhive-image-mapping.json \\
      --output path/to/product-superhive-inner.html
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from typing import Dict, List, Tuple

# Official Superhive accepted HTML tags
ALLOWED_TAGS = {
    "a", "abbr", "acronym", "address", "b", "big", "blockquote", "br",
    "caption", "cite", "code", "colgroup", "dd", "del", "dfn", "div", "dl",
    "dt", "em", "font", "h1", "h2", "h3", "h4", "h5", "h6", "hr", "i",
    "iframe", "img", "ins", "kbd", "li", "ol", "p", "pre", "s", "samp",
    "small", "source", "span", "strike", "strong", "sub", "sup", "table",
    "tbody", "td", "tfoot", "th", "thead", "tr", "tt", "u", "ul", "var",
    "video",
}

# Official Superhive accepted HTML attributes
ALLOWED_ATTRS = {
    "abbr", "align", "allowfullscreen", "alt", "autoplay", "cite", "class",
    "color", "colspan", "contenteditable", "controls", "datetime", "draggable",
    "frameborder", "height", "href", "loop", "muted", "name", "poster",
    "rowspan", "scope", "src", "style", "target", "title", "type", "width",
    "xml:lang",
}

# Email-client table compatibility attributes permitted in --mode email
EMAIL_EXTRA_ATTRS = {
    "bgcolor", "border", "cellpadding", "cellspacing", "role",
}

# Progressive hint attributes that Superhive may strip harmlessly (warn, do not fail)
SOFT_ATTRS = {"loading"}

FORBIDDEN_CSS_PROPS = {
    "gap", "row-gap", "column-gap", "grid-gap",
    "grid", "grid-template", "grid-template-columns", "grid-template-rows",
    "grid-column", "grid-row", "grid-area", "place-items", "place-content",
}

IMPORTANT_REQUIRED_PAGE = {"margin", "padding", "box-sizing"}
IMPORTANT_REQUIRED_EMAIL = {"margin", "padding"}


class SuperhiveHTMLValidator(HTMLParser):
    def __init__(self, mode: str = "page", allow_local_images: bool = False) -> None:
        super().__init__(convert_charrefs=False)
        self.mode = mode
        self.allow_local_images = allow_local_images
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.tag_count = 0
        self.img_count = 0

    def _loc(self) -> str:
        line, col = self.getpos()
        return f"L{line}:C{col}"

    def handle_decl(self, decl: str) -> None:
        if not self.allow_local_images:
            self.errors.append(
                f"{self._loc()} Document declaration <!{decl}> must be omitted from paste-ready inner HTML."
            )

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, str | None]]) -> None:
        tag_l = tag.lower()
        self.tag_count += 1

        if tag_l not in ALLOWED_TAGS:
            self.errors.append(f"{self._loc()} Disallowed tag <{tag_l}> (stripped by Superhive).")

        allowed_attrs = ALLOWED_ATTRS | (EMAIL_EXTRA_ATTRS if self.mode == "email" else set())
        attr_map: Dict[str, str] = {}

        for raw_name, val in attrs:
            name = raw_name.lower()
            attr_map[name] = val or ""

            if name.startswith("on"):
                self.errors.append(f"{self._loc()} Inline JS event attribute '{name}' on <{tag_l}> is forbidden.")
            elif name.startswith("data-"):
                self.errors.append(f"{self._loc()} Custom attribute '{name}' on <{tag_l}> is stripped by Superhive.")
            elif name in SOFT_ATTRS:
                self.warnings.append(
                    f"{self._loc()} Attribute '{name}' on <{tag_l}> is not on Superhive's published whitelist (harmless if stripped)."
                )
            elif name not in allowed_attrs:
                self.errors.append(f"{self._loc()} Disallowed attribute '{name}' on <{tag_l}>.")

            if name == "style" and val:
                self._validate_style(tag_l, val)

        if tag_l == "img":
            self.img_count += 1
            src = attr_map.get("src", "").strip()
            alt = attr_map.get("alt", "").strip()
            if not alt:
                self.errors.append(f"{self._loc()} <img> is missing descriptive alt text.")
            if not src:
                self.errors.append(f"{self._loc()} <img> is missing src.")
            else:
                if not self.allow_local_images:
                    if src.startswith("file:") or not re.match(r"^https?://", src, re.IGNORECASE):
                        self.errors.append(
                            f"{self._loc()} <img> src '{src}' is not an uploaded HTTPS URL (remap via superhive-image-mapping.json)."
                        )
                src_path = src.split("?", 1)[0].split("#", 1)[0].lower()
                if src_path.endswith((".gif", ".png", ".bmp")):
                    self.warnings.append(
                        f"{self._loc()} <img> '{src}' uses {Path(src_path).suffix}; prefer .webp (still or animated) to keep file sizes small."
                    )

        if tag_l == "a":
            href = attr_map.get("href", "").strip()
            if href.lower().startswith("javascript:"):
                self.errors.append(f"{self._loc()} javascript: href on <a> is forbidden.")
            if href.startswith("#"):
                self.warnings.append(
                    f"{self._loc()} Anchor link '{href}' may fail because Superhive strips id attributes."
                )

    def _validate_style(self, tag_l: str, style: str) -> None:
        loc = self._loc()
        low = style.lower()

        if "var(" in low:
            self.errors.append(f"{loc} CSS custom property var(...) in <{tag_l}> is not supported (no <style> root).")
        if "oklch(" in low or "color-mix(" in low:
            self.errors.append(f"{loc} Modern CSS color function in <{tag_l}> should be replaced with hex colors.")
        if "javascript:" in low or "expression(" in low:
            self.errors.append(f"{loc} Unsafe CSS value in <{tag_l}>.")

        important_props = IMPORTANT_REQUIRED_EMAIL if self.mode == "email" else IMPORTANT_REQUIRED_PAGE

        for decl in style.split(";"):
            decl = decl.strip()
            if not decl or ":" not in decl:
                continue
            prop, val = decl.split(":", 1)
            prop = prop.strip().lower()
            val_clean = val.strip().lower()

            if prop in FORBIDDEN_CSS_PROPS:
                self.errors.append(
                    f"{loc} Brittle/stripped CSS property '{prop}' on <{tag_l}> (use negative-margin Flexbox instead)."
                )
            elif prop == "display" and re.search(r"\b(inline-)?grid\b", val_clean):
                self.errors.append(
                    f"{loc} 'display:grid' on <{tag_l}> is forbidden (use wrapping Flexbox)."
                )
            elif prop == "position":
                if any(tok in val_clean for tok in ("fixed", "sticky")):
                    self.errors.append(f"{loc} 'position:{val_clean}' on <{tag_l}> is forbidden.")
                elif "absolute" in val_clean:
                    self.warnings.append(f"{loc} 'position:absolute' on <{tag_l}> can break inside Superhive.")

            if prop in important_props and "!important" not in val_clean:
                # Ignore zero-padding/margin only on img borderless style? Keep consistent for safety.
                self.warnings.append(
                    f"{loc} '{prop}' on <{tag_l}> lacks '!important' and may be overridden by Superhive host CSS."
                )


def extract_body_inner(html_text: str) -> str:
    match = re.search(r"<body\b[^>]*>(.*?)</body>", html_text, flags=re.IGNORECASE | re.DOTALL)
    if match:
        return match.group(1).strip()
    return html_text.strip()


def check_html(text: str, mode: str, allow_local_images: bool) -> Tuple[List[str], List[str], int, int]:
    validator = SuperhiveHTMLValidator(mode=mode, allow_local_images=allow_local_images)
    validator.feed(text)
    validator.close()

    placeholders = re.findall(r"\{\{[A-Z0-9_]+\}\}", text)
    if placeholders:
        unique_ph = ", ".join(sorted(set(placeholders)))
        validator.errors.append(f"Unreplaced template placeholder(s) found: {unique_ph}")

    return validator.errors, validator.warnings, validator.tag_count, validator.img_count


def cmd_check(args: argparse.Namespace) -> int:
    path = Path(args.file)
    if not path.is_file():
        print(f"ERROR: File not found: {path}", file=sys.stderr)
        return 2

    text = path.read_text(encoding="utf-8")
    if args.allow_local_images:
        text = extract_body_inner(text)

    errors, warnings, tag_count, img_count = check_html(
        text, mode=args.mode, allow_local_images=args.allow_local_images
    )

    print(f"Checked: {path}")
    print(f"Mode: {args.mode} | Elements: {tag_count} | Images: {img_count}")
    print(f"Errors: {len(errors)} | Warnings: {len(warnings)}")

    if errors:
        print("\nERRORS:")
        for err in errors:
            print(f"  [ERROR] {err}")

    if warnings and not args.quiet_warnings:
        print("\nWARNINGS:")
        for warn in warnings[:40]:
            print(f"  [WARN]  {warn}")
        if len(warnings) > 40:
            print(f"  ... and {len(warnings) - 40} more warning(s)")

    if errors or (args.strict and warnings):
        return 1
    print("\nPASS: Superhive HTML check succeeded.")
    return 0


def cmd_compile(args: argparse.Namespace) -> int:
    in_path = Path(args.input)
    map_path = Path(args.mapping)
    out_path = Path(args.output)

    if not in_path.is_file():
        print(f"ERROR: Input file not found: {in_path}", file=sys.stderr)
        return 2
    if not map_path.is_file():
        print(f"ERROR: Mapping file not found: {map_path}", file=sys.stderr)
        return 2

    raw_html = in_path.read_text(encoding="utf-8")
    inner_html = extract_body_inner(raw_html)
    mapping: Dict[str, str] = json.loads(map_path.read_text(encoding="utf-8"))

    replaced = 0
    unmapped: List[str] = []

    def _replace_src(match: re.Match[str]) -> str:
        nonlocal replaced
        prefix, src_val, suffix = match.group(1), match.group(2), match.group(3)
        if re.match(r"^https?://", src_val, re.IGNORECASE):
            return match.group(0)
        key = src_val.lstrip("./")
        if src_val in mapping:
            replaced += 1
            return f"{prefix}{mapping[src_val]}{suffix}"
        if key in mapping:
            replaced += 1
            return f"{prefix}{mapping[key]}{suffix}"
        basename = Path(key).name
        if basename in mapping:
            replaced += 1
            return f"{prefix}{mapping[basename]}{suffix}"
        unmapped.append(src_val)
        return match.group(0)

    compiled = re.sub(r'(\bsrc=")([^"]+)(")', _replace_src, inner_html)

    if args.strip_loading:
        compiled = re.sub(r'\s+loading="(?:lazy|eager)"', "", compiled, flags=re.IGNORECASE)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(compiled + "\n", encoding="utf-8")

    print(f"Compiled: {in_path} -> {out_path}")
    print(f"Mapped images: {replaced} | Unmapped local images: {len(unmapped)}")
    if unmapped:
        print("Unmapped src values:", ", ".join(sorted(set(unmapped))))

    errors, warnings, tag_count, img_count = check_html(
        compiled, mode=args.mode, allow_local_images=False
    )
    print(f"Validation -> Elements: {tag_count} | Images: {img_count} | Errors: {len(errors)} | Warnings: {len(warnings)}")
    for err in errors:
        print(f"  [ERROR] {err}")

    return 1 if errors or unmapped else 0


def cmd_check_meta(args: argparse.Namespace) -> int:
    errors: List[str] = []

    if not args.tags and not args.social:
        print("ERROR: Provide --tags and/or --social.", file=sys.stderr)
        return 2

    if args.tags:
        t_path = Path(args.tags)
        if not t_path.is_file():
            errors.append(f"Tags file not found: {t_path}")
        else:
            raw = t_path.read_text(encoding="utf-8").strip()
            if "\n" in raw or "\r" in raw:
                errors.append("tags.txt must be a single comma-separated line (no line breaks).")
            tags = [t.strip() for t in raw.split(",") if t.strip()]
            print(f"Tags ({t_path.name}): {len(tags)}/{args.expected_tags}")
            if len(tags) != args.expected_tags:
                errors.append(f"Expected exactly {args.expected_tags} comma-separated tags, found {len(tags)}.")
            hash_tags = [t for t in tags if "#" in t]
            if hash_tags:
                errors.append(f"Tags must not contain '#': {', '.join(hash_tags)}")
            seen = set()
            dupes = []
            for t in tags:
                key = t.lower()
                if key in seen:
                    dupes.append(t)
                seen.add(key)
            if dupes:
                errors.append(f"Duplicate tag(s) found: {', '.join(dupes)}")

    if args.social:
        s_path = Path(args.social)
        if not s_path.is_file():
            errors.append(f"Social excerpt file not found: {s_path}")
        else:
            excerpt = s_path.read_text(encoding="utf-8").strip()
            length = len(excerpt)
            print(f"Social Excerpt ({s_path.name}): {length}/{args.max_social_chars} chars")
            if length == 0:
                errors.append("Social Media Excerpt cannot be empty.")
            elif length > args.max_social_chars:
                errors.append(
                    f"Social Media Excerpt is {length} chars, exceeding the {args.max_social_chars}-char Superhive limit by {length - args.max_social_chars}."
                )
            if "\n" in excerpt or "\r" in excerpt:
                errors.append("Social Media Excerpt should be a single clean line without line breaks.")

    if errors:
        print("\nERRORS:")
        for err in errors:
            print(f"  [ERROR] {err}")
        return 1

    print("\nPASS: Superhive metadata check succeeded.")
    return 0


def _collect_local_images(html_text: str) -> List[str]:
    seen = set()
    ordered: List[str] = []
    for match in re.finditer(r'<img\b[^>]*\bsrc="([^"]+)"', html_text, flags=re.IGNORECASE):
        src = match.group(1).strip()
        if not src or re.match(r"^https?://", src, re.IGNORECASE) or src.startswith("data:"):
            continue
        if src not in seen:
            seen.add(src)
            ordered.append(src)
    return ordered


def cmd_init_mapping(args: argparse.Namespace) -> int:
    in_path = Path(args.input)
    out_path = Path(args.output)
    if not in_path.is_file():
        print(f"ERROR: Input file not found: {in_path}", file=sys.stderr)
        return 2

    local_imgs = _collect_local_images(in_path.read_text(encoding="utf-8"))
    existing: Dict[str, str] = {}
    if out_path.is_file():
        existing = json.loads(out_path.read_text(encoding="utf-8"))

    mapping = {img: existing.get(img, "") for img in local_imgs}
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(mapping, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    filled = sum(1 for v in mapping.values() if v)
    print(f"Wrote mapping skeleton: {out_path} ({len(mapping)} image(s), {filled} already mapped)")
    return 0


def cmd_extract_urls(args: argparse.Namespace) -> int:
    in_path = Path(args.input)
    dump_path = Path(args.pasted_html)
    out_path = Path(args.output)
    for label, p in (("Input HTML", in_path), ("Pasted upload dump", dump_path)):
        if not p.is_file():
            print(f"ERROR: {label} not found: {p}", file=sys.stderr)
            return 2

    local_imgs = _collect_local_images(in_path.read_text(encoding="utf-8"))
    dump_text = dump_path.read_text(encoding="utf-8")

    # Extract Superhive CDN URLs in order (preserving first appearance of each unique URL)
    urls: List[str] = []
    seen = set()
    for u in re.findall(r'https://assets\.superhivemarket\.com/[^\s"\'<>]+', dump_text):
        if u not in seen:
            seen.add(u)
            urls.append(u)
    if not urls:
        for u in re.findall(r'<img\b[^>]*\bsrc="(https?://[^"]+)"', dump_text, flags=re.IGNORECASE):
            if u not in seen:
                seen.add(u)
                urls.append(u)

    print(f"Local images in {in_path.name}: {len(local_imgs)} | Uploaded URLs extracted: {len(urls)}")
    if len(urls) != len(local_imgs):
        print(
            "WARNING: Count mismatch! Upload images in the exact order listed by `init-mapping`, "
            "or review the generated JSON before running `compile`."
        )

    mapping: Dict[str, str] = {}
    for idx, img in enumerate(local_imgs):
        mapping[img] = urls[idx] if idx < len(urls) else ""

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(mapping, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    mapped = sum(1 for v in mapping.values() if v)
    print(f"Wrote {out_path} ({mapped}/{len(local_imgs)} mapped)")
    return 0 if mapped == len(local_imgs) else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Superhive HTML/CSS sanitizer linter and URL compiler.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_check = sub.add_parser("check", help="Validate a Superhive inner HTML file.")
    p_check.add_argument("file", help="Path to HTML file.")
    p_check.add_argument("--mode", choices=("page", "email"), default="page", help="Validation mode.")
    p_check.add_argument(
        "--allow-local-images",
        action="store_true",
        help="Allow relative image paths and full HTML wrapper (for local index.html preview).",
    )
    p_check.add_argument("--strict", action="store_true", help="Treat warnings as failures.")
    p_check.add_argument("--quiet-warnings", action="store_true", help="Suppress warning lines.")
    p_check.set_defaults(func=cmd_check)

    p_compile = sub.add_parser("compile", help="Extract <body> inner HTML, remap image URLs, and validate.")
    p_compile.add_argument("--input", required=True, help="Path to local preview index.html.")
    p_compile.add_argument("--mapping", required=True, help="Path to superhive-image-mapping.json.")
    p_compile.add_argument("--output", required=True, help="Output path for paste-ready inner HTML.")
    p_compile.add_argument("--mode", choices=("page", "email"), default="page", help="Validation mode.")
    p_compile.add_argument(
        "--strip-loading",
        action="store_true",
        help="Strip loading='lazy'/'eager' attributes from <img> tags.",
    )
    p_compile.set_defaults(func=cmd_compile)

    p_meta = sub.add_parser("check-meta", help="Validate 12 comma-separated tags (no #) and 225-char social excerpt.")
    p_meta.add_argument("--tags", help="Path to tags.txt.")
    p_meta.add_argument("--social", help="Path to social-excerpt.txt.")
    p_meta.add_argument("--expected-tags", type=int, default=12, help="Required tag count (default: 12).")
    p_meta.add_argument("--max-social-chars", type=int, default=225, help="Max social excerpt length (default: 225).")
    p_meta.set_defaults(func=cmd_check_meta)

    p_init = sub.add_parser("init-mapping", help="Create superhive-image-mapping.json skeleton from index.html.")
    p_init.add_argument("--input", required=True, help="Path to local index.html.")
    p_init.add_argument("--output", required=True, help="Output path for superhive-image-mapping.json.")
    p_init.set_defaults(func=cmd_init_mapping)

    p_ext = sub.add_parser("extract-urls", help="Extract uploaded Superhive CDN URLs from pasted editor HTML.")
    p_ext.add_argument("--input", required=True, help="Path to local index.html.")
    p_ext.add_argument("--pasted-html", required=True, help="File containing raw HTML copied from Superhive after uploading images.")
    p_ext.add_argument("--output", required=True, help="Output path for superhive-image-mapping.json.")
    p_ext.set_defaults(func=cmd_extract_urls)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
