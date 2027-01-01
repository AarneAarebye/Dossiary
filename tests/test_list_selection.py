"""A list opens with a document selected: the one selected there last (kept in this browser), else the first one (1.81.0)."""
import os as _os
_os.chdir(_os.path.dirname(_os.path.abspath(__file__)))
APP_PATH = _os.path.abspath(_os.path.join('..', 'dossiary.html'))

import asyncio, json, sys
from playwright.async_api import async_playwright

def doc(id, review=0, deleted=0):
    day = f"2026-12-{id:02d}"
    return {"id": id, "title": f"Scan {id}", "category": None, "document_type": None, "date": day, "import_date": day,
            "notes": None, "ocr_text": None, "ocr_language": None, "file_path": f"files/{id}.pdf",
            "original_file_path": None, "created_at": day, "source": "captured", "source_legacy_id": None,
            "archived": 0, "needs_review": review, "deleted": deleted}

def seed(extra=()):
    return {"documents": [doc(1), doc(2, review=1), doc(3, review=1), doc(4), *extra], "tags": [], "document_tags": []}

async def main():
    failed = []
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))

        async def route_handler(route):
            url = route.request.url
            if 'sql-wasm.js' in url or 'tesseract' in url or 'jspdf' in url or 'pdf.js' in url:
                await route.fulfill(body="/* stubbed */", content_type='application/javascript')
            else:
                await route.continue_()
        await page.route('**/*', route_handler)
        await page.add_init_script(open('stub_studio2.js').read())

        async def open_library(data):
            await page.goto(f"file://{APP_PATH}")
            await page.wait_for_timeout(200)
            await page.evaluate(f"window.__TEST_ROOT = window.__makeSeededRoot({json.dumps(data)});")
            await page.click("#open-btn")
            await page.wait_for_timeout(400)

        async def check(name, want):
            rows = await page.evaluate("[...document.querySelectorAll('#doc-tbody tr.row-selected')].map(tr => tr.dataset.id)")
            panel = await page.inner_text('#detail-panel-body')
            ok = rows == want and all(f"Scan {i}" in panel for i in want) and await page.evaluate("document.querySelectorAll('.row-select-checkbox:checked').length") == 0
            print(f"{'PASS' if ok else 'FAIL'}: {name}: {rows}")
            if not ok: failed.append(name)

        async def view(v):
            await page.evaluate("v => document.querySelector(`[data-view=\"${v}\"]`).click()", v)
            await page.wait_for_timeout(200)

        await open_library(seed())
        await check("a library opens with its first document", ['4'])
        await view('inbox')
        await check("another view: its first document", ['3'])
        await page.click('#doc-tbody tr[data-id="2"]')
        await page.wait_for_timeout(150)
        await view('all')
        await check("nothing was chosen under All: still the first", ['4'])
        await page.click('#doc-tbody tr[data-id="1"]')
        await page.wait_for_timeout(150)
        await view('inbox')
        await check("back in the Inbox: the one chosen there", ['2'])
        await view('all')
        await check("back under All: the one chosen there", ['1'])
        await view('trash')
        await check("an empty list selects nothing", [])

        await open_library(seed())
        await check("remembered after the page was closed", ['1'])

        gone = seed(); gone["documents"] = [d for d in gone["documents"] if d["id"] != 1]
        await open_library(gone)
        await check("the remembered document is gone: the first one", ['4'])

        # The automatic choice isn't remembered: a newer document takes its place.
        await page.evaluate("localStorage.clear()")
        await open_library(seed())
        await view('inbox'); await view('all')
        await open_library(seed([doc(9)]))
        await check("a newer first document is selected", ['9'])

        # A click on the document that was selected by itself counts as a choice.
        await page.click('#doc-tbody tr[data-id="9"]')
        await open_library(seed([doc(9), doc(10)]))
        await check("a click on the selected document is remembered", ['9'])

        # A filter that hides the selected document doesn't select another one.
        await page.fill('#search', 'Scan 3')
        await page.wait_for_timeout(500)
        await check("a search selects nothing by itself", [])

        # The remembered document is scrolled into view.
        many = seed([doc(i) for i in range(5, 29)] + [dict(doc(1), id=i, title=f"Scan {i}", date="2020-01-01", import_date="2020-01-01") for i in range(100, 160)])
        await page.evaluate("localStorage.clear()")
        await open_library(many)
        await page.click('#doc-tbody tr[data-id="100"]')
        await open_library(many)
        seen = await page.evaluate("(() => { const r = document.querySelector('#doc-tbody tr.row-selected').getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight; })()")
        print(f"{'PASS' if seen else 'FAIL'}: scrolled into view")
        if not seen: failed.append("scroll")
        print('page errors:', errors)
        if errors: failed.append('errors')
        await browser.close()
    sys.exit(1 if failed else 0)

asyncio.run(main())
