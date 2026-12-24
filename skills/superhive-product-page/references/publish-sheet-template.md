# Superhive Creator Dashboard Publish Sheet — {{PRODUCT_NAME}}

Copy-paste fields in exact Superhive Creator Dashboard order.

---

## 1. Basic Product Info
- **Product Name**: `{{PRODUCT_NAME}}`
- **Short Subtitle / Hook**: `{{SHORT_SUBTITLE}}`
- **Recommended Category**: `{{CATEGORY}}` *(e.g., Add-ons → Interface / Modeling / Materials & Shaders / Lighting / Animation)*
- **Creator**: `SkdSam` (`https://superhivemarket.com/creators/skdsam`)
- **Version**: `{{VERSION}}`
- **Tested Blender Versions**: `{{BLENDER_VERSIONS}}` *(e.g., 3.6 LTS, 4.0, 4.1, 4.2 LTS, 4.3, 4.4, 4.5, 5.0, 5.1, 5.2)*
- **Render Engines**: `{{RENDER_ENGINES}}` *(e.g., Cycles, EEVEE, Workbench — or All / Engine-Independent)*

## 2. Tags (Exact 12, Comma-Separated, No `#`)
Source: `superhive/tags.txt`
```text
{{12_COMMA_SEPARATED_TAGS_NO_HASH}}
```

## 3. Social Media Excerpt (Max 225 Characters)
Source: `superhive/social-excerpt.txt` (`{{CHAR_COUNT}}/225` chars)
```text
{{SOCIAL_MEDIA_EXCERPT}}
```

## 4. Gallery Banners (5 × 1200×600px, Compressed, Static #1)
Upload in order from `superhive_banners/`:
1. `01-{{SLUG_1}}.png` *(Featured Image — static)*
2. `02-{{SLUG_2}}.png`
3. `03-{{SLUG_3}}.png`
4. `04-{{SLUG_4}}.png`
5. `05-{{SLUG_5}}.png`

## 5. HTML Code-View Tabs
- **Product Description**: paste `superhive/{{PRODUCT_SLUG}}-superhive-inner.html`
- **Documentation Tab**: paste `superhive/docs-superhive-inner.html`
- **FAQ Tab**: paste `superhive/faq-superhive-inner.html`
- **Customer Email Campaign** *(optional launch/update blast)*:
  - Subject: `superhive/email-subject.txt`
  - Body Code View: `superhive/email-campaign-inner.html`

## 6. Files / Version Release Notes (Changelog)
- **Distributable ZIP**: `dist/{{ADDON_ZIP_FILENAME}}` *(Single Unified Codebase: Blender 4.2+ Extension + Legacy 3.6–4.1 Add-on)*
- **Version Label**: `v{{VERSION}}`
- **Changelog Summary**:
  - {{CHANGELOG_BULLET_1}}
  - {{CHANGELOG_BULLET_2}}
  - {{CHANGELOG_BULLET_3}}

## 7. Pricing & Licensing Notes
- **Suggested License Framing**: Individual / Freelancer seat + Studio / Team tier (adjust per Superhive pricing conventions for comparable add-ons).
