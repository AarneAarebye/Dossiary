import os as _os
_os.chdir(_os.path.dirname(_os.path.abspath(__file__)))  # so relative paths (stub_studio2.js, ...) work regardless of the CWD this test is invoked from
APP_PATH = _os.path.abspath(_os.path.join('..', 'dossiary.html'))  # tests/ sits alongside dossiary.html at the repo root

import asyncio, ssl, sys, urllib.request
sys.stdout.reconfigure(line_buffering=True)  # every line reaches a tee'd log, even before a crash
from playwright.async_api import async_playwright

# jsPDF, pdf-lib, pdf.js and rtf.js load from their CDN once and are then kept
# in IndexedDB (1.75.0), like sql.js (test_sqljs_copy.py): the first use
# downloads them from the real CDNs, an offline page uses the copies -- each
# library is used for real, pdf.js through its worker started from the stored
# text -- and nothing is requested when the page loads. Needs a live network,
# like test_rtf_preview.py; prints SKIP and exits 0 when a CDN is unreachable.
PROBES = ['https://cdnjs.cloudflare.com/ajax/libs/pdf-lib/1.17.1/pdf-lib.min.js',
          'https://cdn.jsdelivr.net/npm/rtf.js@3.0.9/dist/WMFJS.bundle.min.js']
for url in PROBES:
    try:
        # reachability probe only: python.org builds often lack a CA bundle, so skip certificate checks here (the browser verifies the real load)
        urllib.request.urlopen(url, timeout=15, context=ssl._create_unverified_context()).read(10)
    except Exception as e:
        print(f"SKIP: {url} is not reachable from here ({e})")
        sys.exit(0)

CDN_HOSTS = ('https://cdnjs.cloudflare.com/', 'https://cdn.jsdelivr.net/')
STORED = ['jspdf@2.5.1', 'pdf-lib@1.17.1', 'pdf.js@2.6.347', 'rtf.js@3.0.9']
WORKING = {'pdfLib': True, 'pdfJsPages': 2, 'jsPdf': True, 'rtf': True}

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        context = await browser.new_context()
        page = await context.new_page()
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        cdn = {'offline': False, 'requests': []}

        async def route_handler(route):
            url = route.request.url
            if url.startswith(CDN_HOSTS):
                cdn['requests'].append(url)
                if cdn['offline']: await route.abort()
                else: await route.continue_()
            elif url.startswith(('file://', 'blob:', 'data:')):
                await route.continue_()
            else:
                await route.abort()
        await context.route('**/*', route_handler)
        # The shared stub, minus the fakes this test replaces with the real libraries,
        # and with the real indexedDB put back (the stub's in-memory one empties on a
        # reload; in Chromium indexedDB is an own property of window, so it is kept
        # before the stub replaces it).
        await page.add_init_script("const __realIndexedDB = window.indexedDB;\n" + open('stub_studio2.js').read()
            + "\ndelete window.jspdf; delete window.PDFLib; delete window.pdfjsLib;"
            + "\nObject.defineProperty(window, 'indexedDB', { configurable: true, writable: true, value: __realIndexedDB });")

        def check(label, ok, got):
            print(f"{label}:", ok)
            if not ok:
                print(f"  (got {got!r}, CDN requests: {cdn['requests']})")

        async def stored_ids():
            return await page.evaluate("""() => new Promise(resolve => {
                const req = indexedDB.open('dossiary-library-copies');
                req.onsuccess = () => { const db = req.result;
                  if(!db.objectStoreNames.contains('libraries')){ resolve([]); return; }
                  const k = db.transaction('libraries').objectStore('libraries').getAllKeys();
                  k.onsuccess = () => resolve(k.result.slice().sort()); };
                req.onerror = () => resolve(null);
            })""")

        await page.goto(f"file://{APP_PATH}")
        print("The real libraries, not the stub's:", await page.evaluate("() => indexedDB instanceof IDBFactory && !window.jspdf && !window.PDFLib && !window.pdfjsLib && !window.RTFJS"))
        check("No CDN request when the page loads", cdn['requests'] == [], cdn['requests'])

        result = await page.evaluate("() => window.__DEBUG_libsWork()")
        check("Online, all four libraries download and work (pdf.js reads 2 pages)", result == WORKING, result)
        ids = await stored_ids()
        check("All four are kept in IndexedDB", all(i in ids for i in STORED), ids)

        cdn.update(offline=True, requests=[])
        await page.reload()
        result = await page.evaluate("() => window.__DEBUG_libsWork()")
        check("Offline, all four work from the copies", result == WORKING, result)
        check("...without any CDN request", cdn['requests'] == [], cdn['requests'])

        print("ERRORS:", errors)
        await browser.close()

asyncio.run(main())
