# SAFAHAT PRO — brand sources

- `src/SAFAHAT-PRO-Original-Icon.png` — the approved official icon (2026-12-13). It is the only source: nothing is redrawn.
- `tools/extract.py` — makes the masters (full-bleed icon, rounded icon, the mark on transparency, the navy field).
- `tools/build_kit.py` — makes every size and variant, the splash screens, the logos (text outlined from Readex Pro) and the tokens into `SAFAHAT-PRO-BRAND-KIT/`.
- `tools/guide.py` — writes the brand guide page into the kit.
- `tools/apply_to_repo.py` — copies what the builds read into `assets/`, `web/` and `brand/android/res/` (themed icon layer, added by `scripts/patch-native.mjs`).

Rebuild everything:

```
python3 brand/tools/extract.py brand/src/SAFAHAT-PRO-Original-Icon.png brand/masters
python3 brand/tools/build_kit.py && python3 brand/tools/guide.py && python3 brand/tools/apply_to_repo.py
```
