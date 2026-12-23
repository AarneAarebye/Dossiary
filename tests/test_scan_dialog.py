import os as _os
_os.chdir(_os.path.dirname(_os.path.abspath(__file__)))  # so relative paths (dossiary.html, stub_studio2.js) work regardless of the CWD this test is invoked from

import os as _os2
APP_PATH = _os2.path.abspath(_os2.path.join('..', 'dossiary.html'))  # tests/ sits alongside dossiary.html at the repo root

import asyncio, json
from playwright.async_api import async_playwright

# A fake fetch playing any number of scan helpers, keyed by base URL.
# config: { '<base url>': { version: 1 | 2 | 'other', token, helper, scanners,
#            legacy (v1 without pairing), forgotten (tokens revoked), down
#            (unreachable), code (pairing code, default '123456'),
#            pairDelayMs (the /pair answer is held back that long),
#            scanResponses: [{status, body} | {network: true}] (consumed one per scan) } }
# Every request is logged in window.__CALLS.
FAKE_HELPERS = """
(config) => {
    window.__CALLS = [];
    window.__HELPERS = config;
    const json = (status, body) => new Response(JSON.stringify(body), { status });
    window.fetch = async (url, opts = {}) => {
        const headers = opts.headers || {};
        window.__CALLS.push({ url, method: opts.method || 'GET', auth: headers.Authorization || null,
                              contentType: headers['Content-Type'] || null, body: opts.body || null });
        const base = Object.keys(window.__HELPERS).find(b => url === b || url.startsWith(b + '/') || url.startsWith(b + '?'));
        if(!base) throw new TypeError('Failed to fetch');
        const H = window.__HELPERS[base];
        if(H.down) throw new TypeError('Failed to fetch');
        const path = url.slice(base.length);
        const valid = !H.forgotten && headers.Authorization === `Bearer ${H.token}`;
        const v2err = (status, message) => json(status, { ok: false, partial: false, message });
        if(path === '/health'){
            if(H.version === 'other') return json(200, { hello: 'world' });
            if(H.version === 2) return json(200, { ok: true, helper: H.helper || 'dossiary-scan-helper-test', version: '1.0.0', protocol: 2, paired: valid });
            return json(200, H.legacy ? { service: 'scanix500-bridge' } : { service: 'scanix500-bridge', paired: valid });
        }
        if(path === '/pair'){
            if(H.pairDelayMs) await new Promise(r => setTimeout(r, H.pairDelayMs));
            const body = JSON.parse(opts.body || '{}');
            if(body.code !== (H.code || '123456')) return H.version === 2 ? v2err(403, 'Choose Pair a browser… and try the new code.') : json(403, { error: "That code isn't right." });
            H.forgotten = false;
            return json(200, { ok: true, token: H.token });
        }
        if(path === '/scanners' && H.version === 2){
            if(!valid) return v2err(401, 'Pair this browser first.');
            return json(200, { scanners: H.scanners || [] });
        }
        if(path.startsWith('/ocr/') && H.version === 2){
            if(!valid) return v2err(401, 'Pair this browser first.');
            const jid = decodeURIComponent(path.slice('/ocr/'.length));
            const queue = (H.ocrResponses || {})[jid];
            const next = queue && queue.length ? queue.shift() : null;
            if(next && next.network) throw new TypeError('Failed to fetch');
            if(next) return json(next.status, next.body);
            if(H.ocrHold) return json(202, { ok: true, state: 'running', position: 0 });
            return json(200, { ok: true, files: [{ name: 'scan.pdf', pages: 1, data: btoa('%PDF-1.4 searchable %TEXTLAYER ' + jid) }] });
        }
        if(path === '/scan' || path.startsWith('/scan?')){
            if(!H.legacy && !valid) return H.version === 2 ? v2err(401, 'Pair this browser first.') : json(401, { error: 'not paired' });
            const req = JSON.parse(opts.body || '{}');
            const next = (H.scanResponses || []).shift();
            if(next && next.network) throw new TypeError('Failed to fetch');
            if(next && next.delayMs) await new Promise(r => setTimeout(r, next.delayMs));
            if(next && next.status) return next.raw ? new Response(next.raw, { status: next.status }) : json(next.status, next.body);
            const n = window.__CALLS.length;
            if(H.version === 2){
                const kind = req.format === 'jpeg' ? ['jpg', 'image/jpeg'] : req.format === 'png' ? ['png', 'image/png'] : null;
                if(kind){
                    const c = document.createElement('canvas'); c.width = 4; c.height = 4;
                    c.getContext('2d').fillRect(0, 0, 2, 2);
                    return json(200, { ok: true, partial: false, message: '1 image scanned.',
                                       files: [{ name: `scan_${n}.${kind[0]}`, pages: 1, data: c.toDataURL(kind[1]).split(',')[1] }] });
                }
                return json(200, { ok: true, partial: false, message: '1 page scanned.',
                                   files: [{ name: `scan_${n}.pdf`, pages: 1, data: btoa('%PDF-1.4 fake v2 ' + n), ...(req.ocr ? { ocrJob: 'job-' + n } : {}) }] });
            }
            return json(200, { ok: true, partial: false, message: 'ok', output_paths: [],
                               files: [{ filename: `scan_${n}.pdf`, content_base64: btoa('%PDF-1.4 fake v1 ' + n) }] });
        }
        return H.version === 2 ? v2err(404, 'Not found.') : json(404, { error: 'not found' });
    };
}
"""

V2_SCANNERS = [
    {"id": "fake:flatbed", "name": "Fake Flatbed", "sources": ["flatbed"], "duplex": False,
     "colorModes": ["color", "gray", "bw"], "resolutions": [150, 300, 600], "extras": []},
    {"id": "fake:feeder", "name": "Fake Feeder", "sources": ["feeder", "flatbed"], "duplex": True,
     "colorModes": ["color", "gray", "bw"], "resolutions": [150, 300, 600], "extras": []},
    {"id": "fake:splitter", "name": "Fake Splitter", "sources": ["feeder"], "duplex": False,
     "colorModes": ["color", "gray", "bw"], "resolutions": [150, 300, 600],
     "extras": ["splitOnBlank", "skipBlankPages", "futureThing"]},
]

V2_OCR_SCANNER = {"id": "fake:ocr", "name": "Fake OCR Scanner", "sources": ["flatbed"], "duplex": False,
                  "colorModes": ["color"], "resolutions": [300], "extras": [], "ocr": {"languages": ["deu", "eng"]}}
PHOTO_FLATBED = {"id": "fake:photo", "name": "Fake Photo", "sources": ["flatbed"], "duplex": False,
                 "colorModes": ["color", "gray", "bw"], "resolutions": [150, 300, 600, 1200], "extras": [],
                 "formats": ["pdf", "jpeg", "png"], "areas": ["a4", "10x15"], "ocr": {"languages": ["deu", "eng"]}}
PHOTO_GLASS = {"id": "fake:glass", "name": "Fake Glass", "sources": ["feeder", "flatbed"], "duplex": True,
               "colorModes": ["color", "gray", "bw"], "resolutions": [150, 300, 600, 1200], "extras": [],
               "formats": ["pdf", "jpeg", "png"], "areas": ["full", "a4", "a5"]}
PHOTO_ODD = {"id": "fake:odd", "name": "Fake Odd", "sources": ["flatbed"], "duplex": False,
             "colorModes": ["color"], "resolutions": [300], "extras": [],
             "formats": ["pdf", "tiff", "jpeg"], "areas": ["a4", "b5", "10x15"]}

L1 = 'http://localhost:8765'
L2 = 'http://localhost:8766'
PHOTO_HELPERS = {L2: {"version": 2, "token": "tok-2", "scanners": [V2_SCANNERS[0], PHOTO_FLATBED, PHOTO_GLASS, PHOTO_ODD]}}


async def open_app(p, tokens=None, lang=None, helpers=None, keep_auto_ocr=False):
    """Opens the app on a fresh seeded library. `tokens` seeds stored pairing
    tokens, `lang` the UI language, `helpers` installs FAKE_HELPERS before the
    library opens (otherwise call it yourself afterwards)."""
    browser = await p.chromium.launch()
    page = await browser.new_page()
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("console", lambda msg: errors.append(f"[console.{msg.type}] {msg.text}") if msg.type == "error" else None)

    async def route_handler(route):
        url = route.request.url
        if 'sql-wasm.js' in url or 'tesseract' in url or 'jspdf' in url or 'pdf.js' in url:
            await route.fulfill(body="/* stubbed */", content_type='application/javascript')
        else:
            await route.continue_()
    await page.route('**/*', route_handler)
    if lang:
        await page.add_init_script(f"localStorage.setItem('dossiary_lang', '{lang}')")
    if keep_auto_ocr:
        await page.add_init_script("window.__STUB_KEEP_SCAN_AUTO_OCR = true")
    await page.add_init_script(open('stub_studio2.js').read())
    await page.goto(f"file://{APP_PATH}")
    await page.wait_for_timeout(200)
    await page.evaluate("(t) => localStorage.setItem('dossiary_scan_tokens', JSON.stringify(t))", tokens or {})
    if helpers is not None:
        await page.evaluate(FAKE_HELPERS, helpers)
    await page.evaluate("window.__TEST_ROOT = window.__makeSeededRoot({}); window.__TEST_ROOT.name = 'TestLib';")
    await page.click('#open-btn')
    await page.wait_for_timeout(300)
    return browser, page, errors


async def calls(page):
    return await page.evaluate("window.__CALLS")


# === Task 1: discovery ===
async def scenario_discovery(p):
    browser, page, errors = await open_app(p)

    # With no fake helpers, the stub's guard makes every helper unreachable --
    # no test ever talks to a real scanix500 running on this machine.
    d = await page.evaluate("window.__DEBUG_scanDiscovery()")
    print("no helpers found when nothing answers:", d['helpers'] == [] and d['choices'] == [])

    await page.evaluate(FAKE_HELPERS, {
        L1: {"version": 1, "token": "tok-1"},
        L2: {"version": 2, "token": "tok-2", "helper": "dossiary-scan-helper-macos",
             "scanners": V2_SCANNERS + [{"id": "ic:ix", "name": "ScanSnap iX500", "sources": ["feeder"], "duplex": True,
                                         "colorModes": ["color"], "resolutions": [300], "extras": []},
                                        {"id": 7, "name": "broken entry"}]},
        'http://localhost:9000': {"version": 2, "token": "tok-9"},
        'http://localhost:9100': {"version": 'other'},
    })
    await page.evaluate("(t) => localStorage.setItem('dossiary_scan_tokens', JSON.stringify(t))",
                        {L1: 'tok-1', L2: 'tok-2'})

    # The manual address is probed too; 127.0.0.1:8765 is the same helper as localhost:8765.
    await page.evaluate("window.__DEBUG_setScanBridgeUrl('http://127.0.0.1:8765/')")
    d = await page.evaluate("window.__DEBUG_scanDiscovery()")
    print("127.0.0.1 manual address isn't probed twice:", [h['url'] for h in d['helpers']] == [L1, L2])

    await page.evaluate("window.__DEBUG_setScanBridgeUrl('http://localhost:9000')")
    d = await page.evaluate("window.__DEBUG_scanDiscovery()")
    by_url = {h['url']: h for h in d['helpers']}
    print("version 1 helper found, paired, with the iX500 entry:",
          by_url[L1]['version'] == 1 and by_url[L1]['paired'] and by_url[L1]['scannerIds'] == ['scanix500'])
    print("version 2 helper found with its valid scanners only:",
          by_url[L2]['version'] == 2 and by_url[L2]['scannerIds'] == ['fake:flatbed', 'fake:feeder', 'fake:splitter', 'ic:ix'])
    print("manual address probed; unpaired version 2 helper lists no scanners:",
          by_url['http://localhost:9000']['paired'] is False and by_url['http://localhost:9000']['scannerIds'] == [])
    labels = [c['label'] for c in d['choices']]
    print("same scanner name on two helpers gets the helper in brackets:",
          'ScanSnap iX500 (scanix500)' in labels and 'ScanSnap iX500 (dossiary-scan-helper-macos)' in labels)
    print("unique names stay plain:", 'Fake Feeder' in labels)
    print("choice keys are '<helper url>|<scanner id>':", f'{L2}|fake:feeder' in [c['key'] for c in d['choices']])

    c = await calls(page)
    health_9000 = [x for x in c if x['url'] == 'http://localhost:9000/health']
    print("no Authorization header without a stored token:", health_9000 and health_9000[-1]['auth'] is None)
    scanners_l2 = [x for x in c if x['url'] == f'{L2}/scanners']
    print("/scanners is asked with the stored token:", scanners_l2 and scanners_l2[-1]['auth'] == 'Bearer tok-2')

    # A helper that forgot this browser answers /scanners with 401 -> not paired.
    await page.evaluate(f"window.__HELPERS['{L2}'].forgotten = true")
    d = await page.evaluate("window.__DEBUG_scanDiscovery()")
    l2 = next(h for h in d['helpers'] if h['url'] == L2)
    print("a 401 from /scanners marks the helper not paired:", l2['paired'] is False and l2['scannerIds'] == [])

    # A manual address where something answers /health but isn't a scan helper.
    await page.evaluate("window.__DEBUG_setScanBridgeUrl('http://localhost:9100')")
    d = await page.evaluate("window.__DEBUG_scanDiscovery()")
    probed = any(x['url'] == 'http://localhost:9100/health' for x in await calls(page))
    print("a /health that isn't a scan helper is probed but ignored:",
          probed and 'http://localhost:9100' not in [h['url'] for h in d['helpers']])

    # Helpers must be on this computer: an address on another machine is never
    # probed, even with something answering there; [::1] counts as this computer.
    await page.evaluate("window.__HELPERS['http://192.168.1.5:8766'] = {version: 2, token: 'tok-lan', scanners: []}")
    await page.evaluate("window.__HELPERS['http://[::1]:9400'] = {version: 2, token: 'tok-v6', scanners: []}")
    await page.evaluate("window.__DEBUG_setScanBridgeUrl('http://192.168.1.5:8766')")
    d = await page.evaluate("window.__DEBUG_scanDiscovery()")
    print("a manual address on another machine is not probed:",
          not any('192.168.1.5' in x['url'] for x in await calls(page))
          and 'http://192.168.1.5:8766' not in [h['url'] for h in d['helpers']])
    for addr in ['https://localhost:8766', 'http://localhost:0', 'http://localhost:70000', 'http://localhost.example.com:8766']:
        await page.evaluate(f"window.__CALLS = []; window.__DEBUG_setScanBridgeUrl({json.dumps(addr)})")
        await page.evaluate("window.__DEBUG_scanDiscovery()")
        urls = [x['url'] for x in await calls(page)]
        print(f"not a loopback http address, not probed ({addr}):", all(u.startswith(L1) or u.startswith(L2) for u in urls))
    await page.evaluate("window.__DEBUG_setScanBridgeUrl('http://[::1]:9400')")
    d = await page.evaluate("window.__DEBUG_scanDiscovery()")
    print("an http://[::1] address is probed:", any(x['url'] == 'http://[::1]:9400/health' for x in await calls(page)))

    print("no page errors:", errors == [])
    await browser.close()


# === Task 2: the dialog, per-scanner settings, remembered settings, nothing found ===
async def scenario_dialog(p):
    browser, page, errors = await open_app(p, tokens={L1: 'tok-1', L2: 'tok-2'})
    await page.evaluate(FAKE_HELPERS, {L1: {"version": 1, "token": "tok-1"},
                                       L2: {"version": 2, "token": "tok-2", "scanners": V2_SCANNERS}})

    await page.evaluate("window.__DEBUG_openScanDialog({})")
    await page.wait_for_timeout(300)
    options = await page.eval_on_selector_all('#scan-dialog-scanner option', 'els => els.map(e => e.textContent)')
    print("dialog lists every found scanner:", options == ['ScanSnap iX500', 'Fake Flatbed', 'Fake Feeder', 'Fake Splitter'])
    print("dialog title:", await page.inner_text('.modal h2') == 'Scan')

    # The iX500 (version 1): no source/color/resolution choices, only split on blank pages.
    print("iX500 shows no source, color or resolution choice:",
          await page.locator('#scan-dialog-source').count() == 0 and await page.locator('#scan-dialog-color').count() == 0
          and await page.locator('#scan-dialog-resolution').count() == 0)
    extras = await page.eval_on_selector_all('.scan-dialog-extra', 'els => els.map(e => e.dataset.extra)')
    print("iX500 offers split on blank pages, unticked:", extras == ['splitOnBlank']
          and not await page.is_checked('.scan-dialog-extra[data-extra=splitOnBlank]'))
    print("iX500 hides two-sided:", not await page.is_visible('#scan-dialog-duplex-wrap'))

    # Fake Feeder: two sources; two-sided only with the feeder.
    await page.select_option('#scan-dialog-scanner', f'{L2}|fake:feeder')
    sources = await page.eval_on_selector_all('#scan-dialog-source option', 'els => els.map(e => e.textContent)')
    print("feeder scanner lists its sources:", sources == ['Document feeder', 'Flatbed'])
    print("two-sided shown with the feeder:", await page.is_visible('#scan-dialog-duplex-wrap'))
    print("two-sided ticked by default (nothing remembered for this scanner):", await page.is_checked('#scan-dialog-duplex'))
    await page.select_option('#scan-dialog-source', 'flatbed')
    print("two-sided hidden and cleared on the flatbed:",
          not await page.is_visible('#scan-dialog-duplex-wrap') and not await page.is_checked('#scan-dialog-duplex'))
    colors = await page.eval_on_selector_all('#scan-dialog-color option', 'els => els.map(e => e.textContent)')
    print("color modes labelled:", colors == ['Color', 'Grayscale', 'Black & white'])
    res = await page.eval_on_selector_all('#scan-dialog-resolution option', 'els => els.map(e => e.textContent)')
    print("resolutions labelled in dpi:", res == ['150 dpi', '300 dpi', '600 dpi'])

    # Fake Splitter: known extras only, the unknown one never shown.
    await page.select_option('#scan-dialog-scanner', f'{L2}|fake:splitter')
    extras = await page.eval_on_selector_all('.scan-dialog-extra', 'els => els.map(e => e.dataset.extra)')
    print("only known extras shown:", extras == ['splitOnBlank', 'skipBlankPages'])
    print("skip blank pages ticked by default, split on blank pages not:",
          await page.is_checked('.scan-dialog-extra[data-extra=skipBlankPages]')
          and not await page.is_checked('.scan-dialog-extra[data-extra=splitOnBlank]'))

    # readScanDialogSettings() + saveLastScanSettings() round trip, then reopening restores them.
    await page.select_option('#scan-dialog-scanner', f'{L2}|fake:feeder')
    await page.select_option('#scan-dialog-source', 'feeder')
    await page.check('#scan-dialog-duplex')
    await page.select_option('#scan-dialog-color', 'gray')
    await page.select_option('#scan-dialog-resolution', '600')
    saved = await page.evaluate("(async () => { const s = window.__DEBUG_readScanDialogSettings(); await window.__DEBUG_saveLastScanSettings(s); return s; })()")
    print("settings read from the dialog:", saved == {"scanner": f"{L2}|fake:feeder", "source": "feeder", "duplex": True,
                                                       "colorMode": "gray", "resolution": 600, "extras": {}})
    db = await page.evaluate("(async () => JSON.parse(await (await (await window.__TEST_ROOT.getFileHandle('library.sqlite')).getFile()).text()))()")
    row = next((r for r in db['settings'] if r['key'] == 'scan_last_settings'), None)
    print("last settings saved in the library:", row is not None and json.loads(row['value']) == saved)

    await page.click('#scan-dialog-cancel-btn')
    await page.evaluate("window.__DEBUG_openScanDialog({})")
    await page.wait_for_timeout(300)
    print("reopening selects the remembered scanner:", await page.eval_on_selector('#scan-dialog-scanner', 'e => e.value') == f'{L2}|fake:feeder')
    print("...and its remembered settings:",
          await page.eval_on_selector('#scan-dialog-source', 'e => e.value') == 'feeder'
          and await page.is_checked('#scan-dialog-duplex')
          and await page.eval_on_selector('#scan-dialog-color', 'e => e.value') == 'gray'
          and await page.eval_on_selector('#scan-dialog-resolution', 'e => e.value') == '600')

    # A remembered split on blank pages comes back ticked, and the button says so.
    await page.click('#scan-dialog-cancel-btn')
    await page.evaluate(f"window.__DEBUG_saveLastScanSettings({{scanner: '{L1}|scanix500', extras: {{splitOnBlank: true}}}})")
    await page.evaluate("window.__DEBUG_openScanDialog({})")
    await page.wait_for_timeout(300)
    print("a remembered split on blank pages comes back ticked:", await page.is_checked('.scan-dialog-extra[data-extra=splitOnBlank]')
          and await page.inner_text('#scan-dialog-start-btn') == 'Scan and split')

    # A remembered scanner that's gone falls back to the first.
    await page.click('#scan-dialog-cancel-btn')
    await page.evaluate(f"window.__DEBUG_saveLastScanSettings({{scanner: '{L2}|fake:gone', extras: {{}}}})")
    await page.evaluate("window.__DEBUG_openScanDialog({})")
    await page.wait_for_timeout(300)
    print("a gone scanner falls back to the first:", await page.eval_on_selector('#scan-dialog-scanner', 'e => e.value') == f'{L1}|scanix500')
    print("Scan button enabled with a scanner:", await page.is_enabled('#scan-dialog-start-btn'))

    # Nothing found: links, address field, Look again with a new address.
    await page.click('#scan-dialog-cancel-btn')
    await page.evaluate(f"window.__HELPERS['{L1}'].down = true; window.__HELPERS['{L2}'].down = true;")
    await page.evaluate("window.__DEBUG_openScanDialog({})")
    await page.wait_for_timeout(300)
    body = await page.inner_text('#scan-dialog-body')
    print("nothing found explains a helper is needed:", 'No scan helper answered' in body)
    print("links to dossiary-scan-helper releases and scanix500:",
          await page.get_attribute('#scan-dialog-helper-link', 'href') == 'https://github.com/AarneAarebye/dossiary-scan-helper/releases'
          and await page.get_attribute('#scan-dialog-scanix500-link', 'href') == 'https://github.com/AarneAarebye/iX500')
    print("Scan button disabled with nothing found:", not await page.is_enabled('#scan-dialog-start-btn'))
    await page.fill('#scan-dialog-address', 'not a url')
    await page.click('#scan-dialog-retry-btn')
    print("an invalid address is refused:", 'http://localhost:8766' in await page.inner_text('#scan-dialog-status'))
    await page.evaluate("window.__HELPERS['http://192.168.1.5:8766'] = {version: 2, token: 'tok-lan', scanners: []}")
    await page.fill('#scan-dialog-address', 'http://192.168.1.5:8766')
    await page.click('#scan-dialog-retry-btn')
    await page.wait_for_timeout(300)
    print("Look again refuses an address on another machine:", 'http://localhost:8766' in await page.inner_text('#scan-dialog-status')
          and not any('192.168.1.5' in x['url'] for x in await calls(page)))
    await page.evaluate("window.__HELPERS['http://localhost:9300'] = {version: 1, token: 'tok-3', legacy: true}")
    await page.fill('#scan-dialog-address', 'http://localhost:9300/')
    await page.click('#scan-dialog-retry-btn')
    await page.wait_for_timeout(300)
    print("Look again finds the helper at the new address:", await page.locator('#scan-dialog-scanner').count() == 1)
    db = await page.evaluate("(async () => JSON.parse(await (await (await window.__TEST_ROOT.getFileHandle('library.sqlite')).getFile()).text()))()")
    print("the new address is saved as scan_bridge_url:",
          next(r['value'] for r in db['settings'] if r['key'] == 'scan_bridge_url') == 'http://localhost:9300')

    print("no page errors:", errors == [])
    await browser.close()

    # German labels.
    browser, page, errors = await open_app(p, tokens={L2: 'tok-2'}, lang='de')
    await page.evaluate(FAKE_HELPERS, {L2: {"version": 2, "token": "tok-2", "scanners": V2_SCANNERS}})
    await page.evaluate("window.__DEBUG_openScanDialog({})")
    await page.wait_for_timeout(300)
    await page.select_option('#scan-dialog-scanner', f'{L2}|fake:feeder')
    print("German dialog title:", await page.inner_text('.modal h2') == 'Scannen')
    print("German source label:", 'Dokumenteneinzug' in await page.inner_text('#scan-dialog-settings'))
    await browser.close()


async def db_state(page):
    return await page.evaluate("(async () => JSON.parse(await (await (await window.__TEST_ROOT.getFileHandle('library.sqlite')).getFile()).text()))()")

async def inbox_names(page):
    return await page.evaluate("""(async () => {
        const dir = await window.__TEST_ROOT.getDirectoryHandle('inbox', {create: true});
        const names = []; for await (const [n] of dir.entries()) names.push(n); return names.sort();
    })()""")

async def start_scan(page, wait=400):
    await page.click('#scan-dialog-start-btn')
    await page.wait_for_timeout(wait)


# === Task 3: scanning through a version 1 helper (scanix500) ===
async def scenario_scan_v1(p):
    browser, page, errors = await open_app(p, tokens={L1: 'tok-1'})
    await page.evaluate(FAKE_HELPERS, {L1: {"version": 1, "token": "tok-1"}})

    await page.click('#scan-btn')
    await page.wait_for_timeout(300)
    print("toolbar Scan opens the scan dialog:", await page.locator('#scan-dialog-scanner').count() == 1)
    print("old port dialog is gone:", await page.locator('#scan-connect-port').count() == 0)
    await start_scan(page)
    c = await calls(page)
    scan = [x for x in c if '/scan?' in x['url']]
    print("version 1 request with split_on_blank=false:",
          len(scan) == 1 and scan[0]['url'] == f'{L1}/scan?skip_blank_filter=false&skip_ocr=false&split_on_blank=false'
          and scan[0]['method'] == 'POST' and scan[0]['auth'] == 'Bearer tok-1' and scan[0]['body'] is None)
    print("dialog closes after a successful scan:", await page.locator('#scan-dialog-body').count() == 0)
    db = await db_state(page)
    print("the scan became an Inbox document:", len(db['documents']) == 1 and int(db['documents'][0]['needs_review']) == 1)
    print("Inbox view shown:", await page.get_attribute('#nav-item-inbox', 'class') and 'active' in await page.get_attribute('#nav-item-inbox', 'class'))
    print("inbox/ folder emptied again:", await inbox_names(page) == [])

    # Split on blank pages ticked -> split_on_blank=true; several files all arrive.
    await page.evaluate(f"""window.__HELPERS['{L1}'].scanResponses = [{{status: 200, body: {{ok: true, partial: false, message: 'ok', output_paths: [],
        files: [{{filename: 'a.pdf', content_base64: btoa('%PDF-1.4 A')}}, {{filename: 'b.pdf', content_base64: btoa('%PDF-1.4 B')}}]}}}}]""")
    await page.click('#scan-btn')
    await page.wait_for_timeout(300)
    await page.check('.scan-dialog-extra[data-extra=splitOnBlank]')
    await start_scan(page)
    c = await calls(page)
    print("split on blank pages sends split_on_blank=true:", c[[i for i, x in enumerate(c) if '/scan?' in x['url']][-1]]['url'].endswith('split_on_blank=true'))
    db = await db_state(page)
    print("every file of a multi-file result is added:", len(db['documents']) == 3)

    # A file already staged under the same name is never overwritten.
    await page.evaluate("""(async () => {
        const dir = await window.__TEST_ROOT.getDirectoryHandle('inbox', {create: true});
        const fh = await dir.getFileHandle('same.pdf', {create: true}); const w = await fh.createWritable(); await w.write('%PDF-1.4 staged'); await w.close();
    })()""")
    await page.evaluate(f"""window.__HELPERS['{L1}'].scanResponses = [{{status: 200, body: {{ok: true, partial: false, message: 'ok', output_paths: [],
        files: [{{filename: 'same.pdf', content_base64: btoa('%PDF-1.4 scanned')}}]}}}}]""")
    await page.click('#scan-btn')
    await page.wait_for_timeout(300)
    await start_scan(page)
    db = await db_state(page)
    print("a same-named staged file and the scan both become documents:", len(db['documents']) == 5)

    # Partial result: files added, the helper's message is the final status line.
    await page.evaluate(f"""window.__HELPERS['{L1}'].scanResponses = [{{status: 200, body: {{ok: false, partial: true, message: 'Multi-feed at sheet 3', output_paths: [],
        files: [{{filename: 'p.pdf', content_base64: btoa('%PDF-1.4 partial')}}]}}}}]""")
    await page.click('#scan-btn')
    await page.wait_for_timeout(300)
    await start_scan(page)
    db = await db_state(page)
    status = await page.inner_text('#status')
    print("partial result still adds its file:", len(db['documents']) == 6)
    print("partial result shows the helper's message:", 'Multi-feed at sheet 3' in status)

    # Hard failure: message in the dialog and on the status line, dialog stays open, nothing added.
    await page.evaluate(f"""window.__HELPERS['{L1}'].scanResponses = [{{status: 200, body: {{ok: false, partial: false, message: 'Scanner not found', output_paths: []}}}}]""")
    await page.click('#scan-btn')
    await page.wait_for_timeout(300)
    await start_scan(page)
    print("hard failure keeps the dialog open with the message:", 'Scanner not found' in await page.inner_text('#scan-dialog-status'))
    print("hard failure adds nothing:", len((await db_state(page))['documents']) == 6)
    print("status line shows the failure:", 'Scanner not found' in await page.inner_text('#status'))

    # 404 from a version 1 helper: outdated scanix500.
    await page.evaluate(f"window.__HELPERS['{L1}'].scanResponses = [{{status: 404, body: {{error: 'not found'}}}}]")
    await start_scan(page)
    print("404 names an outdated scanix500:", 'scanix500' in await page.inner_text('#scan-dialog-status'))

    # 409: a scan is already running.
    await page.evaluate(f"window.__HELPERS['{L1}'].scanResponses = [{{status: 409, body: {{error: 'a scan is already in progress'}}}}]")
    await start_scan(page)
    print("409 says a scan is already running:", 'already in progress' in await page.inner_text('#scan-dialog-status'))

    # Network failure mid-scan: the helper is named, dialog stays open.
    await page.evaluate(f"window.__HELPERS['{L1}'].scanResponses = [{{network: true}}]")
    await start_scan(page)
    print("unreachable helper named in the dialog:", L1 in await page.inner_text('#scan-dialog-status'))

    # Not JSON / no files array: a bad answer, nothing added.
    await page.evaluate(f"window.__HELPERS['{L1}'].scanResponses = [{{status: 200, raw: 'not valid json'}}]")
    await start_scan(page)
    print("a non-JSON answer is reported:", "doesn’t understand" in await page.inner_text('#scan-dialog-status'))
    await page.evaluate(f"window.__HELPERS['{L1}'].scanResponses = [{{status: 200, body: {{ok: true, partial: false, message: 'x', output_paths: []}}}}]")
    await start_scan(page)
    print("an ok answer without files is reported, nothing added:",
          "doesn’t understand" in await page.inner_text('#scan-dialog-status') and len((await db_state(page))['documents']) == 6)

    # While a scan runs: button reads Scanning…, toolbar buttons disabled, Escape/close/backdrop blocked.
    await page.evaluate(f"window.__HELPERS['{L1}'].scanResponses = [{{delayMs: 2300, status: 200, body: {{ok: false, partial: false, message: 'slow fail'}}}}]")
    await page.click('#scan-dialog-start-btn')
    await page.wait_for_timeout(150)
    dialog_status = await page.inner_text('#scan-dialog-status')
    print("the dialog counts the scan time from 0:00, with a hint:",
          dialog_status.startswith('Scanning… 0:00') and 'few minutes' in dialog_status)
    await page.wait_for_timeout(1200)
    print("...counting up every second, on the status line too:",
          (await page.inner_text('#scan-dialog-status')).startswith('Scanning… 0:01')
          and (await page.inner_text('#status')).strip().startswith('Scanning… 0:01'))
    print("Scan button reads Scanning… while scanning:", await page.inner_text('#scan-dialog-start-btn') == 'Scanning…'
          and not await page.is_enabled('#scan-dialog-start-btn'))
    print("toolbar Scan button disabled while scanning:", not await page.is_enabled('#scan-btn'))
    await page.keyboard.press('Escape')
    await page.click('#modal-close-btn')
    await page.mouse.click(5, 5)
    print("Escape, close and backdrop don't close it mid-scan:", await page.locator('#scan-dialog-body').count() == 1)
    await page.wait_for_timeout(1200)
    print("the timer stops and the helper's message replaces it:", await page.inner_text('#scan-dialog-status') != ''
          and 'Scanning' not in await page.inner_text('#scan-dialog-status'))
    print("everything re-enabled afterwards:", await page.is_enabled('#scan-dialog-start-btn') and await page.is_enabled('#scan-btn')
          and await page.inner_text('#scan-dialog-start-btn') == 'Scan and split')  # split was ticked for an earlier scan, so it's remembered
    await page.keyboard.press('Escape')
    print("Escape closes it again once idle:", await page.locator('#scan-dialog-body').count() == 0)

    print("no page errors:", errors == [])
    await browser.close()


# === Task 3: scanning through a version 2 helper ===
async def scenario_scan_v2(p):
    browser, page, errors = await open_app(p, tokens={L2: 'tok-2'})
    await page.evaluate(FAKE_HELPERS, {L2: {"version": 2, "token": "tok-2", "scanners": V2_SCANNERS}})

    await page.click('#scan-btn')
    await page.wait_for_timeout(300)
    await page.select_option('#scan-dialog-scanner', f'{L2}|fake:feeder')
    await page.select_option('#scan-dialog-source', 'feeder')
    await page.check('#scan-dialog-duplex')
    await page.select_option('#scan-dialog-color', 'gray')
    await page.select_option('#scan-dialog-resolution', '300')
    await start_scan(page)
    c = await calls(page)
    scan = [x for x in c if x['url'] == f'{L2}/scan']
    body = json.loads(scan[0]['body']) if scan else None
    print("version 2 request is a JSON POST /scan with the token:",
          len(scan) == 1 and scan[0]['method'] == 'POST' and scan[0]['contentType'] == 'application/json' and scan[0]['auth'] == 'Bearer tok-2')
    print("body carries exactly the chosen settings:",
          body == {"scanner": "fake:feeder", "format": "pdf", "extras": {}, "source": "feeder", "colorMode": "gray", "resolution": 300, "duplex": True})
    db = await db_state(page)
    print("the version 2 result ({name, data}) became a document:", len(db['documents']) == 1)
    last = json.loads(next(r['value'] for r in db['settings'] if r['key'] == 'scan_last_settings'))
    print("the used settings are remembered:", last['scanner'] == f'{L2}|fake:feeder' and last['colorMode'] == 'gray' and last['duplex'] is True)

    # Extras: known ones sent as booleans, the unknown one never sent.
    await page.click('#scan-btn')
    await page.wait_for_timeout(300)
    await page.select_option('#scan-dialog-scanner', f'{L2}|fake:splitter')
    await page.check('.scan-dialog-extra[data-extra=splitOnBlank]')
    await start_scan(page)
    body = json.loads([x for x in await calls(page) if x['url'] == f'{L2}/scan'][-1]['body'])
    print("extras sent as known booleans only:", body['extras'] == {"splitOnBlank": True, "skipBlankPages": True})
    print("two-sided false for a scanner without duplex:", body['duplex'] is False)

    # Version 2 errors show the helper's message: 422, 503, 500.
    for status, message in [(422, 'This scanner has no 1200 dpi.'), (503, 'Scanner offline.'), (500, 'No paper in the feeder.')]:
        await page.evaluate(f"window.__HELPERS['{L2}'].scanResponses = [{{status: {status}, body: {{ok: false, partial: false, message: {json.dumps(message)}}}}}]")
        await page.click('#scan-btn')
        await page.wait_for_timeout(300)
        await start_scan(page)
        print(f"{status} shows the helper's message in the dialog:", message in await page.inner_text('#scan-dialog-status'))
        await page.keyboard.press('Escape')

    # A version 2 partial result.
    await page.evaluate(f"""window.__HELPERS['{L2}'].scanResponses = [{{status: 200, body: {{ok: false, partial: true, message: 'Paper jam after page 2.',
        files: [{{name: 'jam.pdf', pages: 2, data: btoa('%PDF-1.4 jam')}}]}}}}]""")
    await page.click('#scan-btn')
    await page.wait_for_timeout(300)
    await start_scan(page)
    db = await db_state(page)
    print("version 2 partial result added with its message:", len(db['documents']) == 3 and 'Paper jam' in await page.inner_text('#status'))

    # The inbox can't be written: the dialog stays open and says which file and
    # why; nothing is added. Once writable again, the next scan goes through.
    await page.evaluate(f"""window.__HELPERS['{L2}'].scanResponses = [{{status: 200, body: {{ok: true, partial: false, message: '1 page scanned.',
        files: [{{name: 'locked.pdf', pages: 1, data: btoa('%PDF-1.4 locked')}}]}}}}]""")
    await page.evaluate("(async () => { (await window.__TEST_ROOT.getDirectoryHandle('inbox', {create: true})).readOnly = true; })()")
    await page.click('#scan-btn')
    await page.wait_for_timeout(300)
    await start_scan(page)
    dialog_msg = await page.inner_text('#scan-dialog-status') if await page.locator('#scan-dialog-status').count() else ''
    print("unwritable inbox: the dialog stays open:", await page.locator('#scan-dialog-body').count() == 1)
    print("unwritable inbox: the message names the file and the reason:",
          'TestLib/inbox/locked.pdf' in dialog_msg and 'read-only' in dialog_msg)
    print("unwritable inbox: the status line says the same:", 'TestLib/inbox/locked.pdf' in await page.inner_text('#status'))
    print("unwritable inbox: no document added:", len((await db_state(page))['documents']) == 3)
    await page.evaluate("(async () => { (await window.__TEST_ROOT.getDirectoryHandle('inbox')).readOnly = false; })()")
    await start_scan(page)
    print("writable again: the next scan is added and the dialog closes:",
          len((await db_state(page))['documents']) == 4 and await page.locator('#scan-dialog-body').count() == 0)

    # library.sqlite can't be written: remembering the settings fails, but the
    # scan still runs and the status line doesn't stay on "Scanning…".
    await page.evaluate("(async () => { (await window.__TEST_ROOT.getFileHandle('library.sqlite')).readOnly = true; })()")
    before = len([x for x in await calls(page) if x['url'] == f'{L2}/scan'])
    await page.click('#scan-btn')
    await page.wait_for_timeout(300)
    await start_scan(page, wait=600)
    after = len([x for x in await calls(page) if x['url'] == f'{L2}/scan'])
    print("read-only library.sqlite: the scan still happens:", after == before + 1)
    status = await page.inner_text('#status')
    print("read-only library.sqlite: status not stuck on Scanning…:", 'Scanning' not in status and status.strip() != '')
    print("read-only library.sqlite: the Scan buttons are enabled again:", await page.is_enabled('#scan-btn'))
    await page.evaluate("(async () => { (await window.__TEST_ROOT.getFileHandle('library.sqlite')).readOnly = false; })()")

    print("no page errors:", errors == [])
    await browser.close()


# === Task 4: pairing inside the dialog (both protocol versions) ===
async def scenario_pairing(p):
    browser, page, errors = await open_app(p)
    await page.evaluate(FAKE_HELPERS, {L1: {"version": 1, "token": "tok-1"},
                                       L2: {"version": 2, "token": "tok-2", "helper": "dossiary-scan-helper-macos", "scanners": V2_SCANNERS}})

    await page.click('#scan-btn')
    await page.wait_for_timeout(300)
    rows = await page.eval_on_selector_all('.scan-pair-row', 'els => els.map(e => e.dataset.url)')
    print("both unpaired helpers get a pair row:", rows == [L1, L2])
    names = await page.inner_text('#scan-dialog-body')
    print("rows name the helpers:", 'scanix500: not paired yet' in names and 'dossiary-scan-helper-macos: not paired yet' in names)
    print("pairing instructions shown:", 'Pair a Browser' in await page.inner_text('#scan-pair-hint'))
    print("no scanner yet, Scan disabled:", await page.locator('#scan-dialog-scanner').count() == 0 and not await page.is_enabled('#scan-dialog-start-btn'))
    print("no scan request sent:", not any('/scan' in x['url'] and '/scanners' not in x['url'] for x in await calls(page)))

    row1 = f'.scan-pair-row[data-url="{L1}"]'
    await page.fill(f'{row1} .scan-pair-code', '12a')
    await page.click(f'{row1} .scan-pair-btn')
    await page.wait_for_timeout(150)
    print("malformed code refused without asking the helper:",
          'Enter the 6-digit code' in await page.inner_text(f'{row1} .scan-pair-status')
          and not any(x['url'].endswith('/pair') for x in await calls(page)))
    await page.fill(f'{row1} .scan-pair-code', '999999')
    await page.click(f'{row1} .scan-pair-btn')
    await page.wait_for_timeout(200)
    print("wrong code says it didn't work:", "didn't work" in await page.inner_text(f'{row1} .scan-pair-status'))

    await page.fill(f'{row1} .scan-pair-code', '123 456')
    await page.press(f'{row1} .scan-pair-code', 'Enter')
    await page.wait_for_timeout(400)
    pair = [x for x in await calls(page) if x['url'] == f'{L1}/pair'][-1]
    print("right code posted as JSON {code, client}:",
          json.loads(pair['body']) == {"code": "123456", "client": "Dossiary"} and pair['contentType'] == 'application/json' and pair['auth'] is None)
    tokens = await page.evaluate("JSON.parse(localStorage.getItem('dossiary_scan_tokens'))")
    print("token stored under the helper's address:", tokens.get(L1) == 'tok-1')
    print("paired helper's scanner appears, the other row stays:",
          await page.eval_on_selector_all('#scan-dialog-scanner option', 'els => els.map(e => e.value)') == [f'{L1}|scanix500']
          and await page.eval_on_selector_all('.scan-pair-row', 'els => els.map(e => e.dataset.url)') == [L2])
    print("Scan enabled once a scanner is there:", await page.is_enabled('#scan-dialog-start-btn'))

    # Pair the version 2 helper too; its scanners join the list.
    row2 = f'.scan-pair-row[data-url="{L2}"]'
    await page.fill(f'{row2} .scan-pair-code', '123456')
    await page.click(f'{row2} .scan-pair-btn')
    await page.wait_for_timeout(400)
    opts = await page.eval_on_selector_all('#scan-dialog-scanner option', 'els => els.map(e => e.value)')
    print("version 2 pairing adds its scanners, keeps the selection:",
          len(opts) == 4 and await page.eval_on_selector('#scan-dialog-scanner', 'e => e.value') == f'{L1}|scanix500'
          and await page.locator('.scan-pair-row').count() == 0)

    await start_scan(page)
    scan = [x for x in await calls(page) if '/scan?' in x['url']][-1]
    print("scan carries the new token:", scan['auth'] == 'Bearer tok-1')

    # The helper forgets its browsers: the scan answers 401, the token is dropped
    # and the pair row comes back; pairing again lets the next scan through.
    await page.evaluate(f"window.__HELPERS['{L1}'].forgotten = true")
    await page.click('#scan-btn')
    await page.wait_for_timeout(300)
    # /health already says not paired, so the row is there before any scan:
    print("a forgotten browser shows the pair row on opening:", await page.locator(row1).count() == 1)
    await page.keyboard.press('Escape')
    # Make /health still look paired so the stale token reaches /scan and gets a 401.
    await page.evaluate(f"""(() => {{ const f = window.fetch; window.fetch = async (url, opts = {{}}) => {{
        if(url === '{L1}/health') return new Response(JSON.stringify({{service: 'scanix500-bridge', paired: true}}), {{status: 200}});
        return f(url, opts); }}; }})()""")
    await page.click('#scan-btn')
    await page.wait_for_timeout(300)
    await page.select_option('#scan-dialog-scanner', f'{L1}|scanix500')
    await start_scan(page)
    tokens = await page.evaluate("JSON.parse(localStorage.getItem('dossiary_scan_tokens'))")
    print("a 401 drops the stale token:", L1 not in tokens)
    print("...and says to pair again:", 'Pair it again' in await page.inner_text('#scan-dialog-status'))
    await page.keyboard.press('Escape')

    # Two helpers paired "at once": the first /pair answer is held back, the
    # second pairing finishes first and redraws the dialog -- the first token
    # must still be stored, and its scanner appear.
    await browser.close()
    browser, page, errors = await open_app(p)
    await page.evaluate(FAKE_HELPERS, {L1: {"version": 1, "token": "tok-1", "pairDelayMs": 800},
                                       L2: {"version": 2, "token": "tok-2", "scanners": V2_SCANNERS}})
    await page.click('#scan-btn')
    await page.wait_for_timeout(300)
    await page.fill(f'{row1} .scan-pair-code', '123456')
    await page.click(f'{row1} .scan-pair-btn')
    await page.fill(f'{row2} .scan-pair-code', '123456')
    await page.click(f'{row2} .scan-pair-btn')
    await page.wait_for_timeout(1400)
    tokens = await page.evaluate("JSON.parse(localStorage.getItem('dossiary_scan_tokens'))")
    print("pairing two helpers at once stores both tokens:", tokens.get(L1) == 'tok-1' and tokens.get(L2) == 'tok-2')
    opts = await page.eval_on_selector_all('#scan-dialog-scanner option', 'els => els.map(e => e.value)')
    print("...and both helpers' scanners are listed, no pair rows left:",
          f'{L1}|scanix500' in opts and len(opts) == 4 and await page.locator('.scan-pair-row').count() == 0)
    print("no page errors:", errors == [])

    # A pre-0.3.0 scanix500 (no `paired` field) scans without any pairing or header.
    await browser.close()
    browser, page, errors = await open_app(p)
    await page.evaluate(FAKE_HELPERS, {L1: {"version": 1, "token": "x", "legacy": True}})
    await page.click('#scan-btn')
    await page.wait_for_timeout(300)
    print("legacy bridge: no pair row:", await page.locator('.scan-pair-row').count() == 0)
    await start_scan(page)
    scan = [x for x in await calls(page) if '/scan?' in x['url']]
    print("legacy bridge scans without an Authorization header:", len(scan) == 1 and scan[0]['auth'] is None)
    print("no page errors:", errors == [])
    await browser.close()

    # German.
    browser, page, errors = await open_app(p, lang='de')
    await page.evaluate(FAKE_HELPERS, {L1: {"version": 1, "token": "tok-1"}})
    await page.click('#scan-btn')
    await page.wait_for_timeout(300)
    print("German pair row:", 'noch nicht gekoppelt' in await page.inner_text('#scan-dialog-body')
          and await page.inner_text('.scan-pair-btn') == 'Koppeln')
    await browser.close()


# === One Scan button: split on blank pages in the dialog (Scan Multi merged in) ===
async def scenario_split(p):
    browser, page, errors = await open_app(p, tokens={L2: 'tok-2'}, helpers={L2: {"version": 2, "token": "tok-2", "scanners": V2_SCANNERS}})
    await page.wait_for_timeout(300)
    print("no Scan Multi button any more:", await page.locator('#scan-multi-btn').count() == 0 and await page.is_visible('#scan-btn'))
    print("opening a library asks no scan helper anything:", await calls(page) == [])

    split = '.scan-dialog-extra[data-extra=splitOnBlank]'
    skip = '.scan-dialog-extra[data-extra=skipBlankPages]'
    await page.click('#scan-btn')
    await page.wait_for_timeout(300)
    await page.select_option('#scan-dialog-scanner', f'{L2}|fake:splitter')
    print("split unticked, button reads Scan:", not await page.is_checked(split) and await page.inner_text('#scan-dialog-start-btn') == 'Scan')
    print("the option names the stack and blank sheets:", 'Split the stack at blank sheets' in await page.inner_text('#scan-dialog-settings'))
    print("its hint is always shown and starts with Scan Multi:", await page.is_visible('#scan-split-hint')
          and (await page.inner_text('#scan-split-hint')).startswith('Scan Multi: put a blank sheet'))
    print("skip blank pages has its own hint:", await page.is_visible('#scan-skip-hint')
          and 'blank backs of one-sided letters' in await page.inner_text('#scan-skip-hint'))
    print("the options table starts folded:", await page.is_visible('#scan-options-help-toggle') and not await page.is_visible('#scan-options-help'))
    await page.click('#scan-options-help-toggle')
    rows = await page.eval_on_selector_all('#scan-options-help tbody tr', 'els => els.map(e => e.innerText.replace(/\\s+/g, " ").trim())')
    print("clicking the link shows the four combinations:", await page.is_visible('#scan-options-help')
          and await page.get_attribute('#scan-options-help-toggle', 'aria-expanded') == 'true'
          and rows == ['✓ ✓ One document per letter, blank backs removed', '✓ – One document per letter, blank backs kept',
                       '– ✓ One document, all blank pages removed, separator sheets too', '– – One document with every page'])
    if __import__('sys').argv[1:]: await page.screenshot(path=__import__('sys').argv[1])
    await page.click('#scan-options-help-toggle')
    print("clicking again folds it:", not await page.is_visible('#scan-options-help'))
    await page.select_option('#scan-dialog-scanner', f'{L2}|fake:feeder')
    print("no table for a scanner without both options:", await page.locator('#scan-options-help-toggle').count() == 0)
    await page.select_option('#scan-dialog-scanner', f'{L2}|fake:splitter')
    await page.uncheck(skip)
    await page.check(split)
    print("ticking split ticks skip blank pages too:", await page.is_checked(skip))
    print("...the button reads Scan and split:", await page.inner_text('#scan-dialog-start-btn') == 'Scan and split')
    print("...and the hint explains the separator sheet:", await page.is_visible('#scan-split-hint')
          and 'nothing on either side' in await page.inner_text('#scan-split-hint'))
    await page.uncheck(skip)
    print("skip can be unticked again, split stays:", not await page.is_checked(skip) and await page.is_checked(split))
    await page.uncheck(split)
    print("unticking split: button reads Scan:", await page.inner_text('#scan-dialog-start-btn') == 'Scan')

    await page.check(split)
    await start_scan(page)
    scan = [x for x in await calls(page) if x['url'] == f'{L2}/scan'][-1]
    print("the scan asks to split and skip blank pages:", json.loads(scan['body'])['extras'] == {"splitOnBlank": True, "skipBlankPages": True})
    await page.click('#scan-btn')
    await page.wait_for_timeout(300)
    print("reopening remembers split, with its button text and hint:", await page.is_checked(split)
          and await page.inner_text('#scan-dialog-start-btn') == 'Scan and split' and await page.is_visible('#scan-split-hint'))
    await page.keyboard.press('Escape')

    await page.click('#tools-btn')
    await page.click('#toolbar-buttons-btn')
    await page.wait_for_timeout(200)   # opens once the file on disk was checked
    keys = await page.eval_on_selector_all('.toolbar-buttons-list input', 'els => els.map(e => e.dataset.key)')
    print("Toolbar buttons… no longer lists Scan Multi:", 'scan-multi' not in keys and 'scan' in keys)
    await page.click('#toolbar-buttons-done-btn')
    print("no page errors:", errors == [])
    await browser.close()

    # A library that had hidden Scan Multi opens without trouble.
    browser, page, errors = await open_app(p)
    await page.evaluate("""() => { window.__DEBUG_dbRun("INSERT OR REPLACE INTO settings (key, value) VALUES ('hidden_toolbar_buttons', ?)", ['["scan-multi"]']);
                                  return window.__DEBUG_loadDocumentsFromDb(); }""")
    await page.wait_for_timeout(200)
    print("an old hidden Scan Multi setting is harmless:", errors == [] and await page.is_visible('#scan-btn'))
    await browser.close()

    browser, page, errors = await open_app(p, tokens={L2: 'tok-2'}, lang='de', helpers={L2: {"version": 2, "token": "tok-2", "scanners": V2_SCANNERS}})
    await page.click('#scan-btn')
    await page.wait_for_timeout(300)
    await page.select_option('#scan-dialog-scanner', f'{L2}|fake:splitter')
    await page.check(split)
    print("German button text:", await page.inner_text('#scan-dialog-start-btn') == 'Scannen und trennen')
    print("German option and hint:", 'Stapel an leeren Blättern trennen' in await page.inner_text('#scan-dialog-settings')
          and 'Scan Multi' in await page.inner_text('#scan-split-hint'))
    print("German skip hint:", 'leeren Rückseiten' in await page.inner_text('#scan-skip-hint'))
    print("German options link:", await page.inner_text('#scan-options-help-toggle') == 'Was bewirken diese Optionen?')
    await browser.close()



# === Background OCR for scans, task 1: settings, request, job rows ===
async def scenario_ocr_request(p):
    browser, page, errors = await open_app(p, tokens={L2: 'tok-2'}, keep_auto_ocr=True)
    await page.evaluate(FAKE_HELPERS, {L2: {"version": 2, "token": "tok-2", "scanners": V2_SCANNERS + [V2_OCR_SCANNER]}})
    await page.evaluate("window.__DEBUG_holdOcrJobs(true)")  # these checks look at the rows as queued

    async def scan_with(scanner_id):
        await page.click('#scan-btn')
        await page.wait_for_timeout(300)
        await page.select_option('#scan-dialog-scanner', f'{L2}|{scanner_id}')
        await start_scan(page, wait=600)
        return json.loads([x for x in await calls(page) if x['url'] == f'{L2}/scan'][-1]['body'])

    async def set_setting(select_id_or_none, value=None, untick=False):
        await page.click('#tools-btn')
        await page.click('#manage-fields-btn')
        await page.wait_for_timeout(200)
        if untick:
            await page.uncheck('#fs-scan-auto-ocr')
        else:
            await page.select_option(select_id_or_none, value)
        await page.wait_for_timeout(200)
        await page.keyboard.press('Escape')
        await page.wait_for_timeout(100)

    # 1. Field Settings shows the defaults.
    await page.click('#tools-btn')
    await page.click('#manage-fields-btn')
    await page.wait_for_timeout(200)
    print("Field Settings: auto OCR ticked by default:", await page.is_checked('#fs-scan-auto-ocr'))
    print("Field Settings: OCR language is Auto (eng+deu):", await page.input_value('#fs-scan-ocr-lang') == 'eng+deu')
    await page.keyboard.press('Escape')
    await page.wait_for_timeout(100)

    # 2 + 3. An OCR scanner: ocr requested, languages in setting order, job row.
    body = await scan_with('fake:ocr')
    print("OCR scanner: request has ocr true:", body.get('ocr') is True)
    print("OCR scanner: request has ocrLanguages eng, deu:", body.get('ocrLanguages') == ['eng', 'deu'])
    db = await db_state(page)
    rows = await page.evaluate("window.__DEBUG_ocrJobRows()")
    doc = db['documents'][-1]
    print("one job row after the OCR scan:", len(rows) == 1)
    print("job row: document, helper, job id:", len(rows) == 1 and rows[0]['document_id'] == doc['id'] and rows[0]['helper_url'] == L2 and rows[0]['job_id'].startswith('job-'))
    print("job row: file_hash is the document's:", len(rows) == 1 and rows[0]['file_hash'] == doc['file_hash'] and bool(doc['file_hash']))

    # 4. A scanner without ocr: no fields sent, fallback row (job_id null).
    body = await scan_with('fake:flatbed')
    print("non-OCR scanner: no ocr field:", 'ocr' not in body)
    print("non-OCR scanner: no ocrLanguages field:", 'ocrLanguages' not in body)
    rows = await page.evaluate("window.__DEBUG_ocrJobRows()")
    db = await db_state(page)
    doc = db['documents'][-1]
    fallback = [r for r in rows if r['document_id'] == doc['id']]
    print("non-OCR scan: fallback row with null job_id:", len(fallback) == 1 and fallback[0]['job_id'] is None and fallback[0]['helper_url'] is None)

    # 5. Language setting.
    await set_setting('#fs-scan-ocr-lang', 'deu')
    body = await scan_with('fake:ocr')
    print("language deu: ocrLanguages is [deu]:", body.get('ocrLanguages') == ['deu'])
    await set_setting('#fs-scan-ocr-lang', 'fra')
    body = await scan_with('fake:ocr')
    print("language fra (not offered): no ocrLanguages:", 'ocrLanguages' not in body and body.get('ocr') is True)

    # 6. Switched off.
    await set_setting(None, untick=True)
    db = await db_state(page)
    print("unticking saves scan_auto_ocr 0:", next(r['value'] for r in db['settings'] if r['key'] == 'scan_auto_ocr') == '0')
    before = len(await page.evaluate("window.__DEBUG_ocrJobRows()"))
    body = await scan_with('fake:ocr')
    print("off: no ocr field:", 'ocr' not in body and 'ocrLanguages' not in body)
    print("off: no new job rows:", len(await page.evaluate("window.__DEBUG_ocrJobRows()")) == before)

    print("no page errors:", errors == [])
    await browser.close()

    # 7. Stub default: scan_auto_ocr '0'.
    browser, page, errors = await open_app(p, tokens={L2: 'tok-2'})
    await page.evaluate(FAKE_HELPERS, {L2: {"version": 2, "token": "tok-2", "scanners": V2_SCANNERS + [V2_OCR_SCANNER]}})
    body = await scan_with('fake:ocr')
    print("stub default: no ocr field:", 'ocr' not in body)
    print("stub default: no job rows:", await page.evaluate("window.__DEBUG_ocrJobRows()") == [])
    print("no page errors:", errors == [])
    await browser.close()


# === Background OCR for scans, task 2: the job runner ===
READ_FILE_JS = """async (path) => {
    let dir = window.__TEST_ROOT;
    const parts = path.split('/');
    for (const part of parts.slice(0, -1)) dir = await dir.getDirectoryHandle(part);
    return await (await (await dir.getFileHandle(parts[parts.length - 1])).getFile()).text();
}"""
WRITE_FILE_JS = """async ([path, text]) => {
    let dir = window.__TEST_ROOT;
    const parts = path.split('/');
    for (const part of parts.slice(0, -1)) dir = await dir.getDirectoryHandle(part);
    const w = await (await dir.getFileHandle(parts[parts.length - 1])).createWritable();
    await w.write(new TextEncoder().encode(text)); await w.close();
}"""
OCR_HELPERS = {L2: {"version": 2, "token": "tok-2", "scanners": [V2_OCR_SCANNER]}}


async def ocr_scan(page, queue=None, prestage=False):
    """Scans with the OCR scanner; `queue` (a list of /ocr answers) is set for
    the job this scan will get ('job-<n>', n = requests so far + 1)."""
    await page.click('#scan-btn')
    await page.wait_for_timeout(300)
    n = len(await calls(page)) + 1
    job = f'job-{n}'
    if queue is not None:
        await page.evaluate("([j, q]) => { window.__HELPERS['%s'].ocrResponses = Object.assign(window.__HELPERS['%s'].ocrResponses || {}, {[j]: q}); }" % (L2, L2), [job, queue])
    if prestage:
        await page.evaluate("(name) => window.__addInboxFile(window.__TEST_ROOT, name)", f'scan_{n}.pdf')
    await start_scan(page, wait=700)
    await run_pass(page)  # the runner is held: this is the pass right after the scan
    db = await db_state(page)
    return job, db['documents'][-1]


async def doc_row(page, doc_id):
    db = await db_state(page)
    return next(d for d in db['documents'] if d['id'] == doc_id)


async def ocr_rows(page):
    return await page.evaluate("window.__DEBUG_ocrJobRows()")


async def wait_fallback_done(page, doc_id, tries=40):
    for _ in range(tries):
        await page.wait_for_timeout(100)
        if await page.evaluate("window.__DEBUG_ocrFallbackIdle()") and not any(r['document_id'] == doc_id for r in await ocr_rows(page)):
            return True
    return False


async def run_pass(page):
    await page.evaluate("window.__DEBUG_runOcrJobPass()")
    await page.wait_for_timeout(150)


async def scenario_ocr_jobs(p):
    browser, page, errors = await open_app(p, tokens={L2: 'tok-2'}, keep_auto_ocr=True)
    await page.evaluate(FAKE_HELPERS, OCR_HELPERS)
    await page.evaluate("window.__DEBUG_holdOcrJobs(true)")  # no timer: every pass is explicit
    ACCEPT = {"status": 202, "body": {"ok": True, "state": "running", "position": 0}}

    # 1. A job answering 202 once, then the searchable PDF.
    job, d = await ocr_scan(page, [ACCEPT])
    doc_id = d['id']
    rows = await ocr_rows(page)
    print("202: row still there after the first pass:", len(rows) == 1 and rows[0]['job_id'] == job)
    print("202: pending pill shown in the table row:", 'Making searchable…' in await page.inner_text(f'tr[data-id="{doc_id}"]'))
    await run_pass(page)
    rows = await ocr_rows(page)
    d = await doc_row(page, doc_id)
    active = await page.evaluate(READ_FILE_JS, d['file_path'])
    original = await page.evaluate(READ_FILE_JS, d['original_file_path'])
    print("202 then 200: row gone:", rows == [])
    print("swap-in: active file has the text layer:", '%TEXTLAYER' in active and job in active)
    print("swap-in: original still the plain scan:", original.startswith('%PDF-1.4 fake v2') and '%TEXTLAYER' not in original)
    print("swap-in: ocr_text filled:", bool(d['ocr_text']))
    print("swap-in: pill gone:", 'Making searchable…' not in await page.inner_text(f'tr[data-id="{doc_id}"]'))
    await page.click(f'tr[data-id="{doc_id}"]')
    await page.wait_for_timeout(300)
    print("swap-in: once finished, the panel offers Edit pages again:", 'Edit pages' in await page.inner_text('#detail-panel-body'))
    print("swap-in: status line:", (await page.inner_text('#status')).strip() == f"Text added to “{d['title']}”.")

    # 2. Resume after closing and reopening the library.
    job2, d2 = await ocr_scan(page, [ACCEPT])
    await page.click('#reload-btn')
    await page.wait_for_timeout(200)
    await page.click('#open-btn')
    await page.wait_for_timeout(500)
    print("resume: row survived the reopen:", any(r['document_id'] == d2['id'] for r in await ocr_rows(page)))
    await run_pass(page)
    active = await page.evaluate(READ_FILE_JS, (await doc_row(page, d2['id']))['file_path'])
    print("resume: result swapped in after reopening:", '%TEXTLAYER' in active and job2 in active and (await ocr_rows(page)) == [])

    # 3 + 4. 404 and 500: Dossiary's own OCR takes over.
    for label, answer in (("404", {"status": 404, "body": {"ok": False, "partial": False, "message": "gone"}}),
                          ("500", {"status": 500, "body": {"ok": False, "partial": False, "message": "failed"}})):
        job, d = await ocr_scan(page, [answer])
        done = await wait_fallback_done(page, d['id'])
        d = await doc_row(page, d['id'])
        print(f"{label}: fallback finished, row gone:", done)
        print(f"{label}: document searchable_pdf_built 1 (own OCR):", d['searchable_pdf_built'] == 1)

    # 5. Unreachable: a single failure keeps the row; give-up turns it into a fallback row.
    job, d = await ocr_scan(page, [{"network": True}, {"network": True}])
    rows = await ocr_rows(page)
    print("unreachable (10 min default): row kept as is:", len(rows) == 1 and rows[0]['job_id'] == job)
    # Turn the setting off so the fallback row stays visible.
    await page.click('#tools-btn'); await page.click('#manage-fields-btn'); await page.wait_for_timeout(200)
    await page.uncheck('#fs-scan-auto-ocr'); await page.wait_for_timeout(200)
    await page.keyboard.press('Escape'); await page.wait_for_timeout(100)
    await page.evaluate("window.__DEBUG_setOcrGiveUpMs(0)")
    await run_pass(page)
    rows = await ocr_rows(page)
    print("unreachable (give-up 0): row became a fallback row:", len(rows) == 1 and rows[0]['job_id'] is None and rows[0]['helper_url'] is None)
    # 8. Setting off: no fallback runs, the document is unchanged.
    await run_pass(page); await run_pass(page)
    dd = await doc_row(page, d['id'])
    print("setting off: fallback row stays, document unchanged:", len(await ocr_rows(page)) == 1 and str(dd['searchable_pdf_built']) == '0')
    await page.click('#tools-btn'); await page.click('#manage-fields-btn'); await page.wait_for_timeout(200)
    await page.check('#fs-scan-auto-ocr'); await page.wait_for_timeout(200)
    await page.keyboard.press('Escape'); await page.wait_for_timeout(100)
    await page.evaluate("window.__DEBUG_setOcrGiveUpMs(600000)")
    await run_pass(page)
    print("setting back on: the fallback runs:", await wait_fallback_done(page, d['id']) and (await doc_row(page, d['id']))['searchable_pdf_built'] == 1)

    # Library switched between the scan answer and queueScanOcr: nothing is queued.
    jobS, dS = await ocr_scan(page, [ACCEPT])
    await page.evaluate("(id) => window.__DEBUG_rawDelete(id)", dS['id'])
    await run_pass(page)
    stale = await page.evaluate("(id) => window.__DEBUG_queueScanOcr('http://localhost:8766', [{ocrJob: 'job-x'}], ['n.pdf'], {'n.pdf': id}, {})", dS['id'])
    print("stale root: queueScanOcr returns 0 and adds no row:", stale == 0 and await ocr_rows(page) == [])

    # 6. Changed pages: the helper's result is discarded.
    job, d = await ocr_scan(page, [ACCEPT])
    await page.click('#tools-btn'); await page.click('#manage-fields-btn'); await page.wait_for_timeout(200)
    await page.uncheck('#fs-scan-auto-ocr'); await page.wait_for_timeout(200)
    await page.keyboard.press('Escape'); await page.wait_for_timeout(100)
    await page.evaluate(WRITE_FILE_JS, [d['file_path'], '%PDF-1.4 edited'])
    await run_pass(page)
    rows = await ocr_rows(page)
    active = await page.evaluate(READ_FILE_JS, d['file_path'])
    print("changed pages: helper result not swapped in:", job not in active and active.startswith('%PDF-1.4 edited'))
    print("changed pages: row turned into a fallback row:", len(rows) == 1 and rows[0]['job_id'] is None)
    await page.click('#tools-btn'); await page.click('#manage-fields-btn'); await page.wait_for_timeout(200)
    await page.check('#fs-scan-auto-ocr'); await page.wait_for_timeout(200)
    await page.keyboard.press('Escape'); await page.wait_for_timeout(100)
    await run_pass(page)
    await wait_fallback_done(page, d['id'])

    # 7. Waste bin: panel Delete and bulk Delete drop the rows.
    await page.evaluate("(u) => { window.__HELPERS[u].ocrHold = true; }", L2)
    jobA, dA = await ocr_scan(page)
    jobB, dB = await ocr_scan(page)
    print("two pending rows before deleting:", len(await ocr_rows(page)) == 2)
    print("status counts the waiting documents:", 'left' in await page.inner_text('#status'))
    await page.click(f'tr[data-id="{dA["id"]}"]')
    await page.wait_for_timeout(300)
    print("pending pill shown in the detail panel:", 'Making searchable…' in await page.inner_text('#detail-panel-body'))
    pb = await page.inner_text('#detail-panel-body')
    print("pending document: panel offers no Edit pages / Make searchable:", 'Edit pages' not in pb and 'Make searchable' not in pb)
    await page.check(f'tr[data-id="{dA["id"]}"] .row-select-checkbox')
    await page.check(f'tr[data-id="{dB["id"]}"] .row-select-checkbox')
    await page.wait_for_timeout(200)
    print("pending documents: bulk Combine and Make searchable hidden:",
          await page.evaluate("document.getElementById('bulk-combine-btn').style.display") == 'none'
          and await page.evaluate("document.getElementById('bulk-make-searchable-btn').style.display") == 'none')
    await page.uncheck(f'tr[data-id="{dA["id"]}"] .row-select-checkbox')
    await page.uncheck(f'tr[data-id="{dB["id"]}"] .row-select-checkbox')
    await page.wait_for_timeout(200)
    await page.click('#view-grid-btn')
    await page.wait_for_timeout(300)
    print("pending pill shown on the grid tile:", 'Making searchable…' in await page.inner_text(f'.doc-tile[data-id="{dA["id"]}"], [data-id="{dA["id"]}"].tile'))
    await page.click('#view-list-btn')
    await page.wait_for_timeout(300)
    await page.click(f'tr[data-id="{dA["id"]}"]')
    await page.wait_for_timeout(300)
    await page.click('#delete-toggle-btn')
    await page.wait_for_timeout(300)
    print("panel Delete drops the row:", [r['document_id'] for r in await ocr_rows(page)] == [dB['id']])
    await page.check(f'tr[data-id="{dB["id"]}"] .row-select-checkbox')
    await page.click('#bulk-delete-btn')
    await page.wait_for_timeout(300)
    print("bulk Delete drops the row:", await ocr_rows(page) == [])
    await run_pass(page)
    print("status line not stuck on the waiting text after the last row ended:", 'left' not in await page.inner_text('#status'))
    await page.evaluate("(u) => { window.__HELPERS[u].ocrHold = false; }", L2)

    # Combine-style deletion (raw UPDATE, row remains): a pass drops it.
    jobC, dC = await ocr_scan(page, [ACCEPT])
    await page.evaluate("(id) => window.__DEBUG_rawDelete(id)", dC['id'])
    await run_pass(page)
    print("deleted document's job row is dropped by a pass:", await ocr_rows(page) == [])

    # 9. The stale guard writes nothing.
    jobD, dD = await ocr_scan(page, [ACCEPT])
    await page.click('#tools-btn'); await page.click('#manage-fields-btn'); await page.wait_for_timeout(200)
    await page.uncheck('#fs-scan-auto-ocr'); await page.wait_for_timeout(200)
    await page.keyboard.press('Escape'); await page.wait_for_timeout(100)
    before = await page.evaluate(READ_FILE_JS, dD['file_path'])
    row_before = await doc_row(page, dD['id'])
    res = await page.evaluate("(id) => window.__DEBUG_makeDocumentSearchable(id, 'eng', () => {}, () => true)", dD['id'])
    # Tick the setting back on: that persists the in-memory database, so a stray db.run would show.
    await page.click('#tools-btn'); await page.click('#manage-fields-btn'); await page.wait_for_timeout(200)
    await page.check('#fs-scan-auto-ocr'); await page.wait_for_timeout(300)
    await page.keyboard.press('Escape'); await page.wait_for_timeout(100)
    after = await page.evaluate(READ_FILE_JS, dD['file_path'])
    row_after = await doc_row(page, dD['id'])
    print("stale guard: returns stale:", res.get('status') == 'stale')
    print("stale guard: file and document row unchanged:", before == after and row_before == row_after)

    # Rows of a deleted document go with the setting off; fallback rows (setting off) show no pill.
    jobE, dE = await ocr_scan(page, [ACCEPT, {"status": 404, "body": {"ok": False, "partial": False, "message": "gone"}}])
    print("pill shown while the helper still works on it:", 'Making searchable…' in await page.inner_text(f'tr[data-id="{dE["id"]}"]'))
    await page.click('#tools-btn'); await page.click('#manage-fields-btn'); await page.wait_for_timeout(200)
    await page.uncheck('#fs-scan-auto-ocr'); await page.wait_for_timeout(200)
    await page.keyboard.press('Escape'); await page.wait_for_timeout(100)
    await run_pass(page)
    rows = await ocr_rows(page)
    print("setting off: fallback row exists but no pill:", any(r['document_id'] == dE['id'] and r['job_id'] is None for r in rows)
          and 'Making searchable…' not in await page.inner_text(f'tr[data-id="{dE["id"]}"]'))
    await page.evaluate("(id) => window.__DEBUG_rawDelete(id)", dE['id'])
    await run_pass(page)
    print("setting off: the deleted document's fallback row is dropped:", not any(r['document_id'] == dE['id'] for r in await ocr_rows(page)))

    print("no page errors:", errors == [])
    await browser.close()

    # Renamed by the inbox (name already staged): the job still lands on the right document.
    browser, page, errors = await open_app(p, tokens={L2: 'tok-2'}, keep_auto_ocr=True)
    await page.evaluate(FAKE_HELPERS, OCR_HELPERS)
    await page.evaluate("window.__DEBUG_holdOcrJobs(true)")
    job, _last = await ocr_scan(page, [ACCEPT], prestage=True)
    db = await db_state(page)
    d = None
    for cand in db['documents']:
        if 'fake v2' in await page.evaluate(READ_FILE_JS, cand['original_file_path']):
            d = cand
    rows = await ocr_rows(page)
    print("renamed by the inbox: two documents (placeholder and scan):", len(db['documents']) == 2)
    print("renamed by the inbox: job row on the scanned document:", d is not None and len(rows) == 1 and rows[0]['document_id'] == d['id'] and rows[0]['job_id'] == job)
    await run_pass(page)
    active = await page.evaluate(READ_FILE_JS, (await doc_row(page, d['id']))['file_path'])
    print("renamed by the inbox: result swapped into the same document:", job in active)
    print("no page errors:", errors == [])
    await browser.close()


# === Photos, Task 1: formats and areas are read; the size helpers ===
async def scenario_photo_data(p):
    browser, page, errors = await open_app(p, tokens={L2: 'tok-2'}, helpers=PHOTO_HELPERS)
    found = {s['id']: s for s in await page.evaluate("window.__DEBUG_scanScanners()")}
    print("a scanner without the fields gets formats ['pdf'] and no areas:",
          found['fake:flatbed']['formats'] == ['pdf'] and found['fake:flatbed']['areas'] == [])
    print("formats and areas are read as listed:",
          found['fake:photo']['formats'] == ['pdf', 'jpeg', 'png'] and found['fake:glass']['areas'] == ['full', 'a4', 'a5'])
    print("unknown format and area ids are dropped:",
          found['fake:odd']['formats'] == ['pdf', 'jpeg'] and found['fake:odd']['areas'] == ['a4', '10x15'])
    px = lambda a, d: page.evaluate("([a, d]) => window.__DEBUG_scanPixels(a, d)", [a, d])
    print("10x15 at 300 dpi is 1181 x 1772 px:", await px('10x15', 300) == 1181 * 1772)
    print("A4 at 1200 dpi is 139,201,551 px:", await px('a4', 1200) == 139201551)
    print("A5 at 1200 dpi is 69,367,632 px:", await px('a5', 1200) == 69367632)
    print("full has no known size:", await px('full', 300) is None)
    res = lambda r, a: page.evaluate("([r, a]) => window.__DEBUG_scanResolutionsFor(r, a)", [r, a])
    print("A4 drops 1200 dpi, keeps the rest:", await res([150, 300, 600, 1200], 'a4') == [150, 300, 600])
    print("10x15 keeps every resolution:", await res([150, 300, 600, 1200], '10x15') == [150, 300, 600, 1200])
    print("full and no area filter nothing:", await res([150, 1200], 'full') == [150, 1200] and await res([150, 1200], None) == [150, 1200])
    print("nothing left keeps the lowest:", await res([2400, 4800], 'a4') == [2400])
    pick = lambda l, w: page.evaluate("([l, w]) => window.__DEBUG_scanPickResolution(l, w)", [l, w])
    print("pick keeps a listed value:", await pick([150, 300, 600], 300) == 300)
    print("pick falls to the next lower value:", await pick([150, 300, 600], 1200) == 600 and await pick([150, 600], 300) == 150)
    print("pick falls to the first when none is lower:", await pick([300, 600], 150) == 300)
    print("no page errors:", errors == [])
    await browser.close()


async def option_texts(page, selector):
    return await page.eval_on_selector_all(f'{selector} option', 'els => els.map(e => e.textContent)')


# === Photos, Task 3: the controls ===
async def scenario_photo_controls(p):
    browser, page, errors = await open_app(p, tokens={L2: 'tok-2'}, helpers=PHOTO_HELPERS)
    await page.click('#scan-btn')
    await page.wait_for_timeout(300)

    await page.select_option('#scan-dialog-scanner', f'{L2}|fake:flatbed')
    print("no Format or Paper size for a scanner without them:",
          await page.locator('#scan-dialog-format').count() == 0 and await page.locator('#scan-dialog-area').count() == 0)
    settings = await page.evaluate("window.__DEBUG_readScanDialogSettings()")
    print("...and the settings carry neither:", 'format' not in settings and 'area' not in settings)

    await page.select_option('#scan-dialog-scanner', f'{L2}|fake:photo')
    print("Format lists PDF, JPEG, PNG, PDF first:", await option_texts(page, '#scan-dialog-format') == ['PDF', 'JPEG', 'PNG']
          and await page.eval_on_selector('#scan-dialog-format', 'e => e.value') == 'pdf')
    print("Paper size lists the scanner's areas, the first selected:",
          await option_texts(page, '#scan-dialog-area') == ['A4', '10 × 15 cm'] and await page.eval_on_selector('#scan-dialog-area', 'e => e.value') == 'a4')
    print("A4 hides 1200 dpi:", await option_texts(page, '#scan-dialog-resolution') == ['150 dpi', '300 dpi', '600 dpi'])
    await page.select_option('#scan-dialog-area', '10x15')
    print("10 × 15 cm offers 1200 dpi:", await option_texts(page, '#scan-dialog-resolution') == ['150 dpi', '300 dpi', '600 dpi', '1200 dpi'])
    await page.select_option('#scan-dialog-resolution', '1200')
    await page.select_option('#scan-dialog-area', 'a4')
    print("back to A4 the resolution falls to 600 dpi:", await page.eval_on_selector('#scan-dialog-resolution', 'e => e.value') == '600')

    await page.select_option('#scan-dialog-format', 'jpeg')
    print("JPEG hides black & white:", await option_texts(page, '#scan-dialog-color') == ['Color', 'Grayscale'])
    await page.select_option('#scan-dialog-format', 'png')
    print("PNG offers black & white:", await option_texts(page, '#scan-dialog-color') == ['Color', 'Grayscale', 'Black & white'])
    await page.select_option('#scan-dialog-color', 'bw')
    await page.select_option('#scan-dialog-format', 'jpeg')
    print("switching to JPEG moves a chosen black & white to the first mode:", await page.eval_on_selector('#scan-dialog-color', 'e => e.value') == 'color')
    await page.select_option('#scan-dialog-format', 'pdf')
    print("PDF offers black & white again:", 'Black & white' in await option_texts(page, '#scan-dialog-color'))

    await page.select_option('#scan-dialog-scanner', f'{L2}|fake:odd')
    print("unknown ids never reach the selects:",
          await option_texts(page, '#scan-dialog-format') == ['PDF', 'JPEG'] and await option_texts(page, '#scan-dialog-area') == ['A4', '10 × 15 cm'])

    await page.select_option('#scan-dialog-scanner', f'{L2}|fake:glass')
    print("whole glass is the first area and the default:",
          await option_texts(page, '#scan-dialog-area') == ['Whole glass', 'A4', 'A5'] and await page.eval_on_selector('#scan-dialog-area', 'e => e.value') == 'full')
    print("the whole glass filters no resolution:", await option_texts(page, '#scan-dialog-resolution') == ['150 dpi', '300 dpi', '600 dpi', '1200 dpi'])
    await page.select_option('#scan-dialog-source', 'flatbed')  # the glass lists the feeder first
    await page.select_option('#scan-dialog-format', 'jpeg')
    await page.select_option('#scan-dialog-source', 'feeder')
    print("the feeder hides Format and Paper size:",
          not await page.is_visible('#scan-dialog-format-field') and not await page.is_visible('#scan-dialog-area-field'))
    print("...the feeder offers black & white even though JPEG is chosen:", 'Black & white' in await option_texts(page, '#scan-dialog-color'))
    settings = await page.evaluate("window.__DEBUG_readScanDialogSettings()")
    print("the chosen format and area are still read while hidden:", settings['format'] == 'jpeg' and settings['area'] == 'full')
    await page.select_option('#scan-dialog-source', 'flatbed')
    print("back on the flatbed Format shows again with the earlier choice:",
          await page.is_visible('#scan-dialog-format-field') and await page.eval_on_selector('#scan-dialog-format', 'e => e.value') == 'jpeg')
    print("...and JPEG hides black & white again:", 'Black & white' not in await option_texts(page, '#scan-dialog-color'))
    print("no page errors:", errors == [])
    await browser.close()


async def last_scan_body(page):
    return json.loads([x for x in await calls(page) if x['url'] == f'{L2}/scan'][-1]['body'])


# === Photos, Task 4: the request, remembering, image results ===
async def scenario_photo_request(p):
    browser, page, errors = await open_app(p, tokens={L2: 'tok-2'}, helpers=PHOTO_HELPERS, keep_auto_ocr=True)
    await page.evaluate("window.__DEBUG_holdOcrJobs(true)")  # no timer: OCR passes are explicit

    # An older scanner: no area, pdf, exactly as before.
    await page.click('#scan-btn'); await page.wait_for_timeout(300)
    await page.select_option('#scan-dialog-scanner', f'{L2}|fake:flatbed')
    await start_scan(page)
    body = await last_scan_body(page)
    print("a scanner without the fields: pdf and no area:", body['format'] == 'pdf' and 'area' not in body)

    # A PDF from a scanner with areas: the default area, and OCR as before.
    await page.click('#scan-btn'); await page.wait_for_timeout(300)
    await page.select_option('#scan-dialog-scanner', f'{L2}|fake:photo')
    await start_scan(page)
    body = await last_scan_body(page)
    print("a PDF carries the first area:", body['format'] == 'pdf' and body['area'] == 'a4')
    print("a PDF asks for OCR as before:", body.get('ocr') is True)

    # A JPEG: format and area, no OCR.
    await page.click('#scan-btn'); await page.wait_for_timeout(300)
    await page.select_option('#scan-dialog-scanner', f'{L2}|fake:photo')
    await page.select_option('#scan-dialog-format', 'jpeg')
    await page.select_option('#scan-dialog-area', '10x15')
    await page.select_option('#scan-dialog-color', 'gray')
    await page.select_option('#scan-dialog-resolution', '300')
    await start_scan(page, wait=900)
    body = await last_scan_body(page)
    print("the JPEG request carries exactly the chosen settings:",
          body == {"scanner": "fake:photo", "format": "jpeg", "extras": {}, "source": "flatbed", "colorMode": "gray",
                   "resolution": 300, "duplex": False, "area": "10x15"})
    print("an image request has no ocr:", 'ocr' not in body and 'ocrLanguages' not in body)

    # Remembered: the dialog comes back with the same format and area.
    saved = json.loads(next(r['value'] for r in (await db_state(page))['settings'] if r['key'] == 'scan_last_settings'))
    print("format and area are remembered:", saved.get('format') == 'jpeg' and saved.get('area') == '10x15')
    await page.click('#scan-btn'); await page.wait_for_timeout(300)
    print("reopening restores them:", await page.eval_on_selector('#scan-dialog-format', 'e => e.value') == 'jpeg'
          and await page.eval_on_selector('#scan-dialog-area', 'e => e.value') == '10x15')
    await page.keyboard.press('Escape')
    # An area the scanner no longer lists is ignored.
    narrowed = dict(PHOTO_FLATBED, areas=["a4", "a5"])
    await page.evaluate("(s) => { window.__HELPERS['%s'].scanners = [s]; }" % L2, narrowed)
    await page.click('#scan-btn'); await page.wait_for_timeout(300)
    print("a remembered area that is gone falls back to the first:",
          await page.locator('#scan-dialog-area').count() == 1
          and await page.eval_on_selector('#scan-dialog-area', 'e => e.value') == 'a4'
          and await page.eval_on_selector_all('#scan-dialog-area option', 'os => os.map(o => o.textContent)') == ['A4', 'A5'])
    await start_scan(page)
    print("the request then carries the first area:", (await last_scan_body(page)).get('area') == 'a4')
    await page.evaluate("(s) => { window.__HELPERS['%s'].scanners = s; }" % L2, PHOTO_HELPERS[L2]["scanners"])

    # The feeder: pdf, no area, whatever format was chosen.
    await page.click('#scan-btn'); await page.wait_for_timeout(300)
    await page.select_option('#scan-dialog-scanner', f'{L2}|fake:glass')
    await page.select_option('#scan-dialog-source', 'flatbed')
    await page.select_option('#scan-dialog-format', 'png')
    await page.select_option('#scan-dialog-source', 'feeder')
    await start_scan(page)
    body = await last_scan_body(page)
    print("a feeder scan is a pdf without an area:", body['format'] == 'pdf' and 'area' not in body and body['source'] == 'feeder')
    # The flatbed of the same scanner: png, the whole glass.
    await page.click('#scan-btn'); await page.wait_for_timeout(300)
    await page.select_option('#scan-dialog-scanner', f'{L2}|fake:glass')
    await page.select_option('#scan-dialog-source', 'flatbed')
    await page.select_option('#scan-dialog-format', 'png')
    await start_scan(page, wait=900)
    body = await last_scan_body(page)
    print("a flatbed PNG of the whole glass:", body['format'] == 'png' and body['area'] == 'full' and 'ocr' not in body)

    # Results: the images became documents, and (OCR is on) wait for Dossiary's own OCR.
    db = await db_state(page)
    names = [d['original_file_path'] or d['file_path'] for d in db['documents']]
    print("the image scans became documents:", sum(1 for n in names if n.endswith('.jpg')) == 1 and sum(1 for n in names if n.endswith('.png')) == 1)
    rows = await ocr_rows(page)
    image_ids = [d['id'] for d in db['documents'] if (d['original_file_path'] or d['file_path']).endswith(('.jpg', '.png'))]
    print("each image waits for Dossiary's own OCR (no helper job):",
          sorted(r['document_id'] for r in rows if r['job_id'] is None and r['document_id'] in image_ids) == sorted(image_ids))
    jpg = next(d for d in db['documents'] if (d['original_file_path'] or d['file_path']).endswith('.jpg'))
    # The runner is held and runs one fallback per pass, oldest row first (earlier PDF scans wait too):
    # pass until the JPEG's row is gone.
    finished = False
    for _ in range(8):
        await run_pass(page)
        if await wait_fallback_done(page, jpg['id']):
            finished = True
            break
    print("the own OCR finishes the JPEG:", finished)
    jpg = await doc_row(page, jpg['id'])
    print("the JPEG is now a searchable PDF, the original JPEG kept:",
          jpg['searchable_pdf_built'] == 1 and jpg['file_path'].endswith('.pdf') and (jpg['original_file_path'] or '').endswith('.jpg'))
    print("no page errors:", errors == [])
    await browser.close()

    # With automatic OCR off, a scanned image stays an image.
    browser, page, errors = await open_app(p, tokens={L2: 'tok-2'}, helpers=PHOTO_HELPERS)
    await page.click('#scan-btn'); await page.wait_for_timeout(300)
    await page.select_option('#scan-dialog-scanner', f'{L2}|fake:photo')
    await page.select_option('#scan-dialog-format', 'jpeg')
    await start_scan(page, wait=900)
    db = await db_state(page)
    print("OCR off: the scan is an image document with no OCR row:",
          len(db['documents']) == 1 and (db['documents'][0]['file_path'] or '').endswith('.jpg') and await ocr_rows(page) == [])
    print("no page errors:", errors == [])
    await browser.close()


SCENARIOS = [scenario_discovery, scenario_dialog, scenario_scan_v1, scenario_scan_v2, scenario_pairing, scenario_split, scenario_ocr_request, scenario_ocr_jobs, scenario_photo_data, scenario_photo_controls, scenario_photo_request]


async def main():
    async with async_playwright() as p:
        for scenario in SCENARIOS:
            print(f"--- {scenario.__name__}")
            await scenario(p)

asyncio.run(main())
