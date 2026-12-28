# Typography in Tajrobe

## Load the UI fonts

Import `@resana/ui/fonts.css` once in the root layout. The UI package ships Estedad and loads the bundled Sora and Vazirmatn variable fonts. The browser can render both languages without calling an external font provider.

| Content | Type family | Direction |
| --- | --- | --- |
| English interface and Latin text | Sora Variable | Left to right |
| Persian interface | Estedad with Vazirmatn Variable as fallback | Right to left |
| Commands and identifiers | System monospace | Left to right |

## Check both languages

1. Set the document language and direction together when switching locales.
2. Inherit the shared typography tokens in forms, menus, tables and buttons. Keep code fragments and identifiers in a separate left-to-right span.
3. Load the page with external font requests blocked. Check the first heading and a form label after reload, then increase text size to 200% and confirm the controls still fit.

The [font declarations](../../packages/ui/src/fonts.css) and [style tokens](../../packages/ui/src/styles.css) define the active families and fallbacks.
