# Regression results (2026-12-13 05:50 UTC)

PASS: 41 · FAIL: 0 · UNTESTED: 0 · BLOCKED: 0

| # | Group | Check | Status | Detail |
|---|---|---|---|---|
| 1 | core | app loads offline with no errors | PASS |  |
| 2 | core | open a 3-page PDF | PASS | 3 pages |
| 3 | draw | pen stroke | PASS |  |
| 4 | draw | axes: flat drag does not freeze (build 21 fix) | PASS |  |
| 5 | draw | tap shape opens properties; grid on | PASS |  |
| 6 | math | Arabic negatives: minus on the right (٣−), Latin -3 | PASS | ["٣−", "-3", "4", -3, -2.5, -2.5, null] |
| 7 | draw | number line custom range 0..1 step ٠٫٢٥ | PASS | [0, 1, 0.25] |
| 8 | table | table cells + merge first row | PASS | [[0, 0, 1, 3]] |
| 9 | math | insert equation with the equation tool | PASS |  |
| 10 | guide | user guide: 22 sections, opens on table, search | PASS | [22, ['table']] ['table'] |
| 11 | core | undo | PASS | 5->4 |
| 12 | export | save PDF with annotations and reopen | PASS | 49837 bytes 3 pages |
| 13 | i18n | English interface | PASS | Annotate |
| 14 | core | IndexedDB library available | PASS |  |
| 15 | table | long cell text wraps onto lines on the page instead of shrinking to one line | PASS | [4, 16, 1, 20, 2] |
| 16 | table | cells sheet: cells of one row share one height | PASS | [350, 350, 350] |
| 17 | pdf | permanent redaction removes the hidden text from the saved PDF | PASS | page1 has SECRET-0-0: False; page2 text kept: True |
| 18 | pdf | export to Word (.docx) contains the document text | PASS | dl-qa-3.docx 16407 bytes |
| 19 | pdf | export to text (.txt) | PASS | 2551 chars |
| 20 | pdf | export to Excel (.xlsx), offline library | PASS | 12 parts |
| 21 | pdf | export to PowerPoint (.pptx), offline library | PASS | 50 parts |
| 22 | pdf | compress keeps a valid PDF with all pages | PASS | 218103 -> 81876 bytes, 3 pages |
| 23 | pdf | print: pages are prepared and the print dialog is called | PASS | 3 page images sent to print |
| 24 | i18n | English: user guide fully in English | PASS | 0 sections with Arabic; first: Getting started and the library |
| 25 | i18n | English: no Arabic left in main screens and sheets | PASS | {} |
| 26 | security | saved GitHub token is never written back into the page | PASS | •••• fXYZ — اتركه فارغاً للإبقاء على الرمز المحفوظ |
| 27 | security | backup file does not contain the GitHub token or the API key | PASS | 128769 bytes, 8 entries, token inside: False, key inside: False |
| 28 | security | saved PDF does not contain the GitHub token or the API key | PASS | [False, False] |
| 29 | ocr | offline OCR reads digits and math symbols (numbers, %, /, =, -, decimals) | PASS | digits+symbols match 1.000; direction marks left: False |
| 30 | geometry | angle-measure labels sit inside the angle and never touch either arm (10°–170°, any turn) | PASS | 270 cases, 0 touching  |
| 31 | equation | every symbol-palette button gives an equation that lays out (both directions), none lost | PASS | 368 buttons; failing: 0 [] |
| 32 | equation | empty slots show a box in the preview only, never on the page | PASS | ink with box 375, without 302; empty root on the page 53.9 px wide (filled 73.2) |
| 33 | equation | Arabic equation: negative number written ٣− (minus on the right), exponent left of the base | PASS | ink height left half 27, right half 4 (digit left, minus right) |
| 34 | brand | app ids, names, storage keys and databases unchanged from build 22 | PASS | appId com.hameedalajja.safahat; storage keys kept 47/47; databases ['safahat-fonts', 'safahat-lib', 'safahat-library']; lost [] |
| 35 | brand | icon and splash files: right sizes, opaque where stores require it, transparent layers where needed | PASS | 10 files + 5 themed-icon layers + 4 manifest icons; problems: [] |
| 36 | brand | new identity in the app: navy chrome, gold save button, brand icon, opening screen (light and dark) | PASS | ["#0a1640", "#d9a441", "url(\"data:image/png;base64,iVB", "rgb(217, 164, 65)", "#0a1640"] |
| 37 | ink | pen strokes are never lost: system-cancelled stroke, slow small letter, small toothy handwriting next to a dot; real scribble still erases | PASS | {"cancelled_stroke_kept": 1, "slow_small_letter_kept": 1, "options_circle_opened": false, "small_teeth_and_dot_kept": "2/2", "real_scribble_erased_word": true} |
| 38 | ink | on-device pen measurement: starts, records pen events, reports, stops | PASS | 12 result rows; first: ['مدة القياس\t١٫٥ ث، ٣ ضربة قلم', 'أحداث القلم في الثانية أثناء الكتابة\t١٣٠'] |
| 39 | parity | zero feature loss: every mode, tool, catalogue tool, library tool, dialog, palette, storage key and database of build 22 is still there | PASS | 317 build-22 items checked; missing: [] |
| 40 | core | no JavaScript errors on the main page | PASS |  |
| 41 | core | no outside requests (offline) | PASS |  |
