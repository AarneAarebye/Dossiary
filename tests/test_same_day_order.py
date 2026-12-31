"""Documents with equal dates (`date` holds only the day): the newest one (highest id) comes first (1.80.0)."""
import os as _os
_os.chdir(_os.path.dirname(_os.path.abspath(__file__)))
APP_PATH = _os.path.abspath(_os.path.join('..', 'dossiary.html'))

import asyncio, json, sys
from playwright.async_api import async_playwright

def doc(id, day):
    return {"id": id, "title": f"Scan {id}", "category": None, "document_type": None, "date": day, "import_date": day,
            "notes": None, "ocr_text": None, "ocr_language": None, "file_path": f"files/{id}.pdf",
            "original_file_path": None, "created_at": day, "source": "captured", "source_legacy_id": None,
            "archived": 0, "needs_review": 0, "deleted": 0}

SEED = {"documents": [doc(1, "2026-12-30"), doc(2, "2026-12-31"), doc(3, "2026-12-31")], "tags": [], "document_tags": []}

async def main():
    failed = []
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()

        async def route_handler(route):
            url = route.request.url
            if 'sql-wasm.js' in url or 'tesseract' in url or 'jspdf' in url or 'pdf.js' in url:
                await route.fulfill(body="/* stubbed */", content_type='application/javascript')
            else:
                await route.continue_()
        await page.route('**/*', route_handler)
        await page.add_init_script(open('stub_studio2.js').read())
        await page.goto(f"file://{APP_PATH}")
        await page.wait_for_timeout(200)
        await page.evaluate(f"window.__TEST_ROOT = window.__makeSeededRoot({json.dumps(SEED)});")
        await page.click("#open-btn")
        await page.wait_for_timeout(300)

        async def check(name, want):
            got = await page.evaluate("Array.from(document.querySelectorAll('#doc-tbody tr')).map(tr => tr.dataset.id)")
            print(f"{'PASS' if got == want else 'FAIL'}: {name}: {got}")
            if got != want: failed.append(name)

        await check("Date Added, newest first", ['3', '2', '1'])
        await page.click('th[data-key="import_date"]')
        await page.wait_for_timeout(150)
        await check("Date Added, oldest first", ['1', '2', '3'])
        await page.click('th[data-key="date"]')
        await page.wait_for_timeout(150)
        await check("Date, newest first", ['3', '2', '1'])
        await page.click('th[data-key="date"]')
        await page.wait_for_timeout(150)
        await check("Date, oldest first", ['1', '2', '3'])
        await browser.close()
    sys.exit(1 if failed else 0)

asyncio.run(main())
