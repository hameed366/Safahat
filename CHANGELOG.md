# Changelog — SAFAHAT PRO (branch safahat-pro-dev, from build 22)

Not merged into main and not built. Every commit carries `[skip ci]`. Builds run only after approval.

## Brand identity (2026-12-13)
- The approved icon is now the official SAFAHAT PRO icon. Everything else is made from it without redrawing:
  - All iOS/iPadOS sizes, including the dark and tinted versions.
  - Android icons: legacy, round, adaptive (foreground and background) and themed monochrome.
  - Web/PWA icons: favicon, maskable and Apple touch.
  - Store icons.
  - Native splash screens.
- New colors from the icon: navy chrome, royal-blue interaction color, gold main action (Save PDF), paper tones.
  - Light and dark themes both updated.
  - Contrast checked to WCAG AA.
- New opening screen: navy field, icon, «صفحات» with SAFAHAT PRO, and a thin gold progress line. It is pure CSS and respects reduced motion.
- Logos: horizontal SAFAHAT PRO and the Arabic «صفحات», each on light and dark. They are SVG with outlined text, plus PNG.
- Android themed icon: `scripts/patch-native.mjs` adds the monochrome layer.
- Build colors updated in capacitor.config.json, the workflows and the web manifest.
- Unchanged: app ids, app name, databases and storage keys. These are checked by a regression test.
- Brand kit: `SAFAHAT-PRO-BRAND-KIT` (tools in `brand/`).

## Development (2026-12-13)
- Negative numbers on axes and the number line are written ٣− in Arabic. Latin stays -3.
- Table cells wrap their text, and the preview matches the export.
- User guide and all screens are in English when the interface is English.
- PDF tools checked on real output files: permanent redaction, Word/Text/Excel/PowerPoint export, compression and printing.
- Security:
  - The saved GitHub token is never written back into the page.
  - Token and API-key formats are checked.
  - Backups and saved PDFs carry no secrets.
- OCR reads at about 300 dpi from a lossless page image, so digits and math symbols come out right.
- Geometry labels keep off every line, and angle measures sit inside the angle.
- Equation editor: empty slots show a box in the preview, and all 368 palette buttons are checked.
- Regression suite: 38 checks (tests/regression.py), all PASS.
