---
description: Design tokens for new lab websites - spacing, type, breakpoints, contrast and tap sizes
paths:
  - "tools/build_*.py"
  - "sites/**/*.css"
  - ".claude/skills/venture-scaffold/**"
---

# Design tokens for lab websites

Use these for every **new** site and for any new page layout. The sites that are already live keep their own styles: do not restyle one to match unless that is the job. Put the tokens at the top of the site's stylesheet as CSS variables and build every size from them, so `/design` and page-building runs give the same result each time.

```css
:root {
  /* Spacing: a 4 pixel scale. Never a size between two steps. */
  --s1: 4px; --s2: 8px; --s3: 12px; --s4: 16px; --s5: 24px; --s6: 32px; --s7: 48px; --s8: 64px;
  /* Type: 16px body at least, 1.25 steps. Line height 1.6 for text, 1.2 for headings. */
  --t-small: 14px; --t-body: 17px; --t-lead: 20px; --t-h3: 21px; --t-h2: 26px; --t-h1: 33px;
  --lh-text: 1.6; --lh-head: 1.2;
  --measure: 68ch;            /* the widest a line of text may be */
  --radius: 10px; --border: 1px;
  --tap: 44px;                /* the smallest height of anything pressed */
  /* Colour: one ink, one soft ink, one brand colour, one surface. Set per site. */
  --ink: #111827; --ink-soft: #4b5563; --surface: #ffffff; --surface-2: #f3f4f6; --brand: #0f766e; --on-brand: #ffffff;
}
```

## Rules

- **Phone first.** Write the styles for a 360 pixel screen, then add to them at `min-width: 480px`, `768px` and `1024px`. Never `max-width` queries, and no other break points.
- **No sideways scrolling** at 360 pixels. Tables and long words wrap or scroll inside their own box. Side gutter `--s4` on a phone, `--s5` from 768.
- **Contrast.** Text against its background is 4.5 to 1 or more (3 to 1 for text of 24px and up, and for the edges of buttons and boxes). `--ink-soft` on `--surface` must pass too. Never show meaning by colour alone.
- **Things to press** are at least `--tap` tall, with `--s2` between two of them. A link in running text is underlined.
- **Text** is never under `--t-small`, body text never under 16px, and a line is never wider than `--measure`.
- **One brand colour** for buttons and links, picked so `--on-brand` on `--brand` passes 4.5 to 1. A new site gets its colour in `tools/lab-site.config.json` and `tools/share-pictures.cjs` too.
- **Fonts and scripts** come from the site's own folder: nothing is loaded from another company (the privacy lines say so).
- **Focus** stays visible: never remove the outline without putting a clear one back. Respect `prefers-reduced-motion`.
- **The dashboard app** has its own look (`.claude/rules/dashboard-app.md`, "How the dashboard looks"): these tokens are for the websites.

## How it is checked

`bash .claude/skills/venture-audit/audit.sh <site>` opens the built pages 390 pixels wide and fails a page that scrolls sideways, has no `viewport` line, has a button under 24 pixels tall, or has text under 4.5 to 1 contrast (3 to 1 for large text).
