---
name: superhive-product-page
description: Create high-converting, sanitizer-safe Superhive (formerly Blender Market) product pages, real in-Blender animated WebP add-on demos, 5 exact 1200x600px gallery banners, 12 marketplace tags (no #), 225-char social media excerpt, Q&A inner HTML, brief documentation inner HTML, and customer email campaigns for SkdSam Blender add-ons and assets. Works in both Antigravity and Codex.
---

# Superhive Marketplace Product Page (`superhive-product-page`)

Build eye-catching, conversion-focused **Superhive** (`superhivemarket.com`, creator storefront `https://superhivemarket.com/creators/skdsam`) product packages that survive Superhive's strict HTML/CSS sanitizer without broken spacing, stripped tags, or generic AI-template visuals.

---

## 1. Mandatory Companion UI/UX Skills

Superhive's code editor strips `<style>`, `<script>`, and `<svg>`, which makes visual discipline **more** important, not less. Before designing the page layout, banners, or copy, load and apply these companion skills from your shared skill library (if available in the current environment):

| Companion Skill | Role in Superhive Production |
| :--- | :--- |
| **`ui-ux-pro-max`** | Visual hierarchy, dark-surface elevation/contrast, section rhythm, and accent palette harmony |
| **`frontend-design`** | Editorial composition, intentional typography scale, and focal media framing |
| **`no-ai-design-slop`** *(or `audit-ai-design-slop`)* | Prevents generic AI clichés (repetitive 3-column emoji cards, purple-glow SaaS filler, buzzword fluff) |
| **`better-ui`** *(or `better-interface`)* | Scannable artist-first copy (benefit before mechanics), tight captions, uncluttered card density |
| **`ui-visual-validator`** *(or browser preview QA)* | Visual inspection of `index.html` at desktop (~1200px) and mobile (~390px) widths before publishing |

### Constraint Translation Rule (Critical)
Companion UI/UX skills often recommend Tailwind classes, `<style>` blocks, CSS Grid, `gap`, CSS variables (`var(--*)`), hover transitions, or inline `<svg>` icons. **Translate their design principles (hierarchy, contrast, whitespace, pacing, anti-slop discipline) strictly into Superhive-safe inline HTML/CSS** documented in [references/superhive-html-spec.md](references/superhive-html-spec.md).

---

## 2. Deliverables Per Product

Every full Superhive release package produces these artifacts inside the product's `superhive/` and `superhive_banners/` folders:

1. **5 Gallery Banners (`superhive_banners/01-*.png` or `.jpg` through `05-*`)**
   - Exact **`1200×600px`** (`2:1` aspect ratio), static **PNG or JPG** (Superhive gallery standard; Banner `#1` must never be GIF/animated).
   - **Auto-compressed after creation** via `scripts/compress_banners.py` so every banner stays crisp while loading fast (target **`100–350 KB`**, hard cap `< 5 MB`).
   - Follow [references/banner-guidelines.md](references/banner-guidelines.md).
2. **Real Add-on Feature Captures as Animated WebP (`superhive/*.webp`)**
   - **Default media format**: Always default to **`.webp`** for both **animated feature demos** (animated WebP instead of heavy `.gif`) and **still screenshots** inside the product page description to keep page load fast and crisp.
   - Capture **real in-Blender footage** showing how the add-on actually works (N-Panel / Outliner interaction + live 3D Viewport result: before → action → after) rather than relying only on static mockups.
   - Target **`1200×700px`** (or `1200×675px`), looping seamlessly, typically **`120–300 KB`** per animated `.webp` (keep under `500 KB` when possible). Fall back to `.gif` only when an external tool strictly requires it.
   - Follow [references/media-capture-webp.md](references/media-capture-webp.md) for capture choreography and `ffmpeg`/Python WebP encoding recipes.
3. **Local Preview Page (`superhive/index.html`)**
   - Full HTML wrapper (`<!doctype html>...<body>`) referencing local relative `.webp` media so you can inspect desktop and mobile layouts locally in a browser.
4. **Paste-Ready Product Page (`superhive/<slug>-superhive-inner.html`)**
   - Inner HTML fragment only (no `<!doctype>`, `<html>`, `<head>`, or `<body>`).
   - All `<img>` `src` values remapped to uploaded Superhive CDN URLs (`https://assets.superhivemarket.com/cache/...webp`) via `superhive/superhive-image-mapping.json`.
   - Zero sanitizer violations (verified by `scripts/validate_superhive_html.py`).
5. **12 Marketplace Tags (`superhive/tags.txt`)**
   - Single-line, comma-separated list of **exactly 12 tags**, **without `#` symbols**, directly reflecting the add-on's real features, Blender category, and artist workflow (e.g., `Blender, collection management, scene organization, ...`).
   - Verified with `scripts/validate_superhive_html.py check-meta --tags superhive/tags.txt`.
6. **Social Media Excerpt (`superhive/social-excerpt.txt`)**
   - Single concise blurb strictly **225 characters or fewer** (Superhive's exact Social Media Excerpt limit).
   - Must hook the reader with the core workflow payoff + Blender version/category without `#` hashtag clutter.
   - Verified with `scripts/validate_superhive_html.py check-meta --social superhive/social-excerpt.txt`.
7. **Q&A / FAQ Inner HTML (`superhive/faq-superhive-inner.html`)**
   - Paste-ready inner HTML for Superhive's **FAQ** tab modeled on [references/faq-template.html](references/faq-template.html) (uses Superhive-safe inline CSS cards; never `<details>`/`<summary>`).
   - Covers real pre-purchase buyer questions: Blender compatibility (3.6–5.2 unified ZIP), install steps, non-destructive safety, core workflow edge cases, render engine/performance notes, and updates/support by SkdSam.
8. **Brief Documentation Inner HTML (`superhive/docs-superhive-inner.html`)**
   - Paste-ready inner HTML for Superhive's **Documentation** tab modeled on [references/docs-template.html](references/docs-template.html).
   - Concise quick-start guide grounded 1:1 in the actual add-on: 3-step install, where to find the UI panel/menus, main tools reference table, preferences/shortcuts note, and troubleshooting/support.
9. **Customer Email Campaign (`superhive/email-campaign-inner.html`, `superhive/email-preview.html`, `superhive/email-subject.txt`)**
   - Table-based, `660px` max-width inline-styled email matching [references/email-campaign-template.html](references/email-campaign-template.html), reusing your uploaded `.webp` feature demos and ready to paste into Superhive's *Emailing Customers* code view.
10. **Superhive Creator Dashboard Publish Sheet (`superhive/publish-sheet.md`)**
    - Single copy-pasteable launch sheet modeled on [references/publish-sheet-template.md](references/publish-sheet-template.md) containing Product Name, Subtitle, Category/Subcategory, Tested Blender Versions, Render Engines, 12 Tags, 225-char Social Excerpt, Banner Upload Order, Code-View Tab Paths, and Release Changelog.
11. **Optional "More by SkdSam" Cross-Promo Strip**
    - Lightweight sanitizer-safe footer strip (in [references/component-library.html](references/component-library.html), backed by [references/skdsam-catalog.json](references/skdsam-catalog.json)) linking buyers to `https://superhivemarket.com/creators/skdsam` and complementary SkdSam add-ons.

---

## 3. Non-Negotiable Superhive Editor Rules

Full whitelist and pitfalls live in [references/superhive-html-spec.md](references/superhive-html-spec.md). Memorize these hard rules:

1. **Inline `style="..."` only** — Never output `<style>`, `<link>`, `<script>`, or external CSS/JS.
2. **Use `!important` on `margin`, `padding`, and `box-sizing`** — Superhive's storefront CSS resets paragraphs, headings, images, and divs; omitting `!important` collapses spacing.
3. **Stick to accepted tags** — Build layout exclusively with `div`, `span`, `h1`–`h6`, `p`, `strong`, `em`, `br`, `hr`, `ul`/`ol`/`li`, `table`/`tr`/`td`/`th`, `a`, `img`, `video`/`source`, `iframe`. Never use `<section>`, `<article>`, `<header>`, `<footer>`, `<figure>`, `<svg>`, `<button>`, or `<details>`.
4. **No `gap`, no `display:grid`, no CSS variables (`var(--*)`), no `@media`** — Use intrinsic wrapping Flexbox with negative-margin gutters:
   - Row: `display:flex;flex-wrap:wrap;margin:-9px !important;`
   - 2-up equal columns: `flex:1 1 318px;margin:9px !important;min-width:0;box-sizing:border-box !important;`
   - 2:1 editorial split: `flex:2 1 420px;margin:9px !important;min-width:0;box-sizing:border-box !important;` paired with `flex:1 1 238px;margin:9px !important;min-width:0;box-sizing:border-box !important;`
5. **No `<svg>` icons** — Use crisp HTML entities (`&#9632;`, `&#10003;`, `&rarr;`, `&nbsp;`), pure-CSS accent bars (`border-left:3px solid ...`, `border-top:3px solid ...`), or rendered raster `.webp`/`.png` graphics.
6. **Solid hex colors + safe gradients** — Use hex colors (`#0c1320`, `#ffa75b`) and `radial-gradient(...)` / `linear-gradient(...)` with hex/`transparent` stops. Avoid `oklch()`, `color-mix()`, or `var()`.
7. **Always lock image styling** — Every `<img>` uses `alt="..."`, explicit `width` and `height`, and `style="display:block;width:100%;height:auto;border:0;margin:0 !important;background:#363636;"`.

---

## 4. Visual Direction: SkdSam Dark-Studio Default

Unless the user explicitly requests a light theme or custom aesthetic (e.g., an airy archviz or watercolor asset pack), default to the **SkdSam Dark-Studio** design system:

- **Outer container**: `max-width:1200px;margin:0 auto !important;background:#0c1320;color:#edf3ff;font-family:Arial,Helvetica,sans-serif;overflow-wrap:anywhere;text-align:left;`
- **Typography scale**:
  - Eyebrow / Chapter tag: `font:bold 12px/1.5 Arial,sans-serif;text-transform:uppercase;letter-spacing:1.6px;`
  - Hero Title (`h2`): `font:bold 42px/1.04 Arial,sans-serif;letter-spacing:-1.6px;color:#fff;`
  - Chapter Heading (`h2`): `font:bold 33px/1.14 Arial,sans-serif;letter-spacing:-1px;color:#fff;`
  - Feature Heading (`h3`): `font:bold 22px/1.18 Arial,sans-serif;letter-spacing:-0.45px;color:#fff;`
  - Body copy (`p`): `font:16px/1.6 Arial,sans-serif;color:#c9d4e2;`
- **Chapter Color Rhythm**: Assign each numbered feature chapter (`01 / Focus`, `02 / Visibility`, etc.) its own subtle dark-tinted band background (e.g., slate `#101722`, deep teal `#0d2328`, deep navy `#101d32`, plum `#231a2a`, indigo `#17182c`, warm espresso `#241f1c`, crimson-slate `#2a1b1d`) paired with a high-contrast pastel/warm accent color (`#ffa75b`, `#6edfc8`, `#81caff`, `#efabda`, `#c7b4ff`, `#ffbd72`, `#ffad85`). This creates instant visual progression down long product pages without visual noise.
- **Anti-Slop Editorial Variety**: Never repeat the same 2-column card grid back-to-back across an entire page. Mix modules from [references/component-library.html](references/component-library.html):
  - Full-width Hero with radial glow, feature pills, and primary showcase media
  - 2:1 Asymmetric Feature Split (alternate media left vs. media right)
  - 2-Up Clean Media + Caption Grid
  - 2-Up Top-Accent Comparison Cards (copy above framed media)
  - 2-Up Framed Cards (media above padded copy)
  - Pure-CSS Mini Visual Callouts (mini Outliner hierarchy list, triangle/performance bar meters, shortcut badges)
  - 3-Step "Getting Started" strip + compatibility/install note + optional "More by SkdSam" strip

### Product Archetype Adaptation
Choose the layout & capture emphasis based on what the add-on does:

| Archetype | Capture Emphasis (`capture_blender_demos.py`) | Page & Banner Focus |
| :--- | :--- | :--- |
| **Workflow / UI / Organization Add-on** *(e.g., Collection Compactor, Node tools, Camera helpers)* | Discrete `steps` (`Before → Real Operator Click → After → Restore`) showing Blender N-Panel/Outliner + 3D Viewport together | Pure-CSS Outliner/metric widgets, shortcut & panel maps, crisp Blender UI frames on banners |
| **Visual / Shader / Lighting / Weather / Procedural Generator** *(e.g., Glass/Marble materials, Weather FX, Rooms/Mazes)* | Continuous `sweep` (`per_frame_code` driving `t` from `0.0 → 1.0`) for live slider/lighting/weather/orbit demos + Cycles/EEVEE beauty stills | Full-width hero render, render-engine badges (`Cycles`, `EEVEE`), preset lookbook 2-up grids, Cycles beauty renders inside right-side banner frames (`--format jpg --quality 88`) |

---

## 5. Grounding & Copywriting Rules

1. **Audit real product source first**: For Blender add-ons, read `blender_manifest.toml`, `__init__.py`, `ui_panels.py`, `operators.py`, and `properties.py` (or the actual asset catalog/README) before writing a single word.
2. **Zero invented features**: Every Blender version range (e.g., `Blender 3.6 LTS – 5.2`), panel name, shortcut, operator label, and packaging claim (`One installable ZIP`, `SkdSam`) must match the actual release.
3. **Artist-first copy**:
   - Lead with the **workflow outcome** (*"Keep the part you're editing in view"*, *"See where the triangles are"*), not raw API jargon.
   - Keep feature blurbs to **2 short sentences** (15–32 words) so readers scan effortlessly between visuals.
   - Caption every showcase image with what to look at (*"Watch the trees. With only Viewport checked, all 36 tree objects disappear..."*).
   - Use concrete scene numbers or before/after specifics whenever available.

---

## 6. Autopilot Step-by-Step Execution Workflow

1. **Audit Product & Pick Archetype**:
   - Inspect `blender_manifest.toml`, `__init__.py`, `ui_panels.py`, `operators.py`, and `properties.py` (or asset catalog) for exact version, Blender compatibility, UI location, and top workflows.
   - Select the **Workflow/UI** or **Visual/Shader/Generator** archetype above and list every feature shot.
2. **Auto-Capture Real In-Blender Animated `.webp` Demos**:
   - Scaffold or write `superhive/demo_shots.json` modeled on [references/demo-shots-example.json](references/demo-shots-example.json) (use discrete `steps` for toggles/operators or `sweep` for smooth parameter/lighting/orbit animations).
   - Run the automated Blender capture & WebP encoder (or `encode` on existing recordings/render sequences):
     ```bash
     python scripts/capture_blender_demos.py capture \
       --manifest "superhive/demo_shots.json" \
       --output-dir "superhive"
     ```
   - Verify each generated animated `.webp` is `1200×700`, loops cleanly, and targets `120–300 KB` (`< 500 KB`). See [references/media-capture-webp.md](references/media-capture-webp.md) for framing/encoding tips.
3. **Load Companion UI/UX Skills**:
   - Apply `ui-ux-pro-max`, `frontend-design`, `no-ai-design-slop`, and `better-ui` for layout rhythm, palette selection, and concise artist-first copy.
4. **Render, Auto-Compress & Verify the 5 Banners (`1200×600px`)**:
   - Write `superhive/banners.json` modeled on [references/banners-example.json](references/banners-example.json) (supporting either right-side real Blender screenshots/renders via `"image"` or stylized Blender UI cards via `"rows"`).
   - Render, auto-compress, and verify all 5 banners in one command:
     ```bash
     python scripts/render_banners.py render \
       --config "superhive/banners.json" \
       --output-dir "superhive_banners"
     # For heavy photoreal/Cycles 3D render banners, add: --format jpg --quality 88
     ```
5. **Build Local Preview, Q&A, Brief Docs, Email & Publish Sheet**:
   - Assemble `superhive/index.html` from [references/component-library.html](references/component-library.html) referencing local `.webp` filenames (include Compatibility/Getting Started and optional "More by SkdSam" strip from [references/skdsam-catalog.json](references/skdsam-catalog.json)).
   - Generate `superhive/faq-superhive-inner.html` ([references/faq-template.html](references/faq-template.html)), `superhive/docs-superhive-inner.html` ([references/docs-template.html](references/docs-template.html)), `superhive/email-subject.txt`, `superhive/email-preview.html`, `superhive/email-campaign-inner.html` ([references/email-campaign-template.html](references/email-campaign-template.html)), `superhive/tags.txt` (exact 12, no `#`), `superhive/social-excerpt.txt` (`<= 225` chars), and `superhive/publish-sheet.md` ([references/publish-sheet-template.md](references/publish-sheet-template.md)).
6. **Automated Desktop + Mobile Visual QA & Metadata Validation**:
   - Check HTML sanitization + metadata limits:
     ```bash
     python scripts/validate_superhive_html.py check "superhive/index.html" --allow-local-images
     python scripts/validate_superhive_html.py check "superhive/faq-superhive-inner.html"
     python scripts/validate_superhive_html.py check "superhive/docs-superhive-inner.html"
     python scripts/validate_superhive_html.py check-meta \
       --tags "superhive/tags.txt" \
       --social "superhive/social-excerpt.txt"
     ```
   - Run headless Desktop (`1240px`) + Mobile (`390px`) overflow/image QA and inspect the generated screenshots with `ui-visual-validator`:
     ```bash
     python scripts/preview_qa.py \
       "superhive/index.html" \
       "superhive/faq-superhive-inner.html" \
       "superhive/docs-superhive-inner.html" \
       "superhive/email-preview.html" \
       --out-dir "superhive/_qa"
     ```
7. **Map Uploaded Superhive CDN URLs & Compile Paste-Ready Inner HTML**:
   - Scaffold the exact upload order list:
     ```bash
     python scripts/validate_superhive_html.py init-mapping \
       --input "superhive/index.html" \
       --output "superhive/superhive-image-mapping.json"
     ```
   - After dragging & dropping the `.webp` files in order into Superhive's editor and saving the raw Code View HTML to `superhive/superhive-upload-dump.html`, auto-extract all CDN URLs and compile:
     ```bash
     python scripts/validate_superhive_html.py extract-urls \
       --input "superhive/index.html" \
       --pasted-html "superhive/superhive-upload-dump.html" \
       --output "superhive/superhive-image-mapping.json"

     python scripts/validate_superhive_html.py compile \
       --input "superhive/index.html" \
       --mapping "superhive/superhive-image-mapping.json" \
       --output "superhive/<slug>-superhive-inner.html" \
       --strip-loading

     python scripts/validate_superhive_html.py check "superhive/email-campaign-inner.html" --mode email
     ```
