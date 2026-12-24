# Superhive (Blender Market) HTML & CSS Specification

Superhive's product description, documentation, FAQ, and customer email editors include a **code view** backed by a strict HTML sanitizer. Any tag or attribute outside the platform whitelist is stripped on save, and Superhive's storefront stylesheet aggressively resets margins, paddings, and image rules.

---

## 1. Official Accepted HTML Tags

Use **only** tags from this whitelist:

| Category | Allowed Tags |
| :--- | :--- |
| **Layout & Containers** | `div`, `span`, `br`, `hr` |
| **Headings & Text** | `h1`, `h2`, `h3`, `h4`, `h5`, `h6`, `p`, `blockquote`, `address`, `pre` |
| **Inline Emphasis & Code** | `strong`, `b`, `em`, `i`, `s`, `strike`, `small`, `big`, `sub`, `sup`, `code`, `kbd`, `samp`, `var`, `tt`, `cite`, `dfn`, `abbr`, `acronym`, `ins`, `del`, `font` |
| **Lists** | `ul`, `ol`, `li`, `dl`, `dt`, `dd` |
| **Tables** | `table`, `thead`, `tbody`, `tfoot`, `tr`, `th`, `td`, `caption`, `colgroup` |
| **Links & Media** | `a`, `img`, `video`, `source`, `iframe` |

### Forbidden / Stripped Tags (Never Output)
- **Code & Styles**: `<script>`, `<style>`, `<link>`, `<meta>`, `<noscript>`
- **Vector & Canvas**: `<svg>`, `<path>`, `<circle>`, `<rect>`, `<polygon>`, `<use>`, `<canvas>`
- **HTML5 Landmarks & Interactive**: `<section>`, `<article>`, `<header>`, `<footer>`, `<nav>`, `<main>`, `<aside>`, `<figure>`, `<figcaption>`, `<picture>`, `<details>`, `<summary>`, `<button>`, `<input>`, `<form>`, `<select>`, `<label>`
- **Document Wrappers** *(omit from paste-ready `*-superhive-inner.html`)*: `<!doctype>`, `<html>`, `<head>`, `<body>`

---

## 2. Official Accepted HTML Attributes

`abbr`, `align`, `allowfullscreen`, `alt`, `autoplay`, `cite`, `class`, `color`, `colspan`, `contenteditable`, `controls`, `datetime`, `draggable`, `frameborder`, `height`, `href`, `loop`, `muted`, `name`, `poster`, `scope`, `src`, `style`, `target`, `title`, `type`, `width`, `xml:lang`

### Attribute Pitfalls
- **`id` is not on the official list**: Never depend on `#anchor` in-page jump links or CSS `#id` selectors.
- **`data-*` and `on*` are stripped**: Never rely on JavaScript handlers or custom data attributes.
- **`loading="lazy"` / `loading="eager"`**: Not on the published whitelist — harmless if stripped by Superhive, so safe as a progressive hint in local previews, but never rely on it for layout.
- **Email-only attributes**: In customer emails (`email-campaign-inner.html`), table attributes (`cellpadding`, `cellspacing`, `border`, `bgcolor`, `role="presentation"`) are standard for email clients (Outlook/Gmail/Apple Mail), though you should always mirror `bgcolor` with inline `background-color:...` in case the sanitizer strips legacy table attributes.

---

## 3. Battle-Tested Inline CSS Rules

### Why `!important` Is Mandatory on Spacing
Superhive's site CSS applies specificity rules to `.product-description p`, `h2`, `h3`, `img`, and `div`. Always add `!important` to:
- `margin` (e.g., `margin:0 0 10px !important;`)
- `padding` (e.g., `padding:40px 24px !important;`)
- `box-sizing` (e.g., `box-sizing:border-box !important;`)

### Verified Safe Inline CSS Properties
All of these are proven working on live SkdSam Superhive product pages:
- **Box & Layout**: `display` (`block`, `flex`, `inline-block`), `flex`, `flex-wrap`, `align-items`, `justify-content`, `max-width`, `min-width`, `width`, `height`, `margin`, `padding`, `box-sizing`, `overflow`
- **Typography**: `font`, `font-family`, `font-size`, `font-weight`, `line-height`, `letter-spacing`, `text-transform`, `text-align`, `text-decoration`, `color`, `overflow-wrap`
- **Surfaces & Borders**: `background`, `background-color`, `radial-gradient(...)`, `linear-gradient(...)`, `border`, `border-top`, `border-right`, `border-bottom`, `border-left`, `border-radius`, `border-collapse`

### Avoid These Brittle or Stripped CSS Patterns
| Pattern | Why to Avoid | Proven Replacement |
| :--- | :--- | :--- |
| `display:grid` / `grid-template-columns` | Fragile across sanitizers and lacks `@media` fallback | Wrapping Flexbox (`display:flex;flex-wrap:wrap;`) with `flex:1 1 318px` |
| `gap: 18px` | Stripped or inconsistent in older sanitizers / email clients | Negative outer margin (`margin:-9px !important;`) + child `margin:9px !important;` |
| `var(--accent)` | `<style>` root declarations are stripped | Literal hex colors (`#ffa75b`) |
| `position:absolute` / `z-index` | Can overlap Superhive page chrome or break on narrow screens | Normal document flow, `border-left`/`border-top` accents, or pre-composited images |
| Custom `@font-face` / Google Fonts | `<link>` and `<style>` are stripped | Web-safe stacks (`Arial,Helvetica,sans-serif` and `Consolas,Monaco,monospace`) |
| `rgba()` / `oklch()` / `color-mix()` | Some CSS sanitizers strip newer color functions | Pre-blended solid hex colors (`#151f30`, `#465165`) and `transparent` in gradients |

---

## 4. Responsive Flexbox Math (Zero Media Queries)

Use `flex-basis` thresholds so columns automatically stack cleanly on mobile (~360–480px) while sitting side-by-side inside Superhive's desktop description column (~800–1200px):

- **2-Up Equal Cards**:
  - Row: `display:flex;flex-wrap:wrap;margin:-9px !important;`
  - Each column: `flex:1 1 318px;margin:9px !important;min-width:0;box-sizing:border-box !important;`
- **3-Up Compact Cards** (e.g., Getting Started / Feature Pillars):
  - Row: `display:flex;flex-wrap:wrap;margin:-9px !important;`
  - Each column: `flex:1 1 260px;margin:9px !important;min-width:0;box-sizing:border-box !important;` *(or `316px` if you want 2+1 wrapping on medium viewports)*
- **2:1 Editorial Split (Media + Text)**:
  - Row: `display:flex;flex-wrap:wrap;margin:-9px !important;align-items:center;`
  - Media pane: `flex:2 1 420px;margin:9px !important;min-width:0;box-sizing:border-box !important;`
  - Text pane: `flex:1 1 238px;margin:9px !important;min-width:0;box-sizing:border-box !important;`

> Always include `min-width:0;` on flex children and `overflow-wrap:anywhere;` on the outer container so long Blender paths or operator names never force horizontal scroll on mobile.

---

## 5. Media, GIFs, WebP & YouTube Embeds

### Product Description Images & Animated Add-on Demos (WebP Default)
- **Default to `.webp`** for both **still screenshots** and **animated in-Blender add-on demos** (animated WebP instead of `.gif`) to keep file sizes small while preserving crisp 24-bit Blender UI text and viewport detail.
- Recommended dimensions: `1200×700` (or `1200×675` for 16:9 UI demos).
- Target `120–300 KB` per animated `.webp` clip (`< 500 KB` max) so pages with 15–45 feature demos still load fast. Fall back to `.gif` only when specifically required. See [media-capture-webp.md](media-capture-webp.md) for capture and encoding recipes.
- Always upload media through Superhive's editor/media uploader and map local filenames to `https://assets.superhivemarket.com/cache/<hash>.webp` before final paste. Never leave relative filenames (`hero.webp`) or `file:///` paths in `*-superhive-inner.html`.

### Responsive 16:9 YouTube Embed (No `<style>` Needed)
If embedding a demo video inside the product page, use the classic intrinsic `padding-bottom:56.25%` wrapper with allowed `<iframe>` attributes:

```html
<div style="border:1px solid #465165;border-radius:12px;overflow:hidden;background:#09111d;">
  <iframe width="100%" height="520" src="https://www.youtube.com/embed/VIDEO_ID" title="Product demo video" frameborder="0" allowfullscreen="allowfullscreen" style="display:block;width:100%;border:0;margin:0 !important;"></iframe>
</div>
```

*(Note: Superhive strips `position:absolute` in some contexts, so a fixed reasonable height like `height="480"`–`540` with `width="100%"` is the safest zero-clipping pattern when `position` is avoided.)*
