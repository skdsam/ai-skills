# Superhive 5-Banner Specification (1200×600px)

Every Superhive product listing requires a **minimum of 5 gallery images** in a strict **2:1 aspect ratio** (`1200×600px` minimum, under `5 MB` each). The first image is the **Featured Image** shown across Superhive search cards, category grids, and creator storefronts.

---

## 1. Hard Technical Requirements

| Property | Requirement |
| :--- | :--- |
| **Count** | Exactly **5 banners** by default (`01-*.png` to `05-*.png`) |
| **Dimensions** | Exact **`1200×600px`** (`2:1` ratio — never `1920×1080` / `16:9`) |
| **Format** | Static **PNG** or **JPG** (Banner `#1` **must not** be a GIF) |
| **File Size** | Under **5 MB** hard cap — **auto-compressed to `100–350 KB`** for fast gallery loads |
| **Directory** | `superhive_banners/` with sequential slugs (`01-hero.png`, `02-feature.png`, ...) |

Always auto-compress and verify every banner batch right after generation:
```bash
python scripts/compress_banners.py "path/to/superhive_banners"
python scripts/verify_banners.py "path/to/superhive_banners"
```

### Compression Strategy (Fast Loads Without Visible Quality Loss)
- **UI / Graphic Dark-Studio Banners (`.png`)**: `compress_banners.py` strips metadata, drops redundant opaque alpha channels, and applies max lossless compression (`optimize=True, compress_level=9`). If a banner still exceeds `350 KB`, it applies near-lossless 256-color quantization (`pngquant 82–96` when installed, or Pillow adaptive palette) — keeping crisp edges and typography at ~100–250 KB.
- **Photoreal / Cycles 3D Render Banners**: Pass `--format jpg --quality 88` to save progressive **4:4:4 JPEG** (`subsampling=0`), cutting 1.5–3 MB render PNGs down to ~150–300 KB without color bleed around headline text.
- **Never makes a file larger**: If a banner is already optimal, `compress_banners.py` keeps the original untouched.

---

## 2. SkdSam Dark-Studio Banner Layout System

Modeled on SkdSam's clean editorial dark-studio banners (`Collection Compactor`):

### Canvas & Composition (`1200×600`)
- **Background**: Deep studio obsidian/navy (`#0b0e14` to `#101622`) with a subtle dot-grid texture and a soft radial accent glow tucked behind the right-side focal visual.
- **Safe Margins**: `60px` outer margin on all four edges so nothing clips in Superhive carousels or rounded card thumbnails.
- **Asymmetric 44% / 56% Split**:
  - **Left Column (~44%, Copy Zone)**:
    1. **Top Eyebrow**: Small geometric mark + uppercase product name in that banner's accent color (`13–15px` bold, wide tracking `2px`).
    2. **Display Headline**: **2–4 words max**, broken across 2 short lines, high-weight sans-serif (`64–76px`, tight line-height `0.98–1.05`, pure white `#ffffff`). Must remain legible when scaled down to a `320px`-wide Superhive marketplace card!
    3. **Supporting Copy**: 2–3 short lines (`20–24px`, soft cool gray `#b8c4d6`) explaining the concrete artist benefit.
    4. **Bottom-Left Counter**: `01 / 05   BLENDER ADD-ON` (number in banner accent, category label in muted cool gray).
  - **Right Column (~56%, Visual Showcase Frame)**:
    - A single crisp focal visual: either a stylized Blender UI/Outliner/N-Panel mockup, a high-craft Cycles/EEVEE hero render, or a clean before/after split inside a rounded dark frame (`border-radius:16px`, subtle `1px solid #2b3546` rim, soft drop shadow).
    - Avoid cluttering the right side with tiny unreadable UI text — enlarge or simplify Blender widgets so the key state change reads instantly at thumbnail size.

---

## 3. Recommended 5-Banner Storyboard & Accent Progression

Vary the accent color subtly across the 5 banners while keeping the exact grid, typography, and canvas identical so the gallery feels cohesive and intentional:

| Slot | Role | Accent Suggestion | Content Focus |
| :--- | :--- | :--- | :--- |
| **`01`** | **Featured / Hero Promise** | Warm Amber `#ff9c48` | Core product identity + unmistakable flagship before/after or primary action |
| **`02`** | **Signature Workflow #1** | Electric Blue `#5ca8ff` | Most-requested daily workflow (e.g., Solo, Preset Browser, One-Click Setup) |
| **`03`** | **Signature Workflow #2** | Mint Teal `#5de0c0` | Smart automation, procedural control, or grouping/filtering power |
| **`04`** | **Signature Workflow #3** | Soft Violet `#b599ff` | Safety, non-destructive snapshots, presets, or render/performance tooling |
| **`05`** | **Power Polish / Ecosystem** | Warm Gold `#f5b841` | Batch tools, shortcuts, Outliner/N-Panel ergonomics, or full Blender 3.6–5.2 compatibility |

---

## 4. Production Options (Pick Best Fit for Product)

- **UI / Workflow Add-ons**: Render pixel-exact `1200×600` banners via HTML/CSS + headless Chrome screenshot (`--window-size=1200,600`) so typography, Blender-style UI frames, icons, and alignment are razor-sharp.
- **Visual / Shader / Environment / Lighting Add-ons**: Render high-craft Cycles/EEVEE beauty shots in Blender at `1200×600` (or `2400×1200` downsampled), then composite the left editorial title column or clean split-overlay using HTML/CSS + headless browser or Pillow/ImageMagick.
- **Thumbnail Check**: Always inspect Banner `01` scaled down to ~320px wide before finalizing — if the headline or focal visual is muddy at card size, increase contrast and simplify the right-hand visual.
