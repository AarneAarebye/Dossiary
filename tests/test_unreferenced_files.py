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

async def open_library(p, seed=SEED, files=FILES, broken=None):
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
    if broken:
        await page.evaluate("""async (path) => {
            const parts = path.split('/'); let dir = window.__TEST_ROOT;
            for(const part of parts.slice(0, -1)) dir = await dir.getDirectoryHandle(part);
            const h = await dir.getFileHandle(parts[parts.length - 1]);
            h.getFile = async () => { throw new Error('unreadable'); };
        }""", broken)
    await page.add_script_tag(content="""
        window.__opens = []; window.__downloads = []; window.__blobTypes = [];
        window.open = (url, target, feat) => { const tab = { location: { href: '' }, opener: 'set', close(){} }; window.__opens.push({ url, tab }); return tab; };
        const realCreate = URL.createObjectURL.bind(URL);
        URL.createObjectURL = (o) => { window.__blobTypes.push(o.type); return realCreate(o); };
        HTMLAnchorElement.prototype.click = function(){ if(this.download) window.__downloads.push({ name: this.download }); };
    """)
    await page.click("#open-btn")
    await page.wait_for_timeout(300)
    return browser, page, errors

async def run_check(page):
    await page.evaluate("document.getElementById('library-check-btn').click()")
    await page.wait_for_selector('#duplicates-list', state='visible')
    await page.wait_for_timeout(600)

async def result_text(page):
    return await page.evaluate("document.getElementById('unref-result')?.textContent.trim() ?? ''")

async def paths(page):
    return await page.eval_on_selector_all('.unref-row', 'rows => rows.map(r => r.dataset.path)')

async def main():
    async with async_playwright() as p:
        browser, page, errors = await open_library(p)
        await run_check(page)
        print("lists what no document names:", await paths(page) == ["files/copy.pdf", "files/sub/left.pdf"])
        print("recent file counted:", (await page.inner_text('#unref-too-recent')).strip() == "Recently changed files left out: 1.")
        print("duplicate marked:", "#1" in await page.inner_text('.unref-row[data-path="files/copy.pdf"]'))
        print("no add for a duplicate:", await page.locator('.unref-row[data-path="files/copy.pdf"] .unref-add').count() == 0)
        print("no empty-database warning:", await page.locator('#unref-warning').count() == 0)
        print("no page errors:", errors == [])
        await browser.close()

        files2 = {"files/1_a.pdf": "alpha", "files/z.html": "<script>1</script>", "files/y.pdf": "%PDF", "files/x.txt": "text", "files/x.constructor": "c", "files/pdf": "p",
                  'files/x"><img src=x onerror=window.__pwned=1>.pdf': "evil"}
        browser, page, errors = await open_library(p, files=files2)
        await run_check(page)
        async def click_open(name):
            await page.evaluate("() => { window.__opens = []; window.__downloads = []; window.__blobTypes = []; }")
            await page.evaluate("n => [...document.querySelectorAll('.unref-row')].find(r => r.dataset.path === n).querySelector('.unref-open').click()", name)
            await page.wait_for_timeout(300)
            return await page.evaluate("() => ({ opens: window.__opens.length, downloads: window.__downloads, types: window.__blobTypes, opener: window.__opens[0] ? window.__opens[0].tab.opener : null, href: window.__opens[0] ? window.__opens[0].tab.location.href : null })")
        r = await click_open("files/z.html")
        print("html leftover downloads, no tab:", r["opens"] == 0 and r["downloads"] == [{"name": "z.html"}] and r["types"] == ["application/octet-stream"])
        r = await click_open("files/y.pdf")
        print("pdf leftover opens a tab with application/pdf:", r["opens"] == 1 and r["types"] == ["application/pdf"] and r["downloads"] == [] and r["href"].startswith("blob:"))
        print("tab has no opener:", r["opener"] is None)
        r = await click_open("files/x.txt")
        print("txt leftover is text/plain:", r["types"] == ["text/plain;charset=utf-8"] and r["opens"] == 1)
        for n in ("files/x.constructor", "files/pdf"):
            r = await click_open(n)
            print(f"{n} downloads as octet-stream, no tab:", r["opens"] == 0 and r["types"] == ["application/octet-stream"] and len(r["downloads"]) == 1)
        names = await page.eval_on_selector_all('.unref-row', 'rows => rows.map(r => r.dataset.path)')
        print("hostile name shown as text:", 'files/x"><img src=x onerror=window.__pwned=1>.pdf' in names and await page.locator('#unreferenced-section img').count() == 0)
        print("no script ran from the name:", await page.evaluate("window.__pwned") is None)
        print("no page errors (files):", errors == [])
        await browser.close()

        browser, page, errors = await open_library(p, broken="files/sub/left.pdf")
        await run_check(page)
        print("unreadable folder says so:", await page.locator('#unref-unreadable').count() == 1)
        print("unreadable folder lists nothing:", await page.locator('.unref-row').count() == 0 and await page.locator('#unref-remove-all-btn').count() == 0)
        await browser.close()

        browser, page, errors = await open_library(p, seed={"documents": [], "tags": [], "document_tags": []})
        await run_check(page)
        print("empty database warns:", await page.locator('#unref-warning').count() == 1)
        print("empty database has no remove all:", await page.locator('#unref-remove-all-btn').count() == 0)
        await browser.close()

        # === Actions: remove, remove all, add ===
        browser, page, errors = await open_library(p)
        answer = {'accept': False}
        async def on_dialog(d): await (d.accept() if answer['accept'] else d.dismiss())
        page.on("dialog", lambda d: asyncio.ensure_future(on_dialog(d)))
        await run_check(page)
        text = "async (path) => { const parts = path.split('/'); let dir = window.__TEST_ROOT; for(const x of parts.slice(0,-1)){ const c = dir._children.get(x); if(!c) return null; dir = c; } const h = dir._children.get(parts.at(-1)); return h ? await (await h.getFile()).text() : null; }"
        await page.click('#unref-remove-all-btn'); await page.wait_for_timeout(300)
        print("declined keeps the files:", await page.evaluate(text, "files/copy.pdf") == "alpha")

        await page.click('.unref-row[data-path="files/sub/left.pdf"] .unref-add'); await page.wait_for_timeout(800)
        print("add takes the leftover away:", await page.evaluate(text, "files/sub/left.pdf") is None)
        print("add says where the leftover went:", (await result_text(page)).startswith("Removed: 1. Moved to .removed/"))
        print("emptied folder removed:", await page.evaluate("!window.__TEST_ROOT._children.get('files')._children.has('sub')"))
        titles = await page.evaluate("() => JSON.parse(new TextDecoder().decode(window.__TEST_ROOT._children.get('library.sqlite')._bytes)).documents.map(d => d.title)")
        print("added as a document:", "left" in titles)

        await page.evaluate("async () => { const h = window.__TEST_ROOT._children.get('files')._children.get('copy.pdf'); h.lastModified -= 1000; }")
        await page.click('.unref-row[data-path="files/copy.pdf"] .unref-remove'); await page.wait_for_timeout(500)
        print("changed since listing stays:", await page.evaluate(text, "files/copy.pdf") == "alpha")
        print("changed file named in the message:", "files/copy.pdf" in await result_text(page))

        answer['accept'] = True
        await run_check(page)
        await page.click('#unref-remove-all-btn'); await page.wait_for_timeout(600)
        print("removed from files/:", await page.evaluate(text, "files/copy.pdf") is None)
        folder = await page.evaluate("[...window.__TEST_ROOT._children.get('.removed')._children.keys()].at(-1)")
        print("set aside with its path:", folder.endswith('-unreferenced') and await page.evaluate(text, f".removed/{folder}/files/copy.pdf") == "alpha")
        print("documents' files stay:", await page.evaluate(text, "files/1_a.pdf") == "alpha" and await page.evaluate(text, "files/2_b.pdf") == "bravo")
        print("no page errors:", errors == [])
        await browser.close()

        # .removed can't be created: everything stays, the message names it, no button stays disabled
        browser, page, errors = await open_library(p)
        page.on("dialog", lambda d: asyncio.ensure_future(d.accept()))
        await run_check(page)
        await page.evaluate("""() => { const root = window.__TEST_ROOT, real = root.getDirectoryHandle.bind(root);
            root.getDirectoryHandle = (n, o) => n === '.removed' ? Promise.reject(new Error('read-only volume')) : real(n, o); }""")
        await page.click('#unref-remove-all-btn'); await page.wait_for_timeout(600)
        print("no .removed: files stay:", await page.evaluate(text, "files/copy.pdf") == "alpha" and await page.evaluate(text, "files/sub/left.pdf") == "left over")
        msg = await result_text(page)
        print("no .removed: message names what was left:", msg.startswith("Left in place:") and "files/copy.pdf" in msg and "files/sub/left.pdf" in msg, msg)
        print("no .removed: list is fresh and enabled:", await paths(page) == ["files/copy.pdf", "files/sub/left.pdf"]
              and await page.locator('#unreferenced-section button:disabled').count() == 0)
        await page.click('.unref-row[data-path="files/sub/left.pdf"] .unref-remove'); await page.wait_for_timeout(500)
        print("no .removed: single Remove leaves it too:", await page.evaluate(text, "files/sub/left.pdf") == "left over"
              and "files/sub/left.pdf" in await result_text(page))
        print("no .removed: no page errors:", errors == [])
        await browser.close()

        # Add saved the document, but the leftover can't be moved: it is named, not an empty message
        browser, page, errors = await open_library(p)
        await run_check(page)
        await page.evaluate("""() => { const sub = window.__TEST_ROOT._children.get('files')._children.get('sub');
            sub.removeEntry = async () => { throw new Error('locked'); }; }""")
        await page.click('.unref-row[data-path="files/sub/left.pdf"] .unref-add'); await page.wait_for_timeout(800)
        titles = await page.evaluate("() => JSON.parse(new TextDecoder().decode(window.__TEST_ROOT._children.get('library.sqlite')._bytes)).documents.map(d => d.title)")
        msg = await result_text(page)
        print("add + stuck leftover: document saved:", "left" in titles)
        print("add + stuck leftover: names the file:", msg == "Left in place: files/sub/left.pdf", msg)
        print("add + stuck leftover: file still there, copy in .removed:", await page.evaluate(text, "files/sub/left.pdf") == "left over"
              and await page.evaluate("[...window.__TEST_ROOT._children.get('.removed')._children.keys()].length") == 1)
        print("add + stuck leftover: no page errors:", errors == [])
        await browser.close()

        # Add of an exact duplicate: nothing is written, the file stays, the message says so
        browser, page, errors = await open_library(p)
        await run_check(page)
        out = await page.evaluate("""async () => {
            const f = (await window.__DEBUG_unreferenced.scan()).files.find(x => x.path === 'files/copy.pdf');
            const before = window.__DEBUG_unreferenced.docs().length;
            return { outcome: await window.__DEBUG_unreferenced.add(f), before, after: window.__DEBUG_unreferenced.docs().length }; }""")
        print("duplicate add: outcome and no new document:", out["outcome"]["outcome"] == "duplicate" and out["before"] == out["after"], out)
        print("duplicate add: file stays:", await page.evaluate(text, "files/copy.pdf") == "alpha"
              and await page.evaluate("!window.__TEST_ROOT._children.has('.removed')"))
        print("duplicate add: no page errors:", errors == [])
        await browser.close()

        # A document names the file by the time of removal: it stays
        browser, page, errors = await open_library(p)
        await run_check(page)
        await page.evaluate("window.__DEBUG_unreferenced.docs()[0].original_file_path = 'files/copy.pdf'")
        await page.click('.unref-row[data-path="files/copy.pdf"] .unref-remove'); await page.wait_for_timeout(500)
        print("named by removal time: file stays:", await page.evaluate(text, "files/copy.pdf") == "alpha"
              and await page.evaluate("(window.__TEST_ROOT._children.get('.removed')?._children.size || 0) === 0"))
        print("named by removal time: said so and no longer listed:", "files/copy.pdf" in await result_text(page)
              and "files/copy.pdf" not in await paths(page))
        await browser.close()

        # Add never writes over a file: ids already used by files on disk are skipped (unsynced library)
        import hashlib
        files3 = dict(FILES); files3["files/3_left.pdf"] = "OTHER CONTENT"; files3["files/3_left.txt"] = "SEARCH TEXT"
        browser, page, errors = await open_library(p, files=files3)
        await run_check(page)
        await page.click('.unref-row[data-path="files/sub/left.pdf"] .unref-add'); await page.wait_for_timeout(900)
        ids = await page.evaluate("window.__DEBUG_unreferenced.docs().map(d => d.id)")
        print("add skips ids taken by files on disk:", 3 not in ids and len(ids) == 3, ids)
        print("add leaves the other files alone:", await page.evaluate(text, "files/3_left.pdf") == "OTHER CONTENT"
              and await page.evaluate(text, "files/3_left.txt") == "SEARCH TEXT")
        print("add wrote its own file:", await page.evaluate(text, f"files/{max(ids)}_left.pdf") == "left over")
        print("add collision: no page errors:", errors == [])
        await browser.close()

        # A document that names the leftover on disk, saved after the page loaded: Remove keeps it
        browser, page, errors = await open_library(p)
        await run_check(page)
        await page.evaluate("""() => { const h = window.__TEST_ROOT._children.get('library.sqlite');
            const t = JSON.parse(new TextDecoder().decode(h._bytes));
            t.documents.push({ id: 9, title: 'Elsewhere', file_path: 'files/sub/left.pdf', original_file_path: null, deleted: 0 });
            h._bytes = new TextEncoder().encode(JSON.stringify(t)); h.lastModified = Date.now(); }""")
        await page.click('.unref-row[data-path="files/sub/left.pdf"] .unref-remove'); await page.wait_for_timeout(600)
        print("named on disk since loading: file stays:", await page.evaluate(text, "files/sub/left.pdf") == "left over"
              and "files/sub/left.pdf" in await result_text(page))
        await browser.close()

        # library.sqlite unreadable: nothing moves
        browser, page, errors = await open_library(p)
        await run_check(page)
        await page.evaluate("() => { window.__TEST_ROOT._children.get('library.sqlite').getFile = async () => { throw new Error('gone'); }; }")
        await page.click('.unref-row[data-path="files/sub/left.pdf"] .unref-remove'); await page.wait_for_timeout(600)
        print("database unreadable: file stays:", await page.evaluate(text, "files/sub/left.pdf") == "left over"
              and "files/sub/left.pdf" in await result_text(page))
        await browser.close()

        # The library is switched while Remove all runs: nothing is moved into or out of the wrong library
        browser, page, errors = await open_library(p)
        await run_check(page)
        await page.evaluate("""async () => {
            window.__ROOT_A = window.__TEST_ROOT;
            const r = await window.__DEBUG_unreferenced.scan();
            let release; const gate = new Promise(res => { release = res; });
            window.__release = release;
            for(const f of r.files){ const real = f.handle.getFile.bind(f.handle); f.handle.getFile = async () => { await gate; return real(); }; }
            window.__run = window.__DEBUG_unreferenced.setAside(r.files);
        }""")
        await page.wait_for_timeout(200)
        await page.evaluate("() => { window.__TEST_ROOT = window.__makeSeededRoot({ documents: [], tags: [], document_tags: [] }); }")
        await page.evaluate("document.getElementById('modal-root')?.replaceChildren?.()")
        await page.evaluate("document.getElementById('reload-btn').click()"); await page.wait_for_timeout(500)
        await page.evaluate("document.getElementById('open-btn').click()"); await page.wait_for_timeout(600)
        await page.evaluate("window.__release()")
        res = await page.evaluate("window.__run")
        print("switched library: nothing removed, all left:", res["removed"] == 0 and sorted(res["left"]) == ["files/copy.pdf", "files/sub/left.pdf"], res)
        print("switched library: library A untouched:", await page.evaluate("""async () => { const a = window.__ROOT_A._children.get('files');
            const rm = window.__ROOT_A._children.get('.removed');
            return a._children.has('copy.pdf') && a._children.get('sub')._children.has('left.pdf') && (!rm || [...rm._children.values()].every(d => d._children.size === 0)); }"""))
        print("switched library: library B untouched:", await page.evaluate("!window.__TEST_ROOT._children.has('.removed') && !window.__TEST_ROOT._children.has('files') || window.__TEST_ROOT._children.get('files')._children.size === 0"))
        print("switched library: no page errors:", errors == [], errors)
        await browser.close()

        # A leftover original: Add reuses the file as the document's original, nothing to move, no error
        sha = hashlib.sha256(b"original bytes").hexdigest()
        files4 = dict(FILES); files4[f"files/{sha}/scan.pdf"] = "original bytes"
        browser, page, errors = await open_library(p, files=files4)
        await run_check(page)
        await page.click(f'.unref-row[data-path="files/{sha}/scan.pdf"] .unref-add'); await page.wait_for_timeout(900)
        orig = await page.evaluate("window.__DEBUG_unreferenced.docs().map(d => d.original_file_path)")
        print("leftover original: becomes the new document's original:", f"files/{sha}/scan.pdf" in orig, orig)
        print("leftover original: file stays:", await page.evaluate(text, f"files/{sha}/scan.pdf") == "original bytes")
        print("leftover original: no message at all:", await result_text(page) == "", await result_text(page))
        print("leftover original: no longer listed:", f"files/{sha}/scan.pdf" not in await paths(page))
        await browser.close()

        # The save throws during Add: the document is in memory, the leftover stays, the message says what is true
        browser, page, errors = await open_library(p)
        await run_check(page)
        rows_before = int(await page.inner_text('#stats .stat b >> nth=0'))
        await page.evaluate("() => { window.__TEST_ROOT._children.get('library.sqlite').createWritable = async () => { throw new Error('disk full'); }; }")
        await page.click('.unref-row[data-path="files/sub/left.pdf"] .unref-add'); await page.wait_for_timeout(900)
        msg = await result_text(page)
        print("save fails: leftover stays:", await page.evaluate(text, "files/sub/left.pdf") == "left over")
        print("save fails: message says it was not saved:", msg == "Could not save “library.sqlite”: disk full", msg)
        rows_after = int(await page.inner_text('#stats .stat b >> nth=0'))
        print("save fails: list redrawn with the new document:", rows_after == rows_before + 1
              and await page.evaluate("window.__DEBUG_unreferenced.docs().length") == 3, rows_before, rows_after)
        print("save fails: no page errors:", errors == [], errors)
        await browser.close()

        # Add with the document not written to disk (kept aside): the leftover stays
        browser, page, errors = await open_library(p)
        await run_check(page)
        out = await page.evaluate("""async () => {
            const f = (await window.__DEBUG_unreferenced.scan()).files.find(x => x.path === 'files/sub/left.pdf');
            return await window.__DEBUG_unreferenced.add(f, async () => ({ id: 99, title: 'x', skippedDuplicate: false, saved: false })); }""")
        print("not saved: add fails:", out["outcome"] == "failed", out)
        print("not saved: leftover stays:", await page.evaluate(text, "files/sub/left.pdf") == "left over"
              and await page.evaluate("!window.__TEST_ROOT._children.has('.removed')"))
        await browser.close()

asyncio.run(main())
