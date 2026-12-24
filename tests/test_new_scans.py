import os as _os
_os.chdir(_os.path.dirname(_os.path.abspath(__file__)))  # so relative paths (dossiary.html, stub_studio2.js) work regardless of the CWD this test is invoked from

import os as _os2
APP_PATH = _os2.path.abspath(_os2.path.join('..', 'dossiary.html'))  # tests/ sits alongside dossiary.html at the repo root

import asyncio, re, sys
from playwright.async_api import async_playwright

# New scans: the hub's tray of scans made without a computer, asked for through
# Dossiary Sync on this Mac (/admin/scans, Dossiary Sync 0.46.0). A fake fetch
# plays Dossiary Sync and the hub. window.__HUB:
# { scans, status (answer of the list instead of 200), raw (its body), down,
#   claims {id: device}, fileStatus, fileText, holdFile (the download waits for
#   __RELEASE_FILE()), removeDown }
# Every request is logged in window.__CALLS as "METHOD path body".
FAKE_HUB = """
(() => {
    window.__CALLS = [];
    window.__HUB = Object.assign({ scans: [], claims: {} }, __CONFIG__);
    const BASE = 'http://127.0.0.1:8769';
    const json = (status, body) => new Response(JSON.stringify(body), { status });
    const waiting = [];
    window.__RELEASE_FILE = () => { window.__HUB.holdFile = false; waiting.splice(0).forEach(r => r()); };
    window.fetch = async (url, opts = {}) => {
        const H = window.__HUB, method = opts.method || 'GET';
        if(!String(url).startsWith(BASE + '/')) throw new TypeError('Failed to fetch');
        const path = url.slice(BASE.length);
        window.__CALLS.push(`${method} ${path}${opts.body ? ' ' + opts.body : ''}`);
        if(H.down) throw new TypeError('Failed to fetch');
        if((opts.headers || {}).Authorization !== 'Bearer admin-tok') return json(401, { error: 'Unauthorized' });
        if(path === '/admin/scans'){
            if(H.status) return json(H.status, H.raw || { error: 'x' });
            return json(200, H.raw !== undefined ? H.raw : { scans: H.scans.map(s => ({ ...s, claimedBy: H.claims[s.id] })) });
        }
        const m = /^\\/admin\\/scans\\/([^/]+)\\/(file|claim|remove)$/.exec(path);
        if(!m) return json(404, { error: 'Not found' });
        const id = decodeURIComponent(m[1]);
        if(m[2] === 'remove' && H.removeDown) throw new TypeError('Failed to fetch');
        if(!H.scans.some(s => s.id === id)) return json(404, { error: 'unknown-scan' });
        if(m[2] === 'file'){
            if(H.holdFile) await new Promise(r => waiting.push(r));
            if(H.fileStatus) return json(H.fileStatus, { error: 'x' });
            return new Response(new Blob([H.fileText || ('%PDF-1.4 ' + id)], { type: 'application/pdf' }), { status: 200 });
        }
        const by = H.claims[id] || H.takenOnClaim;
        if(method === 'DELETE') return json(200, { ok: true });
        if(by) return json(409, { error: 'taken', by });
        if(m[2] === 'remove') H.scans = H.scans.filter(s => s.id !== id);
        return json(200, { ok: true });
    };
})();
"""


def scan(id, created='2026-12-27T18:42:00+01:00', pages=1, text='done', **more):
    return {"id": id, "name": f"Scan {id}.pdf", "pages": pages, "bytes": 100, "created": created, "text": text, "incomplete": False, **more}


THREE = [scan('a'), scan('b', '2026-12-27T18:45:00+01:00', text='pending'), scan('c', '2026-12-27T18:50:00+01:00', text='failed', incomplete=True)]


class App:
    """One page with a fake hub; `library` opens a seeded library named Rezepte."""
    def __init__(self, p, hub=None, token='admin-tok', library=True, lang='en', clock=False, before=''):
        self.p, self.hub, self.token, self.library, self.lang, self.clock, self.before = p, hub or {}, token, library, lang, clock, before

    async def __aenter__(self):
        import json
        self.browser = await self.p.chromium.launch()
        self.page = page = await self.browser.new_page()
        self.errors = []
        page.on("pageerror", lambda exc: self.errors.append(str(exc)))

        async def route_handler(route):
            url = route.request.url
            if any(x in url for x in ('sql-wasm.js', 'tesseract', 'jspdf', 'pdf.js')):
                await route.fulfill(body="/* stubbed */", content_type='application/javascript')
            else:
                await route.continue_()
        await page.route('**/*', route_handler)
        if self.clock:
            await page.clock.install()
        await page.add_init_script(open('stub_studio2.js').read())
        await page.add_init_script(FAKE_HUB.replace('__CONFIG__', json.dumps(self.hub)))
        setup = f"localStorage.setItem('dossiary_lang', '{self.lang}');"
        if self.token:
            setup += f"if(!sessionStorage.getItem('seen')) localStorage.setItem('dossiary_sync_admin_token', '{self.token}'); sessionStorage.setItem('seen', '1');"
        await page.add_init_script(setup + self.before)
        await page.goto(f"file://{APP_PATH}")
        await page.wait_for_timeout(200)
        if self.library:
            await self.open_library('Rezepte')
        return self

    async def open_library(self, name):
        await self.page.evaluate("(n) => { window.__TEST_ROOT = window.__makeSeededRoot({}); window.__TEST_ROOT.name = n; }", name)
        await self.page.click('#open-btn')
        await self.page.wait_for_timeout(300)

    async def __aexit__(self, *exc):
        print("no page errors:", not self.errors, *self.errors)
        await self.browser.close()

    async def calls(self, only='/admin/scans'):
        return [c for c in await self.page.evaluate("window.__CALLS") if only in c]

    async def clear_calls(self):
        await self.page.evaluate("window.__CALLS.length = 0")

    async def set(self, **values):
        await self.page.evaluate("(v) => Object.assign(window.__HUB, v)", values)

    async def docs(self):
        return (await self.page.evaluate("(async () => JSON.parse(await (await (await window.__TEST_ROOT.getFileHandle('library.sqlite')).getFile()).text()))()"))['documents']

    async def banner(self):
        b = self.page.locator('#tray-banner')
        return await self.page.locator('#tray-banner-text').inner_text() if await b.count() and await b.is_visible() else None

    async def show(self):
        await self.page.click('#tray-show-btn')
        await self.page.wait_for_timeout(200)

    async def add(self, id, wait=500):
        await self.page.click(f'.tray-row[data-id="{id}"] .tray-add-btn')
        await self.page.wait_for_timeout(wait)

    async def rows(self):
        return await self.page.locator('.tray-row').evaluate_all("els => els.map(e => e.dataset.id)")

    async def row_text(self, id):
        return await self.page.locator(f'.tray-row[data-id="{id}"]').inner_text()

    async def visible(self, on):
        await self.page.evaluate("""(on) => {
            Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => on ? 'visible' : 'hidden' });
            document.dispatchEvent(new Event('visibilitychange'));
        }""", on)
        await self.page.wait_for_timeout(100)

    async def later(self, seconds):
        await self.page.clock.fast_forward(seconds * 1000)
        await self.page.wait_for_timeout(150)


# ---- asking for the tray ----

async def scenario_no_token(p):
    async with App(p, {"scans": THREE}, token=None) as a:
        print("no token: the hub isn't asked:", await a.calls() == [])
        print("...and no banner:", await a.banner() is None)


async def scenario_no_tray(p):
    for status in (404, 409):
        async with App(p, {"status": status}, clock=True) as a:
            print(f"{status}: no banner:", await a.banner() is None)
            print("...asked once:", len(await a.calls()) == 1)
            await a.later(40)
            print("...and not again after 40 s:", len(await a.calls()) == 1)
            await a.visible(False); await a.visible(True)
            print("...but on the return to the tab:", len(await a.calls()) == 2)


async def scenario_token_refused(p):
    async with App(p, {"scans": THREE}, token='old') as a:
        print("401: the token is dropped:", await a.page.evaluate("localStorage.getItem('dossiary_sync_admin_token')") is None)
        print("...and no banner:", await a.banner() is None)


async def scenario_banner(p):
    async with App(p, {"scans": [THREE[2], THREE[0], THREE[1]]}, library=False, clock=True) as a:
        print("banner on the start screen:", await a.banner() == '3 new scans')
        await a.show()
        print("oldest first:", await a.rows() == ['a', 'b', 'c'])
        print("no library: no Add:", await a.page.locator('.tray-add-btn').count() == 0)
        print("...but the sentence:", 'Open a library to add this scan.' in await a.page.inner_text('#tray-dialog'))
        print("...and Delete:", await a.page.locator('.tray-delete-btn').count() == 3)
        await a.page.keyboard.press('Escape')
        print("Escape closes:", await a.page.locator('#tray-dialog').count() == 0)
        await a.open_library('Rezepte')
        print("banner with a library open:", await a.banner() == '3 new scans')
        await a.set(scans=[THREE[0]])
        await a.later(31)
        print("one scan after 30 s:", await a.banner() == '1 new scan')
        await a.set(down=True)
        await a.later(31)
        print("no answer: the last number stays:", await a.banner() == '1 new scan')
        await a.show()
        print("...and the dialog says so:", "Can't load scans right now" in await a.page.inner_text('#tray-dialog'))
        print("...with Add and Delete off:", await a.page.locator('.tray-add-btn').is_disabled() and await a.page.locator('.tray-delete-btn').is_disabled())
        await a.set(down=False, scans=[])
        await a.later(11)
        print("dialog open: asked every 10 s:", 'No new scans' in await a.page.inner_text('#tray-dialog'))
        print("no banner without scans:", await a.banner() is None)


async def scenario_odd_answers(p):
    async with App(p, {"scans": [THREE[0]]}, clock=True) as a:
        for raw in ({}, {"scans": 5}, [], {"scans": [{"name": "x"}]}, {"scans": [None]}):
            await a.set(raw=raw)
            await a.later(31)
            print("an unreadable list keeps the last one:", await a.banner() == '1 new scan')


async def scenario_hidden_tab(p):
    async with App(p, {"scans": [THREE[0]]}, clock=True) as a:
        await a.visible(False)
        await a.clear_calls()
        await a.later(100)
        print("hidden tab: not asked:", await a.calls() == [])
        await a.visible(True)
        print("visible again: asked at once:", await a.calls() == ['GET /admin/scans'])


# ---- adding and deleting ----

async def scenario_add(p):
    async with App(p, {"scans": [THREE[0], THREE[2]], "fileText": "%PDF-1.4 %TEXTLAYER"}) as a:
        before = len(await a.docs())
        await a.show()
        print("the button names the library:", await a.page.locator('.tray-row[data-id="a"] .tray-add-btn').inner_text() == 'Add to “Rezepte”')
        await a.clear_calls()
        await a.add('a')
        print("list, claim, download, remove:", (await a.calls())[:4] == ['GET /admin/scans', 'POST /admin/scans/a/claim {}', 'GET /admin/scans/a/file', 'POST /admin/scans/a/remove {"reason":"filed"}'])
        docs = await a.docs()
        d = docs[-1]
        print("one document more:", len(docs) == before + 1)
        print("...from the Inbox, to review, with its text:", d['source'] == 'scan-inbox' and str(d['needs_review']) == '1' and 'real embedded text' in (d.get('ocr_text') or ''))
        print("...titled like the scan:", d['title'] == 'Scan a')
        print("the dialog stays, the next scan is selected:", await a.rows() == ['c'] and await a.page.locator('.tray-row.selected[data-id="c"]').count() == 1)
        print("...and says where it went:", 'Added to “Rezepte”.' in await a.page.inner_text('#tray-result'))
        print("nothing remembered:", await a.page.evaluate("localStorage.getItem('dossiary_scans_filed') || '[]'") == '[]')
        await a.page.click('#tray-close-btn')
        await a.page.click('#nav-item-inbox')
        print("in the Review queue:", await a.page.locator(f'#doc-tbody tr[data-id="{d["id"]}"]').count() == 1)


async def scenario_taken_and_gone(p):
    async with App(p, {"scans": [THREE[0], THREE[2]], "claims": {"c": "iPhone <b>"}}) as a:
        before = len(await a.docs())
        await a.show()
        print("another device's scan says so:", 'Adding on iPhone <b>…' in await a.row_text('c'))
        print("...and can't be added:", await a.page.locator('.tray-row[data-id="c"] .tray-add-btn').is_disabled())
        await a.set(takenOnClaim='iPad')
        await a.add('a')
        print("taken at the claim:", 'Adding on iPad…' in await a.row_text('a'))
        print("...no release of the other's claim:", not any(c.startswith('DELETE') for c in await a.calls()))
        await a.set(scans=[THREE[2]], takenOnClaim=None)
        await a.page.wait_for_function("!document.querySelector('.tray-row[data-id=\"a\"] .tray-add-btn')?.disabled")
        await a.add('a')
        print("gone from the hub: the row goes:", await a.rows() == ['c'])
        print("nothing added:", len(await a.docs()) == before)


async def scenario_bad_downloads(p):
    async with App(p, {"scans": [scan('a', pages=1)]}) as a:
        before = len(await a.docs())
        await a.show()
        for what, values in (("failed", {"fileStatus": 502}), ("no PDF", {"fileStatus": 0, "fileText": "hello"}), ("wrong number of pages", {"fileText": "", "scans": [scan('a', pages=4)]})):
            await a.set(**values)
            await a.clear_calls()
            await a.add('a')
            print(f"download {what}: given back:", 'DELETE /admin/scans/a/claim' in await a.calls() and not any('remove' in c for c in await a.calls()))
            print("...and said:", "Couldn't load this scan. Try again." in await a.row_text('a'))
        print("nothing added:", len(await a.docs()) == before)


async def scenario_other_library(p):
    async with App(p, {"scans": [THREE[0]]}) as a:
        await a.show()
        await a.page.wait_for_timeout(100)
        first = await a.page.evaluate_handle("window.__TEST_ROOT")
        before = len(await a.docs())
        await a.set(holdFile=True)
        await a.add('a', 200)
        await a.page.click('#tray-close-btn')
        await a.page.click('#reload-btn')
        await a.open_library('Steuern')
        other = len(await a.docs())
        await a.clear_calls()
        await a.page.evaluate("window.__RELEASE_FILE()")
        await a.page.wait_for_timeout(400)
        print("another library opened: given back:", 'DELETE /admin/scans/a/claim' in await a.calls())
        print("...the new library got nothing:", len(await a.docs()) == other)
        n = await first.evaluate("async (r) => JSON.parse(await (await (await r.getFileHandle('library.sqlite')).getFile()).text()).documents.length")
        print("...nor the first one:", n == before)
        print("...and the scan still waits:", await a.banner() == '1 new scan')


async def scenario_save_fails(p):
    async with App(p, {"scans": [THREE[0]]}) as a:
        before = len(await a.docs())
        await a.show()
        read_only = "async (on) => { (await window.__TEST_ROOT.getFileHandle('library.sqlite')).readOnly = on; }"
        await a.page.evaluate(read_only, True)
        await a.clear_calls()
        await a.add('a')
        calls = await a.calls()
        print("the save failed: given back, not filed:", 'DELETE /admin/scans/a/claim' in calls and not any('remove' in c for c in calls), calls)
        print("...and said:", "Couldn't add this scan." in await a.row_text('a'))
        print("...nothing in the file:", len(await a.docs()) == before)
        # The document is in memory by now: the next try must save it before the scan counts as filed.
        await a.clear_calls()
        await a.add('a')
        print("tried again on the full disk: still not filed:", not any('remove' in c for c in await a.calls()))
        await a.page.evaluate(read_only, False)
        await a.add('a')
        print("saved at last, once:", len(await a.docs()) == before + 1 and any('remove' in c for c in await a.calls()))


async def scenario_duplicate(p):
    async with App(p, {"scans": [THREE[0], THREE[2]], "fileText": "%PDF-1.4 same"}) as a:
        await a.show()
        await a.add('a')
        n = len(await a.docs())
        await a.add('c')
        print("already there: no second document:", len(await a.docs()) == n)
        print("...said, and filed:", 'Already in “Rezepte”.' in await a.page.inner_text('#tray-result') and await a.rows() == [])
        print("the last scan gone:", 'No new scans' in await a.page.inner_text('#tray-dialog'))


async def scenario_hub_not_told(p):
    async with App(p, {"scans": [THREE[0], THREE[2]], "removeDown": True}, clock=True) as a:
        await a.show()
        n = len(await a.docs())
        await a.add('a')
        print("saved, hub not told: not offered again:", len(await a.docs()) == n + 1 and await a.rows() == ['c'])
        print("...remembered:", await a.page.evaluate("localStorage.getItem('dossiary_scans_filed')") == '["a"]')
        await a.set(removeDown=False)
        await a.clear_calls()
        await a.later(11)
        print("the hub is told later:", 'POST /admin/scans/a/remove {"reason":"filed"}' in await a.calls())
        print("...and the id forgotten:", await a.page.evaluate("localStorage.getItem('dossiary_scans_filed') || '[]'") == '[]')


async def scenario_filed_before_reload(p):
    before = "localStorage.setItem('dossiary_scans_filed', '[\"a\"]');"
    async with App(p, {"scans": [THREE[0], THREE[2]], "removeDown": True}, before=before) as a:
        print("filed before a reload: not shown:", await a.banner() == '1 new scan')


async def scenario_two_tabs(p):
    async with App(p, {"scans": [THREE[0]]}) as a:
        await a.show()
        held = await a.page.evaluate("""() => new Promise(res => navigator.locks.request('dossiary-scan-a', () => { res(true); return new Promise(r => { window.__UNLOCK = r; }); }).catch(() => res(false)))""")
        print("the browser has locks here:", held)
        await a.clear_calls()
        await a.add('a')
        print("another tab adds it: this one doesn't:", not any('claim' in c for c in await a.calls()) and 'Adding…' in await a.row_text('a'))


async def scenario_renewal_and_tab_closed(p):
    async with App(p, {"scans": [THREE[0]]}, clock=True) as a:
        await a.show()
        await a.set(holdFile=True)
        await a.add('a', 200)
        print("while adding:", 'Adding…' in await a.row_text('a'))
        await a.clear_calls()
        await a.later(241)
        print("renewed after 4 minutes:", 'POST /admin/scans/a/claim {}' in await a.calls())
        print("nothing remembered as filed yet:", await a.page.evaluate("localStorage.getItem('dossiary_scans_filed')") is None)


async def scenario_delete(p):
    async with App(p, {"scans": [THREE[0], THREE[1]]}) as a:
        await a.show()
        await a.clear_calls()
        await a.page.click('.tray-row[data-id="b"] .tray-delete-btn')
        text = await a.page.inner_text('#tray-delete-dialog')
        print("Delete asks:", 'Delete this scan?' in text and 'The hub keeps it for 30 days.' in text)
        await a.page.click('#tray-delete-cancel-btn')
        print("Cancel sends nothing:", not any('remove' in c for c in await a.calls()) and await a.rows() == ['a', 'b'])
        await a.page.click('.tray-row[data-id="b"] .tray-delete-btn')
        await a.page.click('#tray-delete-ok-btn')
        await a.page.wait_for_timeout(200)
        print("Delete, also while the text is read:", 'POST /admin/scans/b/remove {"reason":"deleted"}' in await a.calls() and await a.rows() == ['a'])


# ---- the dialog ----

async def scenario_dialog(p):
    async with App(p, {"scans": [scan('a', pages=3), {**THREE[1], "pages": 3}, {**THREE[2], "pages": 3}]}, before="window.__STUB_PDF_NUM_PAGES = 3;") as a:
        await a.show()
        page = a.page
        print("the oldest is selected:", await page.locator('.tray-row.selected[data-id="a"]').count() == 1)
        print("its first page is drawn:", await page.locator('#tray-pages canvas').count() == 1 and await page.inner_text('#tray-page-count') == '1 / 3')
        print("no page before the first:", await page.locator('#tray-prev-btn').is_disabled())
        await page.click('#tray-next-btn'); await page.click('#tray-next-btn')
        await page.wait_for_timeout(100)
        print("to the last page:", await page.inner_text('#tray-page-count') == '3 / 3' and await page.locator('#tray-next-btn').is_disabled())
        print("date and pages:", 'Dec 27, 2026' in await a.row_text('a') and '3 pages' in await a.row_text('a'))
        print("text pending:", 'Recognizing text…' in await a.row_text('b') and await page.locator('.tray-row[data-id="b"] .tray-add-btn').is_disabled())
        c = await a.row_text('c')
        print("incomplete, without text:", 'Scan incomplete: the scanner stopped early' in c and 'No text found' in c and await page.locator('.tray-row[data-id="c"] .tray-add-btn').is_enabled())
        # The keyboard: a row with Enter.
        await page.focus('.tray-row[data-id="b"] .tray-scan-btn')
        await page.keyboard.press('Enter')
        await page.wait_for_timeout(150)
        print("Enter selects a row, from its first page:", await page.locator('.tray-row.selected[data-id="b"]').count() == 1 and await page.inner_text('#tray-page-count') == '1 / 3')
        # A page that comes late for a scan no longer selected.
        await a.set(holdFile=True)
        await page.click('.tray-row[data-id="c"] .tray-scan-btn')
        await page.click('.tray-row[data-id="a"] .tray-scan-btn')
        await page.evaluate("window.__HUB.fileStatus = 0; window.__RELEASE_FILE()")
        await page.wait_for_timeout(200)
        print("the selected scan's pages, not a late one's:", await page.locator('#tray-pages canvas').get_attribute('data-scan') == 'a')


async def scenario_focus_and_html(p):
    evil = {**scan('a', created='not a date'), "name": '<img src=x onerror=window.__xss=1>'}
    async with App(p, {"scans": [evil, THREE[1]]}, clock=True) as a:
        await a.show()
        print("a name with HTML stays text:", '<img src=x' in await a.row_text('a') and not await a.page.evaluate("!!window.__xss"))
        await a.page.focus('.tray-row[data-id="b"] .tray-delete-btn')
        await a.set(scans=[evil, {**THREE[1], "text": "done"}])
        await a.later(11)
        print("the refresh changed the row:", 'Recognizing' not in await a.row_text('b'))
        print("...and kept the focus:", await a.page.evaluate("document.activeElement.className.includes('tray-delete-btn') && document.activeElement.closest('.tray-row').dataset.id === 'b'"))


async def scenario_languages(p):
    html = open(APP_PATH, encoding='utf-8').read()
    keys = sorted(set(re.findall(r"\bt\('(tray\w+)'", html)) | set(re.findall(r'data-i18n(?:-aria-label)?="(tray\w+)"', html)))
    print("texts of the dialog found:", len(keys) >= 20)
    print("each in seven languages:", all(len(re.findall(rf'\b{k}: "', html)) == 7 for k in keys), [k for k in keys if len(re.findall(rf'\b{k}: "', html)) != 7])
    for lang, title in (('de', 'Neue Scans'), ('hy', 'Նոր սկաններ')):
        async with App(p, {"scans": THREE}, lang=lang) as a:
            await a.show()
            print(f"{lang}:", title in await a.page.inner_text('#tray-dialog'))
            print("...no key or placeholder left:", not re.search(r'tray[A-Z]|\{\w+\}', await a.page.inner_text('#tray-dialog')))


SCENARIOS = [f for n, f in list(globals().items()) if n.startswith('scenario_')]


async def main():
    wanted = sys.argv[1:]
    async with async_playwright() as p:
        for scenario in SCENARIOS:
            if wanted and scenario.__name__.replace('scenario_', '') not in wanted:
                continue
            print(f"--- {scenario.__name__}")
            await scenario(p)

asyncio.run(main())
