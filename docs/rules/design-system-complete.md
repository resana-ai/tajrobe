# Masir Design System

This document outlines the complete design system for Masir and serves as a blueprint for extending this theme to other microservices across the Resana Pack ecosystem.

## 1. Core Principles
- **Minimalist & Clean:** Interfaces should be free of clutter, highly legible, and neutral.
- **Brand Consistency:** Utilize Masir's specific gradients, colors, and typography to create a cohesive experience without resorting to heavily opinionated component frameworks.
- **Native Implementation:** Rely heavily on raw CSS variables and Tailwind utilities to ensure portability and minimal bundle size. No bloated component libraries.
- **styles** should be like resana-pack/masir or resana-pack/jaryan you can explore them to learn how design frontend it should have navbar, footer, theme button, language button

## 2. Typography & Fonts
Masir relies on two primary typefaces, configured completely offline:
- **English / Latin:** `Sora Variable` (sans-serif)
- **Persian (Fa) / RTL:** `Estedad` (regular, medium, bold)
- copy them from resana-pack/fonts into thismicroservice dir

### Setup Instructions for Microservices
1. Copy the fonts from `public/fonts` into your service's `public/fonts` directory.
2. Define the `@font-face` rules in your main CSS file (e.g., `globals.css`).
3. Set global fallbacks based on `lang` or `dir` attributes:
```css
html[lang="fa"], html[dir="rtl"] { font-family: 'Estedad', Tahoma, sans-serif; }
html[lang="en"], html[dir="ltr"] { font-family: 'Sora Variable', -apple-system, sans-serif; }
```

## 3. Theming & Design Tokens
Masir supports a multi-theme architecture driven by `data-theme` attributes on the HTML root tag (e.g., `day`, `night`, `dark-blue`). 

### Core Color Palette
- **Copper:** `#FF9A4D`
- **Red-Copper:** `#FF5C47`
- **Violet:** `#8B5CF6`
- **Sky Blue:** `#38BDF8`

### Semantic Surface & Text Variables
Always map Tailwind utilities to these CSS variables so theming works seamlessly:
- `--bg-primary` & `--bg-secondary`: Core background depths.
- `--bg-card` & `--bg-surface`: Elevated containers (cards, modals, dropdowns).
- `--text-primary`: Primary content (e.g. headings, strong text).
- `--text-secondary`: Body text and supportive info.
- `--text-muted`: Placeholder or subtle contextual hints.
- `--border-color`: All borders and horizontal rules.

## 4. Tailwind V4 Configuration
To wire the design tokens up, ensure your `globals.css` properly imports Tailwind and points to a central config (or define them via `@theme` in v4). 

Example `tailwind.config.ts` extension mapping:
```typescript
colors: {
  primary: 'var(--text-primary)',
  secondary: 'var(--text-secondary)',
  muted: 'var(--text-muted)',
  'bg-primary': 'var(--bg-primary)',
  card: 'var(--bg-card)',
  surface: 'var(--bg-surface)',
  accent: {
    primary: 'var(--accent-primary)',
    secondary: 'var(--accent-secondary)',
    subtle: 'var(--accent-subtle)',
  },
  line: 'var(--border-color)',
}
```
*Note: In Tailwind v4, use `@import "tailwindcss";` and `@config "../../tailwind.config.ts";` in your main CSS.*

## 5. UI Components & Layouts
Instead of React-heavy UI libraries, standard elements are built via utility classes and minimal global CSS components:
- **Buttons (`.btn-primary`, `.btn-secondary`):** Pill-shaped (`rounded-full`), smooth hover states (translates Y slightly), subtle shadows, and gradient backgrounds.
- **Cards (`.card`):** Soft borders, `1.25rem` radius, drop shadows, and `backdrop-filter: blur(12px)`.
- **Inputs (`.input-primary`):** Soft focus rings using `box-shadow` rather than solid outlines.
- **Badges (`.badge`):** Tiny, pill-shaped markers for status or categorization.

## 6. Icons & Logos
- Brand graphics (`(thismicroservicename)-mark.svg`, `(thismicroservicename)-logo.svg`) must reside in `public/brand/(thismicroservicename)` - copy them from resana-pack/brand into thismicroservice dir.
- Navbar branding always uses a gradient ring wrapped around the logo mark to create depth.
- **Icon Set:** Lucide React is the standardized icon set for all Masir UI components.
