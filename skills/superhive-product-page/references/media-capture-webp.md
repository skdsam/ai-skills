# Capturing Real Add-on Demos & WebP-First Media Guide

Superhive supports **`.webp` (both still and animated)** and **`.gif`** inside product page descriptions and customer emails. Always default to **`.webp`** for product page visuals and animated feature demos: animated WebP delivers full 24-bit color (no 256-color GIF dithering) at **5×–15× smaller file sizes** — for example, a 70–120 frame `1200×700` Blender UI + viewport demo typically weighs only **120–260 KB** in animated `.webp` vs. 2–5 MB as a `.gif`.

---

## 1. Format Defaults by Placement

| Placement | Default Format | Dimensions | Size Target | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Product Description Motion Demos** | **Animated `.webp`** *(default)* | `1200×700` (or `1200×675`) | **120–300 KB** (`< 500 KB` max) | Captures real add-on behavior; `.gif` only as fallback |
| **Product Description Stills** | **Still `.webp`** *(default)* | `1200px` wide | **40–180 KB** | Crisp UI/render shots with minimal page payload |
| **Gallery Banner `#1` (Featured)** | **Static `.png` / `.jpg`** *(auto-compressed)* | Exact `1200×600` | **100–350 KB** (`< 5 MB` hard cap) | **Must be static PNG/JPG** — Superhive forbids animated GIFs as the featured image; run `scripts/compress_banners.py` |
| **Gallery Banners `#2–#5`** | **Static `.png` / `.jpg`** *(auto-compressed)* | Exact `1200×600` | **100–350 KB** (`< 5 MB` hard cap) | Keep consistent `2:1` dark-studio visual system; run `scripts/compress_banners.py` |
| **Email Campaign Feature Clips** | **Animated or Still `.webp`** (reused CDN URL) | `612px` display (`1200px` source) | `< 300 KB` | Reuse the already-uploaded `assets.superhivemarket.com/cache/*.webp` URLs |

---

## 2. How to Capture Real Add-on Demos That Convert

Buyers on Superhive decide in seconds whether an add-on genuinely works inside Blender. **Always capture real add-on operation** rather than faking screenshots:

### Demo Scene & Blender UI Setup
1. **Use one memorable, uncluttered hero scene** across the whole page (e.g., a small stylized cabin + terrain + trees, or a clear architectural room) so buyers immediately see what changed without re-learning a new scene every card.
2. **Show cause and effect in the same frame**: Keep the relevant Blender UI (3D Viewport **N-Panel** add-on tab, **Outliner**, **Pie Menu**, or **Shader/Geometry Nodes**) clearly visible right next to the **3D Viewport** at `1200×700` framing.
3. **Make UI legible**: Set Blender `Interface → Resolution Scale` around `1.1–1.25` and hide irrelevant sidebars/headers so buttons and labels remain readable inside 2-up cards on Superhive.
4. **Choreograph a crisp 3-beat loop (4–8 seconds)**:
   - **Beat 1 — Hold "Before" (~0.8s)**: Let the viewer orient on the starting state.
   - **Beat 2 — Perform the Action (~1.5–3s)**: Hover/click the real add-on button, toggle, slider, or shortcut so the viewport visibly updates (plus optional restore/reverse if demonstrating a toggle).
   - **Beat 3 — Hold "After" (~1.5s)**: Pause clearly on the result before looping so buyers never feel rushed.
5. **One feature per clip**: Keep each animated `.webp` focused on a single clear workflow (`solo-collection.webp`, `ghost-wireframe.webp`, `pie-menu.webp`) with a descriptive slug matching its feature heading.

---

## 3. Encoding Recipes (GIF / MP4 / Frame Sequence → Animated WebP)

### From Screen Recording (`demo.mp4` / `demo.mkv` / `demo.mov`) via `ffmpeg`
```bash
ffmpeg -y -i demo.mp4 \
  -vf "fps=12,scale=1200:700:force_original_aspect_ratio=decrease,pad=1200:700:(ow-iw)/2:(oh-ih)/2:color=#1d1d1d" \
  -c:v libwebp_anim -lossless 0 -compression_level 6 -q:v 75 -loop 0 -preset default -an -vsync 0 \
  output-demo.webp
```

### From an Existing `.gif` to Animated `.webp` (Typical 5×–15× Size Drop)
```bash
ffmpeg -y -i capture.gif \
  -c:v libwebp_anim -lossless 0 -compression_level 6 -q:v 78 -loop 0 -an -vsync 0 \
  output-demo.webp
```

### From Blender Frame Sequence (`frames/frame_0001.png` ...) to Animated `.webp`
```bash
ffmpeg -y -framerate 12 -i frames/frame_%04d.png \
  -vf "scale=1200:700:force_original_aspect_ratio=decrease" \
  -c:v libwebp_anim -lossless 0 -compression_level 6 -q:v 75 -loop 0 -an -vsync 0 \
  output-demo.webp
```

### Still Image (`shot.png`) → Compact Still `.webp`
```bash
ffmpeg -y -i shot.png -vf "scale=1200:-2" -c:v libwebp -q:v 82 -compression_level 6 shot.webp
```

### Python / Pillow Fallback (If `ffmpeg` Is Unavailable)
```python
from pathlib import Path
from PIL import Image

frames = [Image.open(p).convert("RGBA") for p in sorted(Path("frames").glob("*.png"))]
frames[0].save(
    "output-demo.webp",
    save_all=True,
    append_images=frames[1:],
    duration=85,      # ~12 fps (milliseconds per frame)
    loop=0,           # infinite loop
    quality=75,
    method=6,         # best compression
)
```

---

## 4. Size & Quality Tuning Checklist

- **Too large (`> 400 KB`)?** Lower FPS from `15` → `10–12`, trim idle frames, or drop `-q:v` from `75` → `65–70`.
- **UI text looks soft?** Increase `-q:v` to `80–82` or enable `-preset picture` / `-preset text` (for crisp Blender panel text).
- **Consistent dimensions**: Keep every showcase card in a 2-up row at identical dimensions (e.g., `1200×700`) so sibling cards align cleanly without vertical jitter.
- **Upload & Remap**: Upload all `.webp` clips in Superhive's editor, record their returned `https://assets.superhivemarket.com/cache/<hash>.webp` URLs in `superhive/superhive-image-mapping.json`, and run `scripts/validate_superhive_html.py compile`.
