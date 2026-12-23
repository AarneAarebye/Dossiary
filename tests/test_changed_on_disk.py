import os as _os
_os.chdir(_os.path.dirname(_os.path.abspath(__file__)))  # so relative paths (dossiary.html, stub_studio2.js) work regardless of the CWD this test is invoked from

import os as _os2
APP_PATH = _os2.path.abspath(_os2.path.join('..', 'dossiary.html'))  # tests/ sits alongside dossiary.html at the repo root

import asyncio
from playwright.async_api import async_playwright

# An unsynced library whose library.sqlite another window or app changed since
# this tab read or wrote it: no save here may write over that version. The
# "other window" is __OTHER(fn): it changes the database file on disk directly.

def doc(i, title):
    return {"id": i, "title": title, "category": None, "document_type": None,
            "date": f"2026-03-0{i}T00:00:00+00:00", "notes": None, "ocr_text": None, "ocr_language": None,
            "file_path": f"files/{i}_a.pdf", "original_file_path": None,
            "created_at": f"2026-03-0{i}T00:00:00+00:00", "source": "captured", "source_legacy_id": None,
            "archived": 0, "needs_review": 0, "deleted": 0}

SEED = {"documents": [doc(1, "one"), doc(2, "two")]}
HELPERS = """
window.__FILE = async (path) => {
    let dir = window.__TEST_ROOT; const parts = path.split('/');
    for(const p of parts.slice(0, -1)) dir = await dir.getDirectoryHandle(p);
    return dir.getFileHandle(parts[parts.length - 1]);
};
window.__READ = async (path = 'library.sqlite') => JSON.parse(new TextDecoder().decode((await window.__FILE(path))._bytes));
window.__TITLES = async (path) => (await window.__READ(path)).documents.map(d => d.title).sort().join(',');
window.__OTHER = async (change) => {
    const h = await window.__FILE('library.sqlite');
    const tables = JSON.parse(new TextDecoder().decode(h._bytes));
    change(tables);
    h._bytes = new TextEncoder().encode(JSON.stringify(tables));
};
window.__ADD_THREE = () => window.__OTHER(t => t.documents.push({ ...t.documents[0], id: 3, title: 'three', file_path: 'files/3_a.pdf' }));
window.__KEPT = async () => {
    try{ return [...(await window.__TEST_ROOT.getDirectoryHandle('.kept-aside'))._children.keys()]; }catch(e){ return []; }
};
"""


class App:
    def __init__(self, page, name):
        self.page, self.name, self.errors, self.lines = page, name, [], []

    def check(self, label, ok):
        self.lines.append(f"{self.name}: {label}: {bool(ok)}")

    async def titles(self, path='library.sqlite'):
        return await self.page.evaluate("(p) => window.__TITLES(p)", path)

    async def kept(self):
        return await self.page.evaluate("window.__KEPT()")

    async def status(self):
        return await self.page.evaluate("document.getElementById('status').textContent")

    async def rows(self):
        return await self.page.evaluate("[...document.querySelectorAll('tr[data-id]')].map(r => r.dataset.id).sort().join(',')")

    async def open_edit(self, doc_id):
        await self.page.click(f'tr[data-id="{doc_id}"]')
        await self.page.wait_for_timeout(100)
        await self.page.click('#edit-doc-btn')
        await self.page.wait_for_timeout(250)


async def edit_starts_on_newest(app):
    p = app.page
    await p.evaluate("window.__OTHER(t => { t.documents[0].title = 'one-other'; })")
    await app.open_edit(1)
    app.check("the Edit form shows the other window's title", await p.locator('#e-title').input_value() == 'one-other')
    await p.fill('#e-title', 'one-mine')
    await p.click('#save-edit-btn')
    await p.wait_for_timeout(300)
    app.check("saved on top of it", await app.titles() == 'one-mine,two')
    await p.evaluate("window.__OTHER(t => { t.documents[0].title = 'one-again'; })")
    await app.open_edit(2)
    await p.fill('#e-title', 'two-mine')
    await p.click('#save-edit-btn')
    await p.wait_for_timeout(300)
    app.check("an edit of another document keeps both changes", await app.titles() == 'one-again,two-mine')
    app.check("nothing kept aside", await app.kept() == [])


async def changed_during_edit(app):
    p = app.page
    await app.open_edit(2)
    await p.fill('#e-title', 'two-mine')
    await p.evaluate("window.__ADD_THREE()")
    await p.click('#save-edit-btn')
    await p.wait_for_timeout(400)
    app.check("the other window's version stays on disk", await app.titles() == 'one,three,two')
    kept = await app.kept()
    app.check("this tab's version is kept aside", len(kept) == 1 and await app.titles(f'.kept-aside/{kept[0]}/library.sqlite') == 'one,two-mine')
    app.check("folder name doesn't claim a Mac", len(kept) == 1 and kept[0].startswith('this window-'))
    notice = await p.locator('#sync-notice-dialog').inner_text() if await p.locator('#sync-notice-dialog').count() else ''
    app.check("a notice names another window or app and the folder", 'another window or app changed this library' in notice and bool(kept) and kept[0] in notice)
    app.check("the newer version is shown", await app.rows() == '1,2,3')
    if await p.locator('#sync-notice-ok-btn').count():
        await p.click('#sync-notice-ok-btn')
    await app.open_edit(2)
    await p.fill('#e-title', 'two-mine')
    await p.click('#save-edit-btn')
    await p.wait_for_timeout(300)
    app.check("making the change again saves it", await app.titles() == 'one,three,two-mine' and len(await app.kept()) == 1)


async def view_change(app):
    p = app.page
    await p.evaluate("window.__ADD_THREE()")
    await p.click('#view-grid-btn')
    await p.wait_for_timeout(400)
    app.check("the other window's document stays", await app.titles() == 'one,three,two')
    app.check("it is shown now", await p.evaluate("document.getElementById('count-line').textContent.includes('3')"))
    app.check("the view asked for stays", await p.get_attribute('#view-grid-btn', 'aria-pressed') == 'true')
    app.check("nothing kept aside", await app.kept() == [])
    await p.click('#view-list-btn')
    await p.wait_for_timeout(300)
    modes = await p.evaluate("(async () => (await window.__READ()).settings.filter(s => s.key === 'view_mode').map(s => s.value))()")
    app.check("the next view change is saved", modes == ['list'])


async def background_save(app):
    p = app.page
    await p.evaluate("window.__ADD_THREE()")
    saved = await p.evaluate("window.__DEBUG_persistDb({ background: true })")
    await p.wait_for_timeout(300)
    app.check("not written", saved is False and await app.titles() == 'one,three,two')
    app.check("no notice for a job", await p.locator('#sync-notice-dialog').count() == 0)
    app.check("the status line says another window or app", 'another window or app' in await app.status())
    app.check("the newer version is shown", await app.rows() == '1,2,3')


async def under_dialog(app):
    p = app.page
    await app.open_edit(2)
    await p.evaluate("window.__ADD_THREE()")
    started = await p.evaluate("window.__DEBUG_ensureCurrentVersion()")
    app.check("a flow from inside a dialog doesn't start", started is False)
    app.check("the status line says so", 'another window or app changed this library' in (await app.status()).lower())
    app.check("the dialog stays", await p.locator('#e-title').count() == 1)


async def keep_aside_fails(app):
    p = app.page
    await app.open_edit(2)
    await p.fill('#e-title', 'two-mine')
    await p.evaluate("window.__ADD_THREE()")
    await p.evaluate("""() => {
        const root = window.__TEST_ROOT, get = root.getDirectoryHandle.bind(root);
        root.getDirectoryHandle = async (name, opts) => { if(name === '.kept-aside') throw new Error('disk full'); return get(name, opts); };
    }""")
    await p.click('#save-edit-btn')
    await p.wait_for_timeout(400)
    app.check("the other window's version stays on disk", await app.titles() == 'one,three,two')
    app.check("the status line says the change is unsaved", 'unsaved' in await app.status())
    app.check("closing the tab would ask", await p.evaluate(
        "(() => { const e = new Event('beforeunload', { cancelable: true }); window.dispatchEvent(e); return e.defaultPrevented; })()"))


async def own_writes(app):
    p = app.page
    saved = await p.evaluate("Promise.all([1,2,3,4,5].map(i => window.__DEBUG_persistDb({ background: i % 2 === 0 })))")
    app.check("overlapping saves of this tab are no conflict", saved == [True] * 5 and await app.kept() == [])
    # The same bytes written again (a copied folder, a new date) are no change either.
    await p.evaluate("(async () => { const h = await window.__FILE('library.sqlite'); h._bytes = h._bytes.slice(); })()")
    app.check("the same bytes on disk are no conflict", await p.evaluate("window.__DEBUG_persistDb()") is True and await app.kept() == [])


async def changed_while_opening(app):
    p = app.page
    # The save of the upgraded schema, right after reading: another window saves in between.
    await p.evaluate("""async () => {
        const h = await window.__FILE('library.sqlite');
        const getFile = h.getFile.bind(h);
        let reads = 0;
        h.getFile = async () => { if(++reads === 2) await window.__ADD_THREE(); return getFile(); };
    }""")
    await p.click('#open-btn')
    await p.wait_for_timeout(500)
    app.check("the other window's document stays", await app.titles() == 'one,three,two')
    app.check("nothing kept aside, no notice", await app.kept() == [] and await p.locator('#sync-notice-dialog').count() == 0)
    await app.open_edit(2)
    await p.fill('#e-title', 'two-mine')
    await p.click('#save-edit-btn')
    await p.wait_for_timeout(300)
    app.check("the first edit builds on it", await app.titles() == 'one,three,two-mine')


SCENARIOS = [edit_starts_on_newest, changed_during_edit, view_change, background_save, under_dialog,
             keep_aside_fails, own_writes, changed_while_opening]


async def run(browser, scenario):
    context = await browser.new_context(viewport={'width': 1440, 'height': 900}, timezone_id='UTC', locale='en-US')
    context.set_default_timeout(5000)
    page = await context.new_page()
    app = App(page, scenario.__name__)
    page.on("pageerror", lambda exc: app.errors.append(str(exc)))

    async def route_handler(route):
        url = route.request.url
        if 'sql-wasm.js' in url or 'tesseract' in url or 'jspdf' in url or 'pdf.js' in url:
            await route.fulfill(body="/* stubbed */", content_type='application/javascript')
        else:
            await route.continue_()
    try:
        await page.route('**/*', route_handler)
        await page.add_init_script(open('stub_studio2.js').read())
        await page.add_init_script(HELPERS)
        await page.goto(f"file://{APP_PATH}")
        await page.wait_for_timeout(200)
        await page.evaluate("(seed) => { window.__TEST_ROOT = window.__makeSeededRoot(seed); }", SEED)
        if scenario is not changed_while_opening:
            await page.click('#open-btn')
            await page.wait_for_timeout(400)
        await scenario(app)
    except Exception as e:
        app.lines.append(f"{app.name}: ran to the end: False ({str(e)[:300]})")
    app.check(f"no page errors {app.errors or ''}".strip(), not app.errors)
    await context.close()
    return app.lines


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        for lines in await asyncio.gather(*(run(browser, s) for s in SCENARIOS)):
            print('\n'.join(lines))
        await browser.close()

asyncio.run(main())
