import os, re, json, asyncio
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
        if any(x in r.request.url for x in ('sql-wasm.js', 'tesseract', 'jspdf', 'pdf.js', 'pdf-lib')):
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

async def drop(page, name, content):
    await page.evaluate("""([name, content]) => {
        const dt = new DataTransfer(); dt.items.add(new File([content], name, { type: 'text/plain' }));
        document.dispatchEvent(new DragEvent('drop', { bubbles: true, cancelable: true, dataTransfer: dt })); }""", [name, content])
    await page.wait_for_timeout(600)

async def paths(page):
    return await page.eval_on_selector_all('.unref-row', 'rows => rows.map(r => r.dataset.path)')

async def main():
    async with async_playwright() as p:
        browser, page, errors = await open_library(p)
        await run_check(page)
        print("lists what no document names:", await paths(page) == ["files/copy.pdf", "files/sub/left.pdf"])
        print("recent file counted:", (await page.inner_text('#unref-too-recent')).strip() == "Recently changed files skipped: 1.")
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
        msg = await result_text(page)
        print("add says it was added, then where the leftover went:", msg.startswith('Added "left" as #3 for review. Moved 1 file to .removed/'), msg)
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
        print("add + stuck leftover: names the file:", msg == 'Added "left" as #3 for review. Left in place: files/sub/left.pdf', msg)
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
        print("switched library: library B has no .removed:", await page.evaluate("!window.__TEST_ROOT._children.has('.removed')"))
        print("switched library: library B has no files:", await page.evaluate("(window.__TEST_ROOT._children.get('files')?._children.size || 0) === 0"))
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
        print("leftover original: says only that it was added:", await result_text(page) == 'Added "scan" as #3 for review.', await result_text(page))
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

        # Add with a database on disk that names the file since the page loaded: nothing is added or written
        DISK = "() => new TextDecoder().decode(window.__TEST_ROOT._children.get('library.sqlite')._bytes)"
        NAME_ON_DISK = """() => { const h = window.__TEST_ROOT._children.get('library.sqlite');
            const t = JSON.parse(new TextDecoder().decode(h._bytes));
            t.documents.push({ id: 9, title: 'Elsewhere', file_path: 'files/sub/left.pdf', original_file_path: null, deleted: 0 });
            h._bytes = new TextEncoder().encode(JSON.stringify(t)); h.lastModified = Date.now(); }"""
        browser, page, errors = await open_library(p)
        await run_check(page)
        await page.evaluate(NAME_ON_DISK)
        disk_before = await page.evaluate(DISK)
        await page.click('.unref-row[data-path="files/sub/left.pdf"] .unref-add'); await page.wait_for_timeout(800)
        print("add, named on disk since loading: database unchanged:", await page.evaluate(DISK) == disk_before)
        print("add, named on disk since loading: file stays:", await page.evaluate(text, "files/sub/left.pdf") == "left over"
              and await page.evaluate("!window.__TEST_ROOT._children.has('.removed')"))
        print("add, named on disk since loading: no new document:", await page.evaluate("window.__DEBUG_unreferenced.docs().length") == 2)
        msg = await result_text(page)
        print("add, named on disk since loading: says so:", msg == "Left in place: files/sub/left.pdf", msg)
        print("add, named on disk since loading: no longer listed:", await paths(page) == ["files/copy.pdf"])
        print("add, named on disk since loading: no page errors:", errors == [], errors)
        await browser.close()

        # The list itself: a file only the database on disk names isn't listed
        # (hashes known: the check itself saves nothing)
        hashed = {**SEED, "documents": [{**d, "file_hash": f"h{d['id']}", "text_checked": 1} for d in SEED["documents"]]}
        browser, page, errors = await open_library(p, seed=hashed)
        await page.evaluate(NAME_ON_DISK)
        await run_check(page)
        print("scan counts the names on disk:", await paths(page) == ["files/copy.pdf"], await paths(page))
        await browser.close()

        # Library check saves fingerprints; in a stale tab that save leaves a row another tab added alone (1.78.3), and
        # its file is never offered: (a) no document has a fingerprint yet, (b) one can't get any, so every check saves again.
        LEFT = "files/sub/left.pdf"
        ROW_ON_DISK = "() => JSON.parse(new TextDecoder().decode(window.__TEST_ROOT._children.get('library.sqlite')._bytes)).documents.some(d => d.id === 9)"
        no_file = {**hashed, "documents": hashed["documents"] + [doc(3, "No file")]}
        for label, seed in (("(a) no fingerprints", SEED), ("(b) a document without a file", no_file)):
            browser, page, errors = await open_library(p, seed=seed)
            stale = await page.evaluate("async () => { window.__STALE = (await window.__DEBUG_unreferenced.scan()).files.find(f => f.path === 'files/sub/left.pdf'); return !!window.__STALE; }")
            await page.evaluate(NAME_ON_DISK)
            await run_check(page)
            print(f"{label}: the check's save leaves the row on disk:", stale and await page.evaluate(ROW_ON_DISK))
            print(f"{label}: its file isn't listed:", await paths(page) == ["files/copy.pdf"], await paths(page))
            await page.evaluate("() => document.getElementById('modal-close-btn').click()")
            await run_check(page)
            print(f"{label}: nor when the check opens again:", await paths(page) == ["files/copy.pdf"], await paths(page))
            # a list from before: Add and Remove refuse as well
            count = await page.evaluate("window.__DEBUG_unreferenced.docs().length")
            out = await page.evaluate("window.__DEBUG_unreferenced.add(window.__STALE)")
            print(f"{label}: Add from an older list adds nothing:", out["outcome"] == "left" and await page.evaluate("window.__DEBUG_unreferenced.docs().length") == count, out)
            out = await page.evaluate("window.__DEBUG_unreferenced.setAside([window.__STALE])")
            print(f"{label}: Remove from an older list leaves it:", out["removed"] == 0 and await page.evaluate(text, LEFT) == "left over", out)
            # the same folder opened again in this page still knows it, another library doesn't
            async def reopen():
                await page.evaluate("() => { document.getElementById('modal-root').replaceChildren(); document.getElementById('reload-btn').click(); }"); await page.wait_for_timeout(500)
                await page.evaluate("document.getElementById('open-btn').click()"); await page.wait_for_timeout(600)
                await run_check(page)
            await reopen()
            print(f"{label}: nor after opening the folder again:", await paths(page) == ["files/copy.pdf"], await paths(page))
            await page.evaluate("""async (seed) => { const r = window.__makeSeededRoot(seed); window.__TEST_ROOT = r;
                const d = await (await r.getDirectoryHandle('files')).getDirectoryHandle('sub', { create: true });
                const h = await d.getFileHandle('left.pdf', { create: true }); const w = await h.createWritable();
                await w.write(new TextEncoder().encode('B')); await w.close(); h.lastModified = Date.now() - 7200000; }""", seed)
            await reopen()
            print(f"{label}: another library's own leftover is listed:", await paths(page) == [LEFT], await paths(page))
            print(f"{label}: no page errors:", errors == [], errors)
            await browser.close()

        # An Add after another tab added a row: the row stays, its file isn't offered, and the Add waits for a fresh check
        browser, page, errors = await open_library(p, files={**FILES, "files/other.pdf": "other leftover"})
        await run_check(page)
        await page.evaluate(NAME_ON_DISK)
        await page.click('.unref-row[data-path="files/other.pdf"] .unref-add'); await page.wait_for_timeout(900)
        print("another file's Add leaves the row on disk, its file isn't listed:", await page.evaluate(ROW_ON_DISK)
              and await paths(page) == ["files/copy.pdf", "files/other.pdf"], await paths(page))
        await browser.close()

        # The names can't be read when the check opens (its first read), and it saves: the row stays on disk, the check shows its results, and nothing from an older list is added or removed
        browser, page, errors = await open_library(p)
        await page.evaluate("async () => { window.__STALE = (await window.__DEBUG_unreferenced.scan()).files.find(f => f.path === 'files/sub/left.pdf'); }")
        await page.evaluate("""() => { const h = window.__TEST_ROOT._children.get('library.sqlite'), real = h.getFile.bind(h);
            let reads = 0; h.getFile = async () => { if(++reads === 1){ window.__FAILED = true; throw new Error('busy'); } return real(); }; }""")
        await page.evaluate(NAME_ON_DISK)
        await run_check(page)
        print("names unreadable at the start: the read failed as meant:", await page.evaluate("window.__FAILED === true"))
        print("names unreadable at the start: the row stays on disk:", await page.evaluate(ROW_ON_DISK))
        print("names unreadable at the start: the check goes on:", await paths(page) == ["files/copy.pdf"], await paths(page))
        out = await page.evaluate("window.__DEBUG_unreferenced.add(window.__STALE)")
        print("names unreadable at the start: Add adds nothing:", out["outcome"] in ("left", "failed") and await page.evaluate("window.__DEBUG_unreferenced.docs().length") == 2, out)
        out = await page.evaluate("window.__DEBUG_unreferenced.setAside([window.__STALE])")
        print("names unreadable at the start: Remove leaves it:", out["removed"] == 0 and await page.evaluate(text, LEFT) == "left over", out)
        print("names unreadable at the start: no page errors:", errors == [], errors)
        await browser.close()

        # Add with library.sqlite unreadable: nothing is added; the list still shows
        browser, page, errors = await open_library(p)
        await run_check(page)
        await page.evaluate("() => { window.__TEST_ROOT._children.get('library.sqlite').getFile = async () => { throw new Error('gone'); }; }")
        await page.click('.unref-row[data-path="files/sub/left.pdf"] .unref-add'); await page.wait_for_timeout(800)
        print("add, database unreadable: nothing added:", await page.evaluate("window.__DEBUG_unreferenced.docs().length") == 2
              and await page.evaluate(text, "files/sub/left.pdf") == "left over")
        msg = await result_text(page)
        print("add, database unreadable: says so, still listed:", msg == "Left in place: files/sub/left.pdf" and "files/sub/left.pdf" in await paths(page), msg)
        await browser.close()

        # The library is switched while Add reads the leftover: library B gets nothing
        browser, page, errors = await open_library(p)
        await run_check(page)
        await page.evaluate("""async () => {
            window.__ROOT_A = window.__TEST_ROOT;
            const f = (await window.__DEBUG_unreferenced.scan()).files.find(x => x.path === 'files/sub/left.pdf');
            const gate = new Promise(res => { window.__release = res; });
            const real = f.handle.getFile.bind(f.handle); f.handle.getFile = async () => { await gate; return real(); };
            window.__run = window.__DEBUG_unreferenced.add(f);
        }""")
        await page.wait_for_timeout(200)
        await page.evaluate("() => { window.__TEST_ROOT = window.__makeSeededRoot({ documents: [], tags: [], document_tags: [] }); }")
        await page.evaluate("document.getElementById('reload-btn').click()"); await page.wait_for_timeout(500)
        await page.evaluate("document.getElementById('open-btn').click()"); await page.wait_for_timeout(600)
        await page.evaluate("window.__release()")
        res = await page.evaluate("window.__run"); await page.wait_for_timeout(200)
        print("add, switched library: nothing added to library B:", await page.evaluate("window.__DEBUG_unreferenced.docs().length") == 0
              and await page.evaluate("(window.__TEST_ROOT._children.get('files')?._children.size || 0) === 0"), res)
        print("add, switched library: the file stays in library A:", await page.evaluate("window.__ROOT_A._children.get('files')._children.get('sub')._children.has('left.pdf')"))
        print("add, switched library: no page errors:", errors == [], errors)
        await browser.close()

        # files/ (or thumbnails/) can't be listed while the new document gets its id: the add fails and says so
        for folder in ("files", "thumbnails"):
            browser, page, errors = await open_library(p, files={**FILES, "thumbnails/1.jpg": "t"})
            await run_check(page)
            await page.evaluate("""async (folder) => {
                const dir = window.__TEST_ROOT._children.get(folder);
                const f = (await window.__DEBUG_unreferenced.scan()).files.find(x => x.path === 'files/sub/left.pdf');
                dir.entries = async function*(){ throw Object.assign(new Error('I/O error'), { name: 'NotReadableError' }); };
                window.__out = await window.__DEBUG_unreferenced.add(f); }""", folder)
            print(f"{folder}/ can't be listed: add fails:", (await page.evaluate("window.__out"))["outcome"] == "failed"
                  and await page.evaluate("window.__DEBUG_unreferenced.docs().length") == 2, await page.evaluate("window.__out"))
            print(f"{folder}/ can't be listed: file stays, no document file written:", await page.evaluate(text, "files/sub/left.pdf") == "left over"
                  and await page.evaluate("![...window.__TEST_ROOT._children.get('files')._children.keys()].some(n => n.startsWith('3_'))"))
            await page.evaluate("() => { document.getElementById('modal-root').replaceChildren(); }")
            await drop(page, "note.txt", "by hand")
            print(f"{folder}/ can't be listed: a dropped file says so too:", await page.inner_text('#status') == "Could not add the dropped file.", await page.inner_text('#status'))
            await browser.close()
        browser, page, errors = await open_library(p)
        await page.evaluate("() => { window.__TEST_ROOT._children.get('files').entries = async function*(){ throw Object.assign(new Error('gone'), { name: 'NotFoundError' }); }; }")
        print("missing files/ and thumbnails/ are no error:", (await page.evaluate("window.__DEBUG_reserveDocId()"))["id"] == 3)
        await browser.close()

        # A .txt is mostly an orphaned search file: it can be opened and removed, not added
        browser, page, errors = await open_library(p, files={**FILES, "files/2_gone.txt": "old search text", "files/B.TXT": "caps"})
        await run_check(page)
        for n in ("files/2_gone.txt", "files/B.TXT"):
            row = f'.unref-row[data-path="{n}"]'
            print(f"{n}: no Add, but Open and Remove:", await page.locator(f'{row} .unref-add').count() == 0
                  and await page.locator(f'{row} .unref-open').count() == 1 and await page.locator(f'{row} .unref-remove').count() == 1)
        print("a PDF keeps its Add:", await page.locator('.unref-row[data-path="files/sub/left.pdf"] .unref-add').count() == 1)
        await browser.close()

        # A document that is itself a .txt: no path writes the search file over it
        browser, page, errors = await open_library(p, seed={"documents": [doc(1, "Current", file_path="files/1_a.pdf"), doc(2, "Other's search path", file_path="files/X\u00e9.TXT"),
                                                                        doc(3, "Same stem", file_path="files/xe\u0301.pdf")], "tags": [], "document_tags": []},
                                                   files={"files/1_a.pdf": "alpha", "files/X\u00e9.TXT": "a letter", "files/xe\u0301.pdf": "same stem"})
        await drop(page, "note.txt", "Dear Ann")
        print("dropped .txt keeps its text:", await page.evaluate(text, "files/4_note.txt") == "Dear Ann", await page.evaluate(text, "files/4_note.txt"))
        await page.click('#add-btn'); await page.wait_for_timeout(100)
        await page.set_input_files('#file-input', {'name': 'memo.txt', 'mimeType': 'text/plain', 'buffer': b'Remember'})
        await page.wait_for_timeout(200)
        await page.fill('#f-title', 'Memo'); await page.click('#save-doc-btn'); await page.wait_for_timeout(400)
        print("captured .txt keeps its text:", await page.evaluate(text, "files/5_Memo.txt") == "Remember", await page.evaluate(text, "files/5_Memo.txt"))
        async def edit_title(doc_id, title, view='all'):
            await page.click(f'#nav-item-{view}'); await page.wait_for_timeout(150)
            await page.click(f'tr[data-id="{doc_id}"]'); await page.wait_for_timeout(200)
            await page.click('#edit-doc-btn'); await page.wait_for_timeout(200)
            await page.fill('#e-title', title); await page.click('#save-edit-btn'); await page.wait_for_timeout(400)
        await edit_title(4, "Note, edited", view="inbox")
        print("edited .txt keeps its text:", await page.evaluate(text, "files/4_note.txt") == "Dear Ann"
              and "Note, edited" in await page.evaluate(DISK))
        await edit_title(3, "Same stem, edited")
        names = await page.evaluate("[...window.__TEST_ROOT._children.get('files')._children.keys()]")
        print("another document's .txt is left alone (case, Unicode form):", await page.evaluate(text, "files/X\u00e9.TXT") == "a letter"
              and "xe\u0301.txt" not in names, names)
        await edit_title(1, "Current, edited")
        print("other documents still get their search file:", "Current, edited" in (await page.evaluate(text, "files/1_a.txt") or ""))
        await run_check(page)
        section = await page.inner_text('#not-searchable-section')
        print("not searchable counts the two PDFs, no .txt document:", sum(int(n) for n in re.findall(r'\d+', section)) == 2, section)
        print("a .txt document is no leftover:", await paths(page) == [])
        # Exported into a new library, it keeps its text there too
        await page.evaluate("() => { document.getElementById('modal-root').replaceChildren(); window.__EXPORT_PARENT = new window.__TEST_ROOT.constructor('Outside'); window.__NEXT_PICKED_DIR = window.__EXPORT_PARENT; }")
        await page.click('#nav-item-inbox'); await page.wait_for_timeout(150)
        await page.check('tr[data-id="4"] .row-select-checkbox')
        await page.click('#bulk-more-btn'); await page.click('#bulk-export-btn')
        await page.check('#export-kind-library'); await page.wait_for_timeout(300)
        await page.click('#export-library-start-btn'); await page.wait_for_timeout(1000)
        print("exported .txt keeps its text:", await page.evaluate("""async () => {
            const lib = [...window.__EXPORT_PARENT._children.values()][0];
            return (await (await (await lib.getDirectoryHandle('files')).getFileHandle('4_note.txt')).getFile()).text(); }""") == "Dear Ann")
        print(".txt documents: no page errors:", errors == [], errors)
        await browser.close()

        # The page tools give a document a new name and remove the old name's search file -- unless it is a document
        browser, page, errors = await open_library(p, seed={"documents": [doc(1, "Pages", file_path="files/m.pdf"), doc(2, "A text", file_path="files/m.txt"),
                                                                        doc(3, "More pages", file_path="files/n.pdf")], "tags": [], "document_tags": []},
                                                   files={"files/m.pdf": "%PDF m", "files/m.txt": "Dear Bob", "files/n.pdf": "%PDF n", "files/n.txt": "search"})
        await page.evaluate("() => { window.__STUB_PDF_NUM_PAGES = 2; }")
        for i in (1, 3):
            await page.click(f'tr[data-id="{i}"]'); await page.wait_for_timeout(200)
            await page.click('#edit-pages-btn'); await page.wait_for_timeout(500)
            await page.click('.page-card[data-pos="0"] .page-rotate-right'); await page.wait_for_timeout(100)
            await page.click('#pages-save-btn'); await page.wait_for_timeout(700)
        names = await page.evaluate("[...window.__TEST_ROOT._children.get('files')._children.keys()]")
        print("edited pages: another document's .txt stays:", "m_edited.pdf" in names and await page.evaluate(text, "files/m.txt") == "Dear Bob", names)
        print("edited pages: an old search file goes:", "n_edited.pdf" in names and "n.txt" not in names)
        print("edited pages: no page errors:", errors == [], errors)
        await browser.close()

asyncio.run(main())
