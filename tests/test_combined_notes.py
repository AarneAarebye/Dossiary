import os as _os
_os.chdir(_os.path.dirname(_os.path.abspath(__file__)))  # so relative paths (dossiary.html, stub_studio2.js) work regardless of the CWD this test is invoked from
APP_PATH = _os.path.abspath(_os.path.join('..', 'dossiary.html'))

import asyncio, json, re
from playwright.async_api import async_playwright

# Replaced values (dossiary-sync docs/superpowers/specs/2026-12-24-combine-changes-design.md): Dossiary Sync combines a change
# made here with the hub's newer version and says in <library>/.dossiary-combined/<time>.json what replaced what. The page
# lists it, restores a value or dismisses the entry; it only ever removes entries.

LANGS = ['en', 'de', 'es', 'fr', 'zh-Hans', 'zh-Hant', 'hy']


def doc(id, title, **more):
    d = {"id": id, "uid": f"uid-{id}", "title": title, "category": None, "subcategory": None, "document_type": None,
         "date": "2026-03-01T00:00:00+00:00", "notes": None, "ocr_text": None, "ocr_language": None,
         "file_path": f"files/{id}_a.pdf", "original_file_path": None, "created_at": "2026-03-01T00:00:00+00:00",
         "source": "captured", "source_legacy_id": None, "archived": 0, "needs_review": 0, "deleted": 0}
    d.update(more)
    return d


def entry(id, detail='title', kind='value', n=1, **more):
    e = {"id": id, "kind": kind, "docUid": f"uid-{n}", "doc": n, "title": "Invoice June", "detail": detail, "restorable": kind == 'value'}
    e.update(more)
    return e


def note(*entries, at='2026-12-24T10:00:00Z', device='iMac', **more):
    return json.dumps({"format": 1, "at": at, "device": device, "entries": list(entries), "renumbered": [], **more})


TITLE = entry('t', applied='Invoice June', replaced='Invoice May')


class App:
    def __init__(self, p, notes, docs=None, synced=True, lang='en', fields=None, values=None):
        self.p, self.notes, self.synced, self.lang = p, notes, synced, lang
        self.seed = {"documents": docs or [doc(1, 'Invoice June'), doc(2, 'Letter')], "fields": fields or [], "document_field_values": values or []}

    async def __aenter__(self):
        self.browser = await self.p.chromium.launch()
        ctx = await self.browser.new_context(viewport={'width': 1440, 'height': 900}, timezone_id='UTC', locale='en-US')
        self.page = page = await ctx.new_page()
        self.errors = []
        page.on("pageerror", lambda exc: self.errors.append(str(exc)))
        page.on("console", lambda m: self.errors.append(m.text) if m.type == "error" else None)

        async def route_handler(route):
            if any(x in route.request.url for x in ('sql-wasm.js', 'tesseract', 'jspdf', 'pdf.js')):
                await route.fulfill(body="/* stubbed */", content_type='application/javascript')
            else:
                await route.continue_()
        await page.route('**/*', route_handler)
        await page.add_init_script(open('stub_studio2.js').read())
        await page.add_init_script(f"localStorage.setItem('dossiary_lang', '{self.lang}')")
        await page.goto(f"file://{APP_PATH}")
        await page.wait_for_timeout(200)
        await page.evaluate("(seed) => { window.__TEST_ROOT = window.__makeSeededRoot(seed); window.__TEST_ROOT.name = 'Household.dossiary'; }", self.seed)
        if self.synced:
            await self.write('.dossiary-sync.json', json.dumps({"libraryId": "lib-1", "hub": "https://hub.local:8443", "version": 3}))
        for name, text in self.notes.items():
            await self.write('.dossiary-combined/' + name, text)
        await page.click('#open-btn')
        await page.wait_for_timeout(400)
        return self

    async def __aexit__(self, *exc):
        if exc[0] is None:
            assert not self.errors, self.errors
        await self.browser.close()

    async def write(self, path, text):
        await self.page.evaluate("""async ([path, text]) => {
            let dir = window.__TEST_ROOT;
            const parts = path.split('/');
            for(const p of parts.slice(0, -1)) dir = await dir.getDirectoryHandle(p, { create: true });
            const w = await (await dir.getFileHandle(parts.at(-1), { create: true })).createWritable();
            await w.write(new TextEncoder().encode(text)); await w.close();
        }""", [path, text])

    async def files(self):
        return await self.page.evaluate("""async () => {
            const dir = window.__TEST_ROOT._children.get('.dossiary-combined'), out = {};
            if(dir) for(const [name, h] of dir._children) out[name] = await (await h.getFile()).text();
            return out;
        }""")

    async def db(self):
        return json.loads(await self.page.evaluate("(async () => (await (await window.__TEST_ROOT.getFileHandle('library.sqlite')).getFile()).text())()"))

    async def row(self, id=1):
        return next(d for d in (await self.db())['documents'] if d['id'] == id)

    async def banner(self):
        b = self.page.locator('#combined-banner')
        return await self.page.locator('#combined-banner-text').inner_text() if await b.count() and await b.is_visible() else None

    async def show(self):
        await self.page.click('#combined-show-btn')

    async def tick(self):
        await self.page.evaluate("window.__DEBUG_syncNow()")
        await self.page.wait_for_timeout(50)

    async def rows(self):
        return await self.page.locator('.combined-row').evaluate_all("els => els.map(e => e.dataset.id)")

    async def text(self, id):
        return await self.page.locator(f'.combined-row[data-id="{id}"]').inner_text()

    async def press(self, id, what):
        await self.page.click(f'.combined-row[data-id="{id}"] .combined-{what}-btn')
        await self.page.wait_for_timeout(250)

    async def can_restore(self, id):
        return await self.page.locator(f'.combined-row[data-id="{id}"] .combined-restore-btn').count() == 1


async def main():
    async with async_playwright() as p:
        # 1. The count above the documents, the list newest first, in words
        old = note(entry('n', 'notes', n=2, title='Letter', applied='mine', replaced=None), at='2026-12-20T10:00:00Z', device='')
        async with App(p, {'2026-12-20-100000-000.json': old, '2026-12-24-100000-000.json': note(TITLE)}) as a:
            assert '2' in await a.banner(), await a.banner()
            await a.show()
            assert await a.rows() == ['t', 'n'], await a.rows()
            text = await a.text('t')
            assert all(x in text for x in ('Invoice June', 'Invoice May', 'iMac', 'Title')), text
            text = await a.text('n')
            assert 'another device' in text and '(empty)' in text and 'null' not in text, text
            print("1 ok: banner and list")

            # 2. Dismiss: only the entry goes, its file with the last one; nothing is saved
            await a.press('n', 'dismiss')
            assert list(await a.files()) == ['2026-12-24-100000-000.json'] and await a.rows() == ['t']
            assert (await a.row(2))['notes'] is None

            # 3. Restore: written, saved, shown, the entry gone and the notice with it
            await a.press('t', 'restore')
            assert (await a.row())['title'] == 'Invoice May', await a.row()
            assert await a.files() == {} and await a.banner() is None and await a.rows() == []
            assert 'Invoice May' in await a.page.locator('#table-wrap, .table-wrap').first.inner_text()
            await a.page.keyboard.press('Escape')
            assert await a.page.locator('#combined-dialog').count() == 0
            print("2, 3 ok: dismiss and restore")

        # 4. Two entries in one file: the other one stays, with everything else the file says
        async with App(p, {'a.json': note(TITLE, entry('c', 'category', applied='Taxes', replaced='Bills'), extra='kept')}, docs=[doc(1, 'Invoice June', category='Taxes')]) as a:
            await a.show()
            await a.press('t', 'dismiss')
            left = json.loads((await a.files())['a.json'])
            assert [e['id'] for e in left['entries']] == ['c'] and left['extra'] == 'kept' and left['device'] == 'iMac', left
            await a.press('c', 'restore')
            assert (await a.row())['category'] == 'Bills'
            print("4 ok: one of two")

        # 5. Changed again since: asks first; Cancel keeps both, OK restores
        async with App(p, {'a.json': note(TITLE)}, docs=[doc(1, 'Invoice July')]) as a:
            await a.show()
            await a.press('t', 'restore')
            ask = await a.page.locator('#combined-ask-dialog').inner_text()
            assert 'Invoice July' in ask and 'Invoice May' in ask, ask
            await a.page.click('#combined-ask-cancel-btn')
            await a.page.wait_for_timeout(100)
            assert (await a.row())['title'] == 'Invoice July' and await a.rows() == ['t']
            await a.press('t', 'restore')
            await a.page.click('#combined-ask-ok-btn')
            await a.page.wait_for_timeout(250)
            assert (await a.row())['title'] == 'Invoice May' and await a.files() == {}
            print("5 ok: changed since")

        # 6. The document is found by its uid, not its number; one that is gone can only be dismissed
        gone = entry('g', n=9, title='Old bill', applied='x', replaced='y')
        async with App(p, {'a.json': note(entry('t', applied='Letter', replaced='Postcard', doc=1, n=2, title='Letter'), gone)}) as a:
            await a.show()
            await a.press('t', 'restore')
            assert (await a.row(2))['title'] == 'Postcard' and (await a.row(1))['title'] == 'Invoice June'
            assert 'Old bill' in await a.text('g') and not await a.can_restore('g')
            await a.press('g', 'dismiss')
            assert await a.files() == {}
            print("6 ok: by uid, gone")

        # 7. Field values, set and emptied; one whose field is gone has no Restore
        fields = [{"id": 5, "name": "Shop", "type": "text", "uid": "f5"}, {"id": 6, "name": "Paid", "type": "checkbox", "uid": "f6"}]
        values = [{"document_id": 1, "field_id": 5, "value": "Aldi"}, {"document_id": 1, "field_id": 6, "value": "1"}]
        async with App(p, {'a.json': note(entry('s', 'field:Shop', applied='Aldi', replaced='Lidl'), entry('p', 'field:Paid', applied='1', replaced=None),
                                          entry('x', 'field:Gone', applied='1', replaced='2'))}, fields=fields, values=values) as a:
            await a.show()
            assert 'Yes' in await a.text('p') and not await a.can_restore('x')
            await a.press('s', 'restore')
            await a.press('p', 'restore')
            got = {(v['field_id']): v['value'] for v in (await a.db())['document_field_values'] if v['document_id'] == 1}
            assert got.get(5) == 'Lidl' and 6 not in got, got
            print("7 ok: field values")

        # 8. The other kinds say what happened; no Restore; markup in names stays text
        others = [entry('f', 'file', 'file'), entry('d', 'row', 'deletedOnHub'), entry('k', 'row', 'keptOnHub'),
                  {"id": "i", "kind": "value", "item": "<b>Tax</b>", "detail": "name", "applied": "<b>Tax</b>", "replaced": "Taxes", "restorable": False},
                  {"id": "o", "kind": "value", "item": "default_currency", "detail": "setting:default_currency", "applied": "EUR", "replaced": "USD", "restorable": False},
                  {"id": "c", "kind": "value", "item": "Bills", "detail": "criteria", "applied": '{"rules":[]}', "replaced": '{"rules":[1]}', "restorable": False},
                  entry('sp', 'splits', applied='Food 5; Home 3', replaced='Food 8', restorable=False)]
        async with App(p, {'a.json': note(*others)}) as a:
            await a.show()
            assert await a.rows() == ['f', 'd', 'k', 'i', 'o', 'c', 'sp']
            texts = {r: await a.text(r) for r in await a.rows()}
            assert len({texts[r].split('\n')[1] for r in 'fdk'}) == 3, texts
            assert '<b>Tax</b>' in texts['i'] and 'Taxes' in texts['i'] and 'USD' in texts['o'] and 'rules' not in texts['c'] and 'Food 8' in texts['sp'], texts
            assert not any([await a.can_restore(r) for r in await a.rows()])
            print("8 ok: other kinds")

        # 9. Another program dismisses, a new combination arrives: the list follows, also while it is open
        async with App(p, {'a.json': note(TITLE)}) as a:
            await a.show()
            await a.write('.dossiary-combined/b.json', note(entry('c', 'category', applied=None, replaced='Bills'), at='2026-12-24T11:00:00Z'))
            await a.tick()
            assert await a.rows() == ['c', 't']
            await a.page.evaluate("window.__TEST_ROOT._children.get('.dossiary-combined').removeEntry('a.json')")
            await a.press('t', 'restore')   # gone meanwhile: nothing happens to the document
            assert await a.rows() == ['c'] and (await a.row())['title'] == 'Invoice June'
            print("9 ok: follows the folder")

        # 10. Another format, a broken file, other names: ignored and left alone
        bad = {'a.json': note(TITLE, format=2), 'b.json': '{ broken', 'c.txt': note(TITLE), 'd.json': json.dumps({"format": 1, "entries": "x"})}
        async with App(p, bad) as a:
            assert await a.banner() is None and await a.files() == bad
            print("10 ok: unreadable files")

        # 11. An unsynced library shows nothing; switching library takes the notice away
        async with App(p, {'a.json': note(TITLE)}, synced=False) as a:
            assert await a.banner() is None
        async with App(p, {'a.json': note(TITLE)}) as a:
            await a.show()
            await a.page.keyboard.press('Escape')
            await a.page.click('#reload-btn')
            await a.page.wait_for_timeout(150)
            assert await a.banner() is None
            print("11 ok: unsynced, switched")

        # 12. Left out of a backup
        async with App(p, {'a.json': note(TITLE)}) as a:
            await a.page.evaluate("""() => { const d = window.__makeSeededRoot({}); d._children.clear(); d.name = 'Backups'; window.__DEST = d;
                window.showDirectoryPicker = async () => d; }""")
            await a.page.evaluate("document.getElementById('backup-btn').click()")
            await a.page.wait_for_timeout(300)
            await a.page.click('#backup-start-btn')
            await a.page.wait_for_function("(() => { const has = (d) => [...d._children].some(([n, c]) => n === 'library.sqlite' || (c.kind === 'directory' && has(c))); return has(window.__DEST); })()", timeout=15000)
            await a.page.wait_for_function("(() => { const has = (d) => [...d._children].some(([n, c]) => n.startsWith('INCOMPLETE') || (c.kind === 'directory' && has(c))); return !has(window.__DEST); })()", timeout=15000)
            names = await a.page.evaluate("""() => { const out = []; const walk = (d, p) => { for(const [n, c] of d._children){ out.push(p + n); if(c.kind === 'directory') walk(c, p + n + '/'); } }; walk(window.__DEST, ''); return out; }""")
            assert any(n.endswith('library.sqlite') for n in names), names
            assert not any('.dossiary-combined' in n for n in names), names
            a.errors.clear()   # the backup looks for the app's own files online; the stubbed page has none (404)
            print("12 ok: not in a backup")

        # 13. A save the page can't make keeps the entry
        async with App(p, {'a.json': note(TITLE)}) as a:
            await a.show()
            await a.page.evaluate("""() => { const h = window.__TEST_ROOT._children.get('library.sqlite'); h.createWritable = async () => { throw new Error('disk full'); }; }""")
            await a.press('t', 'restore')
            assert await a.rows() == ['t'] and 'a.json' in await a.files()
            assert 'disk full' in await a.page.locator('#combined-result').inner_text()
            await a.page.evaluate("() => { delete window.__TEST_ROOT._children.get('library.sqlite').createWritable; }")
            await a.press('t', 'restore')   # the value is in memory by now, but not on disk
            assert (await a.row())['title'] == 'Invoice May' and await a.files() == {}
            print("13 ok: failed save")

        # 14. Every language: nothing left untranslated, no placeholder left over
        for lang in LANGS:
            async with App(p, {'a.json': note(TITLE, *others, device='iMac')}, lang=lang, docs=[doc(1, 'Changed again')]) as a:
                shown = await a.banner()
                await a.show()
                shown += await a.page.locator('#combined-dialog').inner_text()
                await a.press('t', 'restore')
                shown += await a.page.locator('#combined-ask-dialog').inner_text()
                assert not re.search(r'\{\w+\}|combined[A-Z]|undefined', shown), (lang, shown)
                assert 'Dossiary for Mac' not in shown
        print("14 ok: languages")
    print("ALL OK")


asyncio.run(main())
