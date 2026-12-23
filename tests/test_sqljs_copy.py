import os as _os
_os.chdir(_os.path.dirname(_os.path.abspath(__file__)))  # so relative paths work regardless of the CWD this test is invoked from

APP_PATH = _os.path.abspath(_os.path.join('..', 'dossiary.html'))  # tests/ sits alongside dossiary.html at the repo root
# The real sql.js 1.2.1 files, checksummed, from the dossiary-hub-backup checkout next to this one.
VENDOR = _os.path.abspath(_os.path.join('..', '..', 'dossiary-hub-backup', 'mac', 'vendor', 'sql.js-1.2.1'))

import asyncio, sys
sys.stdout.reconfigure(line_buffering=True)  # every line reaches a tee'd log, even before a crash
from playwright.async_api import async_playwright

# sql.js loads from cdnjs once and is then kept in IndexedDB: the first start
# downloads both files, a later start (same browser profile, CDN unreachable)
# uses the copy, a copy that no longer matches its checksums is not used, and a
# download that doesn't match is refused. The real sql.js runs here (no
# initSqlJs stub); cdnjs is answered from VENDOR, so no network is needed.
CDN = 'https://cdnjs.cloudflare.com/ajax/libs/sql.js/1.2.1/dist/'

async def main():
    if not _os.path.isfile(_os.path.join(VENDOR, 'sql-wasm.wasm')):
        print(f"SKIP: no sql.js files in {VENDOR}")
        return
    files = {name: open(_os.path.join(VENDOR, name), 'rb').read() for name in ('sql-wasm.js', 'sql-wasm.wasm')}
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        context = await browser.new_context()
        page = await context.new_page()
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        cdn = {'mode': 'serve', 'requests': 0}

        async def route_handler(route):
            url = route.request.url
            if url.startswith(CDN):
                cdn['requests'] += 1
                name = url[len(CDN):]
                if cdn['mode'] == 'offline' or name not in files:
                    await route.abort()
                elif cdn['mode'] == 'wrong':
                    await route.fulfill(body=files[name][:-1] + b'x', content_type='application/octet-stream')
                else:
                    await route.fulfill(body=files[name], content_type='application/javascript' if name.endswith('.js') else 'application/wasm')
            elif url.startswith('file://'):
                await route.continue_()
            else:
                await route.abort()
        await context.route('**/*', route_handler)
        # The shared stub, minus its initSqlJs (this test is about the real sql.js)
        # and its in-memory indexedDB, which a reload empties. In Chromium indexedDB
        # is an own property of window, so the real one is kept before the stub
        # replaces it and put back afterwards (deleting would leave none at all).
        await page.add_init_script("const __realIndexedDB = window.indexedDB;\n" + open('stub_studio2.js').read()
            + "\ndelete window.initSqlJs;\nObject.defineProperty(window, 'indexedDB', { configurable: true, writable: true, value: __realIndexedDB });")

        async def answer():
            return await page.evaluate("() => window.__DEBUG_sqlJsAnswer().then(v => v, e => 'error: ' + e.message)")

        def check(label, ok, result):
            print(f"{label}:", ok)
            if not ok:
                print(f"  (got {result!r}, {cdn['requests']} CDN requests)")

        await page.goto(f"file://{APP_PATH}")
        print("The real indexedDB is in place:", await page.evaluate("() => indexedDB instanceof IDBFactory"))
        print("No sql.js request when the page loads:", cdn['requests'] == 0)
        result = await answer()
        check("First start downloads sql.js and it runs", result == 42 and cdn['requests'] == 2, result)
        stored = await page.evaluate("""() => new Promise(resolve => {
            const req = indexedDB.open('dossiary-library-copies');
            req.onsuccess = () => { const g = req.result.transaction('libraries').objectStore('libraries').get('sql.js@1.2.1');
              g.onsuccess = () => resolve(g.result ? Object.keys(g.result.files).sort().join(',') : null); };
            req.onerror = () => resolve(null);
        })""")
        print("Both files are kept in IndexedDB:", stored == 'sql-wasm.js,sql-wasm.wasm')

        cdn.update(mode='offline', requests=0)
        await page.reload()
        result = await answer()
        check("Offline, the next start uses the copy", result == 42 and cdn['requests'] == 0, result)

        await page.evaluate("""() => new Promise((resolve, reject) => {
            const req = indexedDB.open('dossiary-library-copies');
            req.onsuccess = () => { const store = req.result.transaction('libraries', 'readwrite').objectStore('libraries');
              const g = store.get('sql.js@1.2.1');
              g.onsuccess = () => { const rec = g.result; if(!rec){ reject(new Error('no stored copy')); return; } const b = new Uint8Array(rec.files['sql-wasm.wasm']); b[100] ^= 1;
                store.put(rec).onsuccess = () => resolve(); }; };
            req.onerror = () => reject(req.error);
        })""")
        await page.reload()
        result = await answer()
        check("A changed copy is not used (offline: sql.js can't start)", str(result).startswith('error:') and cdn['requests'] >= 1, result)

        cdn.update(mode='wrong', requests=0)
        await page.reload()
        result = await answer()
        check("A download that doesn't match is refused", 'does not match' in str(result), result)

        cdn.update(mode='serve', requests=0)
        await page.reload()
        result = await answer()
        check("Online again, it downloads and runs", result == 42 and cdn['requests'] == 2, result)

        print("ERRORS:", errors)
        await browser.close()

asyncio.run(main())
