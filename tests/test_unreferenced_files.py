import os, json, asyncio
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from playwright.async_api import async_playwright
APP = os.path.abspath('../dossiary.html')

def doc(i, title, **extra):
    d = {"id": i, "title": title, "category": None, "document_type": None, "date": "2026-03-01T00:00:00+00:00",
         "notes": None, "ocr_text": None, "ocr_language": None, "file_path": None, "original_file_path": None,
         "thumbnail_path": None, "created_at": "2026-03-01T00:00:00+00:00", "source": "captured",
         "source_legacy_id": None, "archived": 0, "needs_review": 0, "deleted": 0}
    d.update(extra)
    return d

SEED = {"documents": [doc(1, "Current", file_path="files/1_a.pdf"),
                      doc(2, "In the bin", file_path="files/2_b.pdf", deleted=1)], "tags": [], "document_tags": []}
FILES = {"files/1_a.pdf": "alpha", "files/1_a.txt": "search", "files/2_b.pdf": "bravo",
         "files/copy.pdf": "alpha", "files/sub/left.pdf": "left over", "files/new.pdf": "just made"}
RECENT = {"files/new.pdf"}

async def open_library(p, seed=SEED, files=FILES):
    browser = await p.chromium.launch()
    page = await browser.new_page(viewport={'width': 1440, 'height': 900})
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    async def route(r):
        if any(x in r.request.url for x in ('sql-wasm.js', 'tesseract', 'jspdf', 'pdf.js')):
            await r.fulfill(body="/* stubbed */", content_type='application/javascript')
        else:
            await r.continue_()
    await page.route('**/*', route)
    await page.add_init_script(open('stub_studio2.js').read())
    await page.goto(f"file://{APP}")
    await page.wait_for_timeout(200)
    await page.evaluate(f"window.__TEST_ROOT = window.__makeSeededRoot({json.dumps(seed)});")
    await page.evaluate("""async ([files, recent]) => {
        for(const [path, text] of Object.entries(files)){
            const parts = path.split('/'); let dir = window.__TEST_ROOT;
            for(const part of parts.slice(0, -1)) dir = await dir.getDirectoryHandle(part, { create: true });
            const h = await dir.getFileHandle(parts[parts.length - 1], { create: true });
            const w = await h.createWritable(); await w.write(new TextEncoder().encode(text)); await w.close();
            h.lastModified = recent.includes(path) ? Date.now() : Date.now() - 7200000;
        }
    }""", [files, list(RECENT)])
    await page.click("#open-btn")
    await page.wait_for_timeout(300)
    return browser, page, errors

async def run_check(page):
    await page.evaluate("document.getElementById('library-check-btn').click()")
    await page.wait_for_selector('#duplicates-list', state='visible')
    await page.wait_for_timeout(600)

async def paths(page):
    return await page.eval_on_selector_all('.unref-row', 'rows => rows.map(r => r.dataset.path)')

async def main():
    async with async_playwright() as p:
        browser, page, errors = await open_library(p)
        await run_check(page)
        print("lists what no document names:", await paths(page) == ["files/copy.pdf", "files/sub/left.pdf"])
        print("recent file counted:", "1" in await page.inner_text('#unref-too-recent'))
        print("duplicate marked:", "#1" in await page.inner_text('.unref-row[data-path="files/copy.pdf"]'))
        print("no add for a duplicate:", await page.locator('.unref-row[data-path="files/copy.pdf"] .unref-add').count() == 0)
        print("no empty-database warning:", await page.locator('#unref-warning').count() == 0)
        print("no page errors:", errors == [])
        await browser.close()

        browser, page, errors = await open_library(p, seed={"documents": [], "tags": [], "document_tags": []})
        await run_check(page)
        print("empty database warns:", await page.locator('#unref-warning').count() == 1)
        print("empty database has no remove all:", await page.locator('#unref-remove-all-btn').count() == 0)
        await browser.close()

asyncio.run(main())
