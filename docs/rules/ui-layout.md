# UI Layout Rules

## 1. Global Navigation and Footer
The Separ user interface must follow the professional layout style defined by the Resana Pack ecosystem, specifically modeling `resana-pack/jaryan/services/jaryan-web`.

## 2. Requirements

### Navbar (Header)
- Must be a sticky header at the top of the page (`sticky top-0 z-50`).
- Must include the brand logo (using the Resana gradient `bg-gradient-to-tr from-[#FF9A4D] via-[#8B5CF6] to-[#38BDF8]`) and the application name.
- Must contain quick navigation links to main features (e.g., Contract Review, Calculators, Guides).
- Must have a bottom border (`border-b border-gray-200`) and a white background to contrast against the scrolling content.

### Footer
- Must be anchored at the bottom of the page (`mt-auto`).
- Must use a 4-column grid layout on desktop screens (`grid-cols-4`).
- **Brand Column**: Logo, App Name, and a short description.
- **Navigation Columns**: Quick links categorized by "Platform", "Transparency/Compliance", and "About".
- **Bottom Notice**: A distinct bottom bar (separated by `border-t`) displaying copyright information ("© 2026 Resana Pack Team") and inline legal links (Terms, Privacy).
- Must utilize a subtle background contrast (e.g., `bg-gray-50`) to separate the footer from the main content.

All pages in `apps/web/src/app` must be wrapped in this layout via the root `layout.tsx`.
