# Superhive Marketplace Product Page Skill (`superhive-product-page`)

A shared AI agent skill for **Antigravity** and **Codex** that builds high-converting, sanitizer-safe **Superhive** (formerly Blender Market) product pages, real in-Blender animated `.webp` add-on demos, 5 exact `1200×600px` gallery banners, 12 comma-separated tags (without `#`), a 225-character max Social Media Excerpt, Q&A inner HTML, brief documentation inner HTML, and customer email campaigns for [SkdSam's Superhive storefront](https://superhivemarket.com/creators/skdsam).

## What's Inside

- **[SKILL.md](SKILL.md)** — Complete agent workflow, companion UI/UX skill pairing (`ui-ux-pro-max`, `frontend-design`, `no-ai-design-slop`, `better-ui`, `ui-visual-validator`), SkdSam Dark-Studio design tokens, and Superhive rules.
- **[references/superhive-html-spec.md](references/superhive-html-spec.md)** — Exact Superhive HTML tag & attribute whitelist, why `!important` is required on spacing, responsive wrapping Flexbox patterns without `@media` or `gap`, and YouTube embed rules.
- **[references/component-library.html](references/component-library.html)** — Battle-tested inline-CSS components (Hero + pills, 2:1 Asymmetric Feature Splits, 2-Up Media Cards, Top-Accent Comparison Cards, Pure-CSS Outliner/Metric Callout Widgets, and 3-Step Getting Started strip).
- **[references/media-capture-webp.md](references/media-capture-webp.md)** — WebP-first media defaults, real in-Blender add-on demo capture choreography (before → action → after), and `ffmpeg`/Pillow animated `.webp` encoding recipes (`1200×700`, ~120–300 KB).
- **[references/banner-guidelines.md](references/banner-guidelines.md)** — 5-banner (`1200×600px`) storyboard, typography hierarchy, thumbnail legibility rules, and color progression.
- **[references/banners-example.json](references/banners-example.json)** & **[references/demo-shots-example.json](references/demo-shots-example.json)** — Ready-to-adapt JSON configs for automated 5-banner rendering and in-Blender `.webp` demo capture.
- **[references/faq-template.html](references/faq-template.html)** — Sanitizer-safe Q&A / FAQ tab inner HTML template (inline Flexbox cards, no stripped `<details>`/`<summary>`).
- **[references/docs-template.html](references/docs-template.html)** — Sanitizer-safe Brief Documentation tab inner HTML template (3-step setup, tools reference table, preferences & support).
- **[references/email-campaign-template.html](references/email-campaign-template.html)** — 660px table-based inline-styled email template for Superhive *Emailing Customers*.
- **[references/publish-sheet-template.md](references/publish-sheet-template.md)** & **[references/skdsam-catalog.json](references/skdsam-catalog.json)** — One-stop Superhive Creator Dashboard copy sheet and cross-promo storefront catalog.
- **[scripts/capture_blender_demos.py](scripts/capture_blender_demos.py)** — Automated Blender modal-timer capture & `ffmpeg`/Pillow animated `.webp` encoder (`1200×700`).
- **[scripts/render_banners.py](scripts/render_banners.py)** — Automated 5-banner (`1200×600`) HTML/CSS renderer (Playwright / headless Chrome) that chains into compression + verification.
- **[scripts/preview_qa.py](scripts/preview_qa.py)** — Headless Desktop (`1240px`) + Mobile (`390px`) overflow, broken-image, and full-page screenshot QA runner.
- **[scripts/validate_superhive_html.py](scripts/validate_superhive_html.py)** — Zero-dependency Python linter, `check-meta` (12 tags + 225-char social excerpt), `init-mapping`, `extract-urls`, and `compile`.
- **[scripts/compress_banners.py](scripts/compress_banners.py)** — Post-generation banner optimizer (lossless PNG stripping + smart quantization, or crisp 4:4:4 progressive JPG for heavy 3D renders) so galleries load fast without visible quality loss.
- **[scripts/verify_banners.py](scripts/verify_banners.py)** — Zero-dependency Python verifier for exact `1200×600px`, `< 5 MB`, recommended `< 450 KB` speed check, and static PNG/JPG for featured image `#1`.

## Quick CLI Usage

### 1. Auto-capture real Blender add-on animated `.webp` demos
```bash
python scripts/capture_blender_demos.py init-manifest --output superhive/demo_shots.json
python scripts/capture_blender_demos.py capture --manifest superhive/demo_shots.json --output-dir superhive
# Or convert an existing recording/GIF/frame folder:
python scripts/capture_blender_demos.py encode --input demo.mp4 --output superhive/hero-demo.webp
```

### 2. Render, auto-compress & verify all 5 gallery banners (`1200×600px`)
```bash
python scripts/render_banners.py init-config --output superhive/banners.json
python scripts/render_banners.py render --config superhive/banners.json --output-dir superhive_banners
```

### 3. Validate HTML, 12 tags (no `#`), 225-char Social Excerpt & Desktop/Mobile QA
```bash
python scripts/validate_superhive_html.py check superhive/index.html --allow-local-images
python scripts/validate_superhive_html.py check superhive/faq-superhive-inner.html
python scripts/validate_superhive_html.py check superhive/docs-superhive-inner.html
python scripts/validate_superhive_html.py check-meta --tags superhive/tags.txt --social superhive/social-excerpt.txt
python scripts/preview_qa.py superhive/index.html superhive/faq-superhive-inner.html superhive/docs-superhive-inner.html --out-dir superhive/_qa
```

### 4. Auto-extract Superhive CDN URLs & compile paste-ready inner HTML
```bash
python scripts/validate_superhive_html.py init-mapping --input superhive/index.html --output superhive/superhive-image-mapping.json
python scripts/validate_superhive_html.py extract-urls --input superhive/index.html --pasted-html superhive/superhive-upload-dump.html --output superhive/superhive-image-mapping.json
python scripts/validate_superhive_html.py compile --input superhive/index.html --mapping superhive/superhive-image-mapping.json --output superhive/my-addon-superhive-inner.html --strip-loading
python scripts/validate_superhive_html.py check superhive/email-campaign-inner.html --mode email
```

## Installing for Codex & Antigravity

Clone this repo or install it into your shared skills folder (e.g., `~/.agents/skills/superhive-product-page` or your `ai-skills` canonical `skills/` directory) so both Codex and Antigravity can load `SKILL.md`.
