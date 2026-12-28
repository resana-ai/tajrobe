# Theme and Internationalization Rules

**Status**: Binding  
**Applies to**: All Resana Products (`jaryan-web`, `masir-web`, `vitrin-web`, and all microservices)  
**Last Updated**: 2026-10-08

---

## §1. Mandatory Theme Support

All user-facing interfaces MUST support exactly three theme modes, selectable by the user at any time:

### 1. Day Theme (`day`)
- **Primary Background**: `#F8FAFC`
- **Secondary Background**: `#F1F5F9`
- **Card Background**: `#FFFFFF`
- **Surface Hover**: `#F1F5F9`
- **Text Primary**: `#0B1020`
- **Text Secondary**: `#475569`
- **Text Muted**: `#94A3B8`
- **Accent Primary**: `#FF5C47` (Red-Copper)
- **Accent Primary Hover**: `#E04834`
- **Accent Secondary**: `#8B5CF6` (Violet)
- **Signature Gradient**: `linear-gradient(135deg, #FF9A4D 0%, #FF5C47 35%, #8B5CF6 70%, #38BDF8 100%)`
- **Border Color**: `rgba(11, 16, 32, 0.08)`
- **Shadow**: `0 1px 2px 0 rgba(0, 0, 0, 0.04)`

### 2. Night Theme (`night`)
- **Primary Background**: `#0B1020`
- **Secondary Background**: `#131A2E`
- **Card Background**: `#182238`
- **Surface Hover**: `#243354`
- **Text Primary**: `#F8FAFC`
- **Text Secondary**: `#CBD5E1`
- **Text Muted**: `#8393A8`
- **Accent Primary**: `#FF705E`
- **Accent Secondary**: `#A78BFA`
- **Border Color**: `rgba(255, 255, 255, 0.08)`
- **Shadow**: `0 6px 16px rgba(0, 0, 0, 0.4)`

### 3. Dark Blue Theme (`dark-blue`)
- **Primary Background**: `#060913` with `radial-gradient(circle at 50% 0%, #151D3B 0%, #060913 70%)`
- **Secondary Background**: `#0D1426`
- **Card Background**: `rgba(15, 23, 42, 0.75)`
- **Surface Hover**: `rgba(30, 45, 84, 0.85)`
- **Text Primary**: `#F1F5F9`
- **Text Secondary**: `#94A3B8`
- **Text Muted**: `#64748B`
- **Accent Primary**: `#38BDF8` (Sky Blue)
- **Accent Secondary**: `#8B5CF6` (Violet)
- **Border Color**: `rgba(56, 189, 248, 0.16)`
- **Glow Effect**: `box-shadow: 0 0 30px rgba(56, 189, 248, 0.35)`

---

## §2. Persian/English Language Support

All microservices MUST support both Persian (`fa`) and English (`en`) locales:

### Text Direction Requirements
- **Persian (`fa`)**: RTL (right-to-left) layout (`dir="rtl"`)
- **English (`en`)**: LTR (left-to-right) layout (`dir="ltr"`)
- **HTML Element**: `<html lang="..." dir="...">` set on server-rendered layouts and maintained across route changes.

### Font Requirements
- **Persian**: Primary font stack: `'Estedad', Tahoma, sans-serif` from the bundled UI package
- **English**: Primary font stack: `'Sora Variable', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif` from the bundled UI package
- **Offline / Self-contained**: No external Google Fonts CDN. All font files reside in `/public/fonts`.

---

## §3. Component Styling Standards

All microservices share unified component CSS utilities defined in `globals.css`:
- `.navbar`: Sticky header with backdrop blur and border-b.
- `.nav-link`: Pill-shaped navigation item with active accent highlighting.
- `.btn-primary`: Signature gradient pill button with subtle hover elevation and shadow glow.
- `.btn-secondary`: Surface pill button with border.
- `.card`: Surface rounded card (`border-radius: var(--radius-card)`), subtle shadow, and hover elevation.
- `.input-primary`: Rounded pill input with focused accent ring; styled `<option>` items ensuring dark themes don't render white backgrounds.
- `.badge` / `.badge-*`: Rounded status badges.

---

## §4. Implementation Requirements

### 1. Theme Switcher Placement & Architecture
Theme switcher MUST strictly follow the `jaryan-web` architecture:
- **Location**: Right controls section of the global `Navigation` header.
- **Component**: Circular button (`h-10 w-10 rounded-full bg-surface hover:bg-surface-hover border border-line shadow-sm hover:scale-105 active:scale-95`).
- **Icons**: Lucide icons (`Sun` for `day`, `Moon` for `night`, `Sparkles` for `dark-blue`).
- **Options List**: Popover dropdown showing icon, bilingual title, bilingual description, and a `Check` indicator for the active theme.
- **State**: Persists to `localStorage` key `resana-theme` and updates `data-theme` on `<html>`.

### 2. Language Switcher Placement & Architecture
Language switcher MUST strictly follow the `jaryan-web` architecture:
- **Location**: Right controls section of the global `Navigation` header, adjacent to the theme switcher.
- **Component**: Pill button (`h-10 px-3.5 rounded-full bg-surface hover:bg-surface-hover border border-line shadow-sm hover:scale-105 active:scale-95`) displaying `Globe`, current language code (`FA`/`EN`), and `ChevronDown`.
- **Options List**: Popover dropdown allowing switching between `فارسی` and `English`.
- **State**: Writes to `localStorage` key `resana-locale`, sets cookie `resana-locale={locale}; path=/; max-age=31536000; SameSite=Lax`, updates `lang` and `dir` on `<html>`, and updates route paths.

### 3. Pre-Hydration Anti-FOUC Script
Every root layout MUST include the following inline script before hydration:
```html
<script
  dangerouslySetInnerHTML={{
    __html: `
      (function() {
        try {
          var THEME_KEY = 'resana-theme';
          var LOCALE_KEY = 'resana-locale';
          var DEFAULT_THEME = 'day';
          var DEFAULT_LOCALE = 'fa';
          var SUPPORTED_THEMES = ['day', 'night', 'dark-blue'];

          var theme = localStorage.getItem(THEME_KEY);
          if (!theme || !SUPPORTED_THEMES.includes(theme)) {
            theme = (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) ? 'night' : DEFAULT_THEME;
          }
          var locale = localStorage.getItem(LOCALE_KEY) || DEFAULT_LOCALE;
          var isRTL = locale === 'fa';
          document.documentElement.setAttribute('data-theme', theme);
          document.documentElement.setAttribute('lang', locale);
          document.documentElement.setAttribute('dir', isRTL ? 'rtl' : 'ltr');
          localStorage.setItem(THEME_KEY, theme);
          localStorage.setItem(LOCALE_KEY, locale);
        } catch (e) {
          document.documentElement.setAttribute('data-theme', 'day');
        }
      })();
    `
  }}
/>
```

---

## §5. JSON Dictionaries for i18n

To ensure texts are manageable and consistent across all pages and paths (e.g., preventing missing translations on pages like `/import`), all localized strings MUST be stored in JSON files:

- **Storage**: Place dictionaries in the `dictionaries/` directory (e.g., `dictionaries/fa.json` and `dictionaries/en.json`).
- **Server Components**: Import the JSON files directly and select the correct dictionary based on the `resana-locale` cookie parsed in `layout.tsx` or `page.tsx`.
- **Client Components**: Create and use a custom React Hook (e.g., `useDictionary()`) that reads the `lang` attribute from the `<html>` document element to dynamically return the appropriate JSON object. This hook should set up a `MutationObserver` on the `html` tag to detect language switches in real time without a full page reload, ensuring seamless UI updates.

---

## §6. Global Footer Standards

Every microservice MUST include the standardized 4-column footer:
- Column 1: Microservice Brand mark (gradient ring wrapper), microservice title, and bilingual mission statement.
- Columns 2-4: Structured navigation groups (Platform sections, Transparency/Methodology, About/Compliance).
- Bottom Bar: Resana Group copyright notice ("© 2026 گروه رسانا (Resana). تمامی حقوق محفوظ است.") and quick links (حریم خصوصی / قوانین / متدولوژی).
## Localization Dictionaries
All UI text (English and Persian) MUST be saved in separate JSON files (e.g., \pps/web/dictionaries/fa.json\ and \pps/web/dictionaries/en.json\). Hardcoded text in UI components is strictly prohibited. Components should load these JSON files based on the active locale.
