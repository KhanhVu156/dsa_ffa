---
version: alpha
name: LCD-1602-8bit
description: An 8-bit system for a bilingual Vietnamese/English site that teaches IT and electronics. The two themes are the two LCD 1602 modules students wire up in the lab - dark ink on a pale green panel by day, pale ink on a blue backlight by night. Headings and controls use one pixel font that has full Vietnamese; lesson text stays in Inter. Corners are notched by one 4px step, borders are 2px, shadows are hard offsets. Each subject has an 8x8 picture drawn from eight bytes, the same way a custom LCD character is defined.

colors:
  ink: "#121e57"
  ink-deep: "#0a133d"
  ink-body: "#31417a"
  ink-muted: "#55648c"
  canvas: "#f2f8e6"
  canvas-dark: "#0a133d"
  surface: "#ffffff"
  surface-dark: "#121e57"
  surface-tint: "#e5efd2"
  hairline: "#cbdab4"
  hairline-dark: "#202f6e"
  border-dark: "#55648c"
  on-dark: "#e5efd2"
  on-dark-muted: "#a5b4d8"
  lcd-green: "#b7d268"
  lcd-blue: "#1b2fa8"
  brand-green: "#00d4a4"
  brand-green-soft: "#7cebcb"
  brand-green-ink: "#006a51"
  shadow-dark: "#03071f"
  subject-it: "#4fdc8c"
  subject-security: "#ff6b6b"
  subject-circuits: "#ffc83d"
  subject-embedded: "#5cb8ff"
  subject-tinyml: "#c79bff"
  subject-ai: "#ff9ad5"

typography:
  hero-display:
    fontFamily: VT323
    fontSize: 48px
    fontWeight: 400
    lineHeight: 1.2
  heading-1:
    fontFamily: VT323
    fontSize: 30px
    fontWeight: 400
    lineHeight: 1.2
  heading-2:
    fontFamily: VT323
    fontSize: 24px
    fontWeight: 400
    lineHeight: 1.33
  heading-3:
    fontFamily: VT323
    fontSize: 18px
    fontWeight: 400
    lineHeight: 1.5
  control:
    fontFamily: VT323
    fontSize: 16px
    fontWeight: 400
    lineHeight: 1.5
  body:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: 400
    lineHeight: 1.625
  body-sm:
    fontFamily: Inter
    fontSize: 14px
    fontWeight: 400
    lineHeight: 1.43
  code:
    fontFamily: Geist Mono
    fontSize: 13px
    fontWeight: 400
    lineHeight: 1.625

rounded:
  notch: 4px
  fallback: 0px

spacing:
  pixel: 4px
  xs: 8px
  sm: 12px
  md: 16px
  lg: 24px
  xl: 48px

components:
  button:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    typography: "{typography.control}"
    rounded: "{rounded.notch}"
    padding: 6px 20px
    height: 40px
  button-primary:
    backgroundColor: "{colors.brand-green}"
    textColor: "{colors.ink-deep}"
    typography: "{typography.control}"
    rounded: "{rounded.notch}"
  card:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink-body}"
    rounded: "{rounded.notch}"
  nav-link-active:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.canvas}"
    typography: "{typography.control}"
  text-input:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    typography: "{typography.body-sm}"
    rounded: "{rounded.notch}"
  subject-picture:
    backgroundColor: "{colors.subject-it}"
    textColor: "{colors.ink-deep}"
    rounded: "{rounded.notch}"
    size: 80px
  hero-lcd:
    backgroundColor: "{colors.lcd-green}"
    textColor: "{colors.ink}"
---

## Overview

The site teaches programming, security and circuits by letting students run things. The look comes from a part those students already own: the **LCD 1602** character display. It is sold with a green panel or a blue one, and those are the light and dark themes.

Everything that is furniture (headings, buttons, menus, tabs, table headers) is pixel. Everything that is read for minutes (lessons, code, simulations, circuit drawings) is not. That split is the main rule of the system.

**Key characteristics:**
- One pixel font, VT323, chosen because it covers Vietnamese. Most well-known pixel fonts do not.
- One pixel unit of 4px: the corner notch, the LCD grid and the heavy rules all use it.
- Depth is a hard offset shadow with no blur. Pressing a button moves it into its shadow.
- "Selected" means inverted ink and ground, like the cursor on a character display.
- Each subject has an 8x8 picture. The home page prints the eight hex bytes beside it, and they really are the bytes that draw it.

## Colors

### Ink and ground
- **Ink** (`{colors.ink}`): text, borders and shadows in the light theme. It is a blue, not a black, because the pixels of a green LCD are blue-black.
- **Canvas** (`{colors.canvas}` / `{colors.canvas-dark}`): page ground.
- **Surface** (`{colors.surface}` / `{colors.surface-dark}`): cards, inputs, menus.

### Panel
- **LCD Green** and **LCD Blue**: the home page hero only, with a visible 4px grid. Never behind lesson text.

### Accent
- **Brand Green** (`{colors.brand-green}`): fill of the one main action on a screen, and the reading progress bar.
- **Brand Green Ink** (`{colors.brand-green-ink}`): links in the light theme. Dark theme links use `{colors.brand-green-soft}`.

### Subjects
One colour for each subject picture. They mark the subject and nothing else: never status, never chart series.

### Semantic
Right, wrong and warning keep their usual emerald, rose and amber, always with a word or a mark beside the colour.

## Typography

### Font Family
- **VT323** (OFL, self-hosted, latin and vietnamese subsets): headings, buttons, menus, tabs, chips, table headers. It is drawn small, so `size-adjust: 128%` brings it level with Inter.
- **Inter**: paragraphs, form labels, hints, captions.
- **Geist Mono**: code, program output, numbers in tables.

### Principles
- VT323 has one weight. The `@font-face` claims 100 to 900 so browsers never draw a fake bold.
- No negative letter spacing: it breaks the pixel grid.
- Vietnamese stacks two marks on one letter. Pixel headings never go below a line height of 1.2.
- Hierarchy comes from size, not from weight.

## Layout

Spacing is in steps of 4px. Content sits in a 1152px container (1600px for lessons and tools); lesson text stops at about 68 characters a line. Lists are divided by thin rules, not boxed one by one: only a working area gets a full border.

## Elevation & Depth

| Level | Treatment | Use |
|---|---|---|
| 0 | none | page, lists |
| 1 | 2px border | cards, inputs, tables, code |
| 2 | 2px border + 3px hard shadow | buttons |
| 3 | 2px border + 4px hard shadow | open menus, search results |

No blur, no glass, no glow.

## Shapes

Corners are cut with `corner-shape: notch` at a 4px radius, one step of a pixel staircase. Browsers without it get square corners: the radius token becomes 0, so nothing falls back to a rounded corner. Radio dots, LEDs, graph nodes and pins in simulations stay round, because the real thing is round.

## Components

- **Buttons**: 2px ink border, hard shadow, at least 40px high. Active: moves 2px down and right, shadow gone. Primary is filled with brand green.
- **Navigation**: pixel labels; the open section is inverted.
- **Segmented control**: bordered strip with an inverted block that slides to the choice.
- **Cards**: white or deep blue, 2px border, no shadow.
- **Inputs**: 2px border, Inter text; focus adds a green ring.
- **Range slider**: 4px flat track, rectangular green thumb.
- **Tables**: pixel header on tint, thin row rules, mono numbers.
- **Code**: Geist Mono; highlighted colours belong to the code, not to this palette.
- **Subject picture** (`templates/_hinh8.html`): eight bytes, high bit on the left, drawn as one SVG path with crisp edges.
- **Progress bar**: fills in 48 steps instead of gliding.

## Do's and Don'ts

### Do
- Keep every new size a multiple of 4px.
- Draw a new subject picture as eight bytes.
- Show state by inverting, and check contrast in both themes (4.5:1 for text).
- Keep the green focus ring on every control.

### Don't
- Don't set paragraphs, hints or code in the pixel font.
- Don't add blur, gradients, rounded pills or a second pixel font.
- Don't pixelate circuit diagrams, charts or simulations. They must be exact.
- Don't borrow characters or artwork from existing games.
- Don't add scanlines or flicker over text.

## Responsive Behavior

| Width | Change |
|---|---|
| under 640px | one column, hero title 36px |
| 640 to 1023px | two-column lists, menu behind a button |
| 1024px and up | full menu, lesson list beside the lesson |

Nothing scrolls sideways except code, wide tables and diagrams inside their own box. With `prefers-reduced-motion`, sliding blocks and page transitions stop.

## Iteration Guide

1. Change tokens in `assets/tailwind.css` first; most of the site follows.
2. Rebuild `static/css/app.css` and look at a lesson, an exercise and the home page at 390 and 1280px in both themes.
3. If text got harder to read, the pixel font went somewhere it should not be.

## Known Gaps

- `corner-shape` is new; other browsers show square corners.
- The VT323 subsets we ship have no Greek and few math symbols. Formulas in headings fall back to the system mono font.
- Account emails keep their own plain layout, because mail clients ignore most of this.
