---
name: fitflip-ui-design
description: Use this skill whenever creating or modifying any FitFlip screen, component, or style.
---

# FitFlip UI Design System & Skill

If Antigravity or the workspace provides another frontend/UI design skill, use it alongside this one; **this skill wins on all FitFlip-specific rules**.

## 1. Design Direction
Calm, editorial, fashion-forward minimalism:
- Generous whitespace, soft warm neutrals, one confident terracotta accent, and garment photos as the hero.
- Must **not** look like a generic purple-gradient SaaS template.
- Style-inclusive, body-neutral wording; never make body-shape assumptions; use gender-neutral tags.

## 2. Design Tokens (Single Source of Truth)
Defined in `frontend/src/design/tokens.css` and mirrored in `frontend/tailwind.config.js` / preset.

### Light Mode (Default)
- Background: `#FAF7F2` (`--ff-bg`)
- Surface: `#FFFFFF` (`--ff-surface`)
- Surface Subtle: `#F3EDE4` (`--ff-surface-subtle`)
- Ink (Primary Text): `#1C1917` (`--ff-ink`)
- Muted Text: `#6B645C` (`--ff-muted`)
- Border: `#E7E0D6` (`--ff-border`)
- Accent: `#B4532A` (`--ff-accent`)
- Accent Contrast: `#FFFFFF` (`--ff-accent-contrast`)
- Success: `#3F7D58` (`--ff-success`)
- Warning: `#B7791F` (`--ff-warning`)
- Danger: `#B3382C` (`--ff-danger`)

### Dark Mode (`prefers-color-scheme: dark`)
- Background: `#141210` (`--ff-bg`)
- Surface: `#1E1B18` (`--ff-surface`)
- Surface Subtle: `#282420` (`--ff-surface-subtle`)
- Ink: `#F5F0E8` (`--ff-ink`)
- Muted: `#A89F94` (`--ff-muted`)
- Border: `#332E29` (`--ff-border`)
- Accent: `#D46B3E` (`--ff-accent`)
- Accent Contrast: `#141210` (`--ff-accent-contrast`)
- Success: `#5BA377` (`--ff-success`)
- Warning: `#D99B38` (`--ff-warning`)
- Danger: `#D95B4E` (`--ff-danger`)

### Shape, Typography, Spacing & Motion
- **Radius**: `14px` for cards (`--ff-radius-card`), `999px` for chips/pills (`--ff-radius-pill`), `10px` for inputs/buttons (`--ff-radius-control`).
- **Typography**: `Fraunces` (serif) for headings (`--ff-font-display`), `DM Sans` (sans-serif) for body/UI (`--ff-font-sans`), with system fallbacks (`Georgia, serif` and `system-ui, -apple-system, sans-serif`). Modular scale.
- **Spacing**: 4px grid (`4px`, `8px`, `12px`, `16px`, `20px`, `24px`, `32px`, `48px`).
- **Motion**: `150ms` to `250ms` `ease-out`; completely disabled under `@media (prefers-reduced-motion: reduce)`.

## 3. Shared Component Kit (`frontend/src/components/`)
Every screen must be composed **only** from these shared components (no one-off inline styles, no hard-coded colours or text):
- `Button` (variants: `primary`, `secondary`, `ghost`, `danger`; min height `44px`)
- `Chip` (removable/selectable pill, `999px` radius)
- `Card` (`14px` radius, surface background, border)
- `ItemTile` (wardrobe item card with 3:4 photo, category, colour dot + label, wear count)
- `OutfitCard` (ranked outfit collage, score/explanation, like/dislike/save/worn actions)
- `ConfidenceMeter` (visual + numeric percentage; warns below 70%)
- `Drawer` (slide-over detail/edit panel)
- `Modal` (confirmations, e.g. delete account)
- `Toast` (non-blocking notifications)
- `Tabs` (keyboard-accessible tablist)
- `FormField` (label, input/select, helper text, inline error)
- `EmptyState` (icon, title, description, primary CTA)
- `Skeleton` (loading placeholder matching layout)
- `WeatherChips` (Hot, Warm, Moderate, Cold, Rainy + optional °C input)
- `CalendarView` (monthly/weekly worn outfit calendar)

## 4. Layout Rules
- Mobile-first at `360px` width; max content width `1200px` on desktop (`1280px`+).
- Navigation: bottom bar on phones (`< 768px`), side rail on desktop (`>= 768px`), driven by `src/config/features.js`.
- Minimum touch target: `44px x 44px` on all interactive controls.
- Primary actions reachable in at most 3 taps/clicks.

## 5. UI States & Accessibility (WCAG 2.1 AA)
- Every data view must implement **loading** (`Skeleton`), **empty** (`EmptyState` with next step), **error** (plain language + retry), and **success** states.
- Visible focus rings (`:focus-visible`), explicit `<label>` on every input, `alt` text populated from `ai_description`, and status never conveyed by colour alone (always pair with icon/text).

## 6. Content & Change Protocol
- All user-facing text lives in `frontend/src/content/strings.js`.
- To restyle: edit `tokens.css` or this skill first, never individual screens.
- When requirements change: update this skill first -> update shared components -> update screens.
- After any UI change, re-verify visually in the browser at `360px` and `1280px` widths.
