"""Build a local test site from src/safahat.html the same way scripts/build-www.mjs --web does,
reusing the libraries, fonts, OCR files and native-shim.js already built into app/ (no npm, no network).
Adds a test hook (window.__t) only to tests/site/index-qa.html; tests/site/index.html is the plain build.
Usage: python3 tests/build_test_site.py [--check]   (--check: prove the build of the baseline equals app/index.html)"""
import re, shutil, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP, OUT = os.path.join(ROOT, 'app'), os.environ.get('SAFAHAT_SITE_OUT') or os.path.join(ROOT, 'tests', 'site')
LIBS = {'pdf.js/3.11.174/pdf.min.js': 'pdf.min.js', 'pdf.js/3.11.174/pdf.worker.min.js': 'pdf.worker.min.js',
        'pdf-lib/1.17.1/pdf-lib.min.js': 'pdf-lib.min.js', 'jszip/3.10.1/jszip.min.js': 'jszip.min.js',
        'xlsx/0.18.5/xlsx.full.min.js': 'xlsx.full.min.js', 'pptxgenjs/3.12.0/pptxgen.bundle.js': 'pptxgen.bundle.js'}
def transform(html, app_html):
    for k, v in LIBS.items(): html = html.replace('https://cdnjs.cloudflare.com/ajax/libs/' + k, 'lib/' + v)
    html = re.sub(r'<link rel="preconnect" href="https://cdnjs\.cloudflare\.com"[^>]*>\n?', '', html)
    assert 'https://cdnjs.cloudflare.com' not in html, 'unmapped CDN URL'
    font_links = ''.join(m + '\n' for m in re.findall(r'<link rel="stylesheet" href="fonts/[^"]+">', app_html))
    html = re.sub(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com/css2\?family=Amiri[^"]*">', lambda m: font_links, html, count=1)
    html = html.replace('<script src="lib/pdf.min.js"></script>', '<script>window.SAFAHAT_OCR_BASE="lib/tesseract/";</script>\n<script src="lib/pdf.min.js"></script>', 1)
    html = html.replace('<script src="lib/pdf.min.js"></script>', '<script src="native-shim.js"></script>\n<script src="lib/pdf.min.js"></script>', 1)
    return html
def split_app(app_html):
    i = app_html.index('<title>'); j = app_html.rindex('</body>')
    return app_html[:i], app_html[j:]
def hook(html):
    i = html.find('<script>\n(function(){\n"use strict";'); j = html.find('</script>', i); body = html[i:j]; k = body.rfind('})()')
    names = {'S': 'S', 'setTab': 'setTab', 'setTool': 'setTool', 'guideSheet': 'guideSheet', 'closeSheet': 'closeSheet', 'buildPdf': 'buildPdf',
             'setAppLanguage': 'setAppLanguage', 'undo': 'doUndo', 'pdfjs': 'pdfjs', 'drawA': 'drawA', 'langTranslate': 'langTranslate',
             'runLocalOcr': 'runLocalOcr', 'nlGet': 'nlGet', 'nlFmt': 'nlFmt', 'tblWrap': 'tblWrap', 'compressBytes': 'compressBytes', 'byId': 'byId',
             'openSheet': 'openSheet', 'itemSheet': 'itemSheet', 'tableSheet': 'tableSheet', 'mathLayout': 'mathLayout', 'secretGet': 'secretGet', 'secretSet': 'secretSet', 'signNum': 'signNum', 'nlNum': 'nlNum', 'runTool': 'runTool', 'printDoc': 'printDoc', 'saveFile': 'saveFile', 'pageText': 'pageText', 'compressBytes2': 'compressBytes', 'ocrClean': 'ocrClean', 'angLabDist': 'angLabDist', 'boxExt': 'boxExt', 'drawResult': 'drawResult', 'SYM_TABS': 'SYM_TABS', 'drawOverlay': 'drawOverlay', 'saveProject': 'saveProject', 'views': 'views', 'mParse': 'mParse', 'ghSetupSheet': 'ghSetupSheet', 'buildBackupZip': 'buildBackupZip'}
    h = '\ntry{window.__t={' + ','.join(f'get {a}(){{return typeof {b}!=="undefined"?{b}:undefined}}' for a, b in names.items()) + '};}catch(e){}\n'
    return html[:i] + body[:k] + h + body[k:] + html[j:]
def main():
    app_html = open(os.path.join(APP, 'index.html'), encoding='utf8').read()
    head, tail = split_app(app_html)
    src = open(os.environ.get('SAFAHAT_SRC') or os.path.join(ROOT, 'src', 'safahat.html'), encoding='utf8').read()
    page = head + transform(src, app_html) + '\n' + tail
    if '--check' in sys.argv:
        print('baseline build identical to app/index.html:', page == app_html); return
    # what scripts/build-www.mjs --web now puts in the head, and the web/ icons it copies (app/ holds the last published build)
    page = page.replace('<meta name="theme-color" content="#0f1b1e">', '<meta name="theme-color" content="#0a1640">', 1)
    page = page.replace('<link rel="icon" type="image/png" href="icon-192.png">', '<link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png">\n<link rel="icon" type="image/png" sizes="192x192" href="icon-192.png">', 1)
    if os.path.exists(OUT): shutil.rmtree(OUT)
    shutil.copytree(APP, OUT)
    for f in os.listdir(os.path.join(ROOT, 'web')): shutil.copyfile(os.path.join(ROOT, 'web', f), os.path.join(OUT, f))
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf8').write(page)
    open(os.path.join(OUT, 'index-qa.html'), 'w', encoding='utf8').write(hook(page))
    print('test site:', OUT)
if __name__ == '__main__': main()
