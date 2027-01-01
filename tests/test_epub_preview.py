"""An EPUB's preview is its cover (1.81.0). `--write-fixtures <folder>` only writes the test's books, for the Mac app's tests."""
import os as _os
import sys
FIXTURES = _os.path.abspath(sys.argv[2]) if len(sys.argv) == 3 and sys.argv[1] == '--write-fixtures' else None
_os.chdir(_os.path.dirname(_os.path.abspath(__file__)))  # so relative paths (stub_studio2.js, ...) work regardless of the CWD this test is invoked from
APP_PATH = _os.path.abspath(_os.path.join('..', 'dossiary.html'))  # tests/ sits alongside dossiary.html at the repo root

import asyncio, base64, io, json, random, zipfile
from PIL import Image

EPUB = 'application/epub+zip'
RED, BLUE = (200, 30, 30), (30, 60, 200)

def picture(fmt, size=(900, 1200), colour=RED):
    out = io.BytesIO()
    Image.new('RGB', size, colour).save(out, fmt)
    return out.getvalue()

class Unseekable(io.RawIOBase):
    """Makes zipfile write as to a stream: local headers without sizes, data descriptors after the entries."""
    def __init__(self): self.data = bytearray()
    def writable(self): return True
    def write(self, b): self.data += bytes(b); return len(b)

def book(opf, files, opf_path='OEBPS/content.opf', method=zipfile.ZIP_DEFLATED, stream=False):
    out = Unseekable() if stream else io.BytesIO()
    with zipfile.ZipFile(out, 'w', method) as z:
        def put(name, data):
            info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))   # a fixed date: the same bytes every time
            info.compress_type = method
            z.writestr(info, data)
        put('mimetype', EPUB)
        put('META-INF/container.xml',
            '<?xml version="1.0"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles>'
            f'<rootfile full-path="{opf_path}" media-type="application/oebps-package+xml"/></rootfiles></container>')
        put(opf_path, opf)
        for name, data in files.items(): put(name, data)
    return bytes(out.data) if stream else out.getvalue()

def opf(items, meta='', prefix=''):
    """items: (id, href, media type, further attributes)."""
    p = prefix + ':' if prefix else ''
    ns = f'xmlns:{prefix}' if prefix else 'xmlns'
    manifest = ''.join(f'<{p}item id="{i}" href="{h}" media-type="{m}" {more}/>' for i, h, m, more in items)
    return (f'<?xml version="1.0" encoding="UTF-8"?><{p}package {ns}="http://www.idpf.org/2007/opf" version="3.0">'
            f'<{p}metadata>{meta}</{p}metadata><{p}manifest>'
            f'<{p}item id="text" href="text.xhtml" media-type="application/xhtml+xml"/>{manifest}</{p}manifest></{p}package>')

def patched(data, name, at, value):
    """The zip with one field of `name`'s central directory entry overwritten."""
    i = data.index(b'PK\x01\x02')
    while data[i + 46:i + 46 + len(name)] != name.encode(): i = data.index(b'PK\x01\x02', i + 4)
    return data[:i + at] + value + data[i + at + len(value):]

COVER = 'properties="cover-image"'
def named(href): return opf([('front', href, 'image/png', COVER)])
PNG = picture('PNG')

# file name, what it shows, file type, bytes, size of the preview (None: no preview), colour of its centre
BOOKS = [
    ('epub3.epub', 'EPUB 3 cover-image', EPUB, book(named('front.png'), {'OEBPS/front.png': PNG}), (480, 640), RED),
    ('epub2.epub', 'EPUB 2 meta cover', EPUB,
     book(opf([('c1', 'img/a.jpg', 'image/jpeg', '')], '<meta name="cover" content="c1"/>'), {'OEBPS/img/a.jpg': picture('JPEG')}), (480, 640), RED),
    ('name-only.epub', 'cover only by its name, never enlarged', EPUB,
     book(opf([('i1', 'a.jpg', 'image/jpeg', ''), ('i2', 'my-Cover.jpg', 'image/jpeg', '')]),
          {'OEBPS/a.jpg': picture('JPEG', colour=BLUE), 'OEBPS/my-Cover.jpg': picture('JPEG', (300, 400))}), (300, 400), RED),
    ('declared-first.epub', 'the named cover wins over a file called cover', EPUB,
     book(opf([('i1', 'cover.jpg', 'image/jpeg', ''), ('i2', 'front.png', 'image/png', COVER)]),
          {'OEBPS/cover.jpg': picture('JPEG', colour=BLUE), 'OEBPS/front.png': PNG}), (480, 640), RED),
    ('stored.epub', 'entries that are not compressed', EPUB,
     book(named('front.png'), {'OEBPS/front.png': PNG}, method=zipfile.ZIP_STORED), (480, 640), RED),
    ('stream.epub', 'local headers without sizes', EPUB,
     book(named('front.png'), {'OEBPS/front.png': PNG}, stream=True), (480, 640), RED),
    ('prefixed.epub', 'package file with a namespace prefix', EPUB,
     book(opf([('front', 'front.png', 'image/png', COVER)], prefix='opf'), {'OEBPS/front.png': PNG}), (480, 640), RED),
    ('path.epub', 'cover path with ../ and %20', EPUB,
     book(named('../my%20art/front.png'), {'my art/front.png': PNG}), (480, 640), RED),
    ('top-level.epub', 'package file at the top level', EPUB,
     book(named('front.png'), {'front.png': PNG}, opf_path='content.opf'), (480, 640), RED),
    ('Generic.EPUB', 'generic file type, the name is enough', 'application/octet-stream',
     book(named('front.png'), {'OEBPS/front.png': PNG, 'OEBPS/generic.txt': 'x'}), (480, 640), RED),
    ('cover-page.epub', 'the declared cover is a page, the picture is next to it', EPUB,
     book(opf([('cover', 'cover.xhtml', 'application/xhtml+xml', ''), ('i1', 'a.jpg', 'image/jpeg', ''), ('i2', 'cover.jpg', 'image/jpeg', '')],
              '<meta name="cover" content="cover"/>'),
          {'OEBPS/cover.xhtml': '<html/>', 'OEBPS/a.jpg': picture('JPEG', colour=BLUE), 'OEBPS/cover.jpg': picture('JPEG')}), (480, 640), RED),
    ('meta-path.epub', 'meta cover gives a path instead of an id', EPUB,
     book(opf([('i1', 'img/front.jpg', 'image/jpeg', '')], '<meta name="cover" content="img/front.jpg"/>'),
          {'OEBPS/img/front.jpg': picture('JPEG')}), (480, 640), RED),
    ('image-jpg.epub', 'cover by name with the type image/jpg', EPUB,
     book(opf([('i1', 'cover.jpg', 'image/jpg', '')]), {'OEBPS/cover.jpg': picture('JPEG')}), (480, 640), RED),
    ('outside.epub', 'cover path out of the book', EPUB,
     book(named('../../front.png'), {'front.png': PNG, 'OEBPS/front.png': PNG}), None, None),
    ('no-cover.epub', 'no cover', EPUB,
     book(opf([('i1', 'a.jpg', 'image/jpeg', '')]), {'OEBPS/a.jpg': picture('JPEG')}), None, None),
    ('scrambled.epub', 'scrambled cover', EPUB,
     book(named('front.png'), {'OEBPS/front.png': random.Random(1).randbytes(5000)}), None, None),
    # a picture that would open fine: only the limit stops it
    ('too-big.epub', 'cover over 20 MB', EPUB,
     book(named('front.png'), {'OEBPS/front.png': PNG + bytes(20 * 1024 * 1024 + 1 - len(PNG))}), None, None),
    # the same, stating 1,000 bytes: only counting while unpacking stops it
    ('understated.epub', 'cover over 20 MB that states a small size', EPUB,
     patched(book(named('front.png'), {'OEBPS/front.png': PNG + bytes(20 * 1024 * 1024 + 2 - len(PNG))}),
             'OEBPS/front.png', 24, (1000).to_bytes(4, 'little')), None, None),
    # readable but marked as encrypted: only the mark stops it
    ('encrypted.epub', 'cover marked as encrypted', EPUB,
     patched(book(named('front.png'), {'OEBPS/front.png': PNG, 'OEBPS/encrypted.txt': 'x'}), 'OEBPS/front.png', 8, b'\x01\x00'), None, None),
    ('damaged.epub', 'not a zip', EPUB, b'not a zip', None, None),
]

if FIXTURES:
    _os.makedirs(FIXTURES, exist_ok=True)
    for name, _, _, data, _, _ in BOOKS:
        with open(_os.path.join(FIXTURES, name), 'wb') as f: f.write(data)
    print(f"{len(BOOKS)} books written to {FIXTURES}")
    sys.exit(0)

from playwright.async_api import async_playwright

SEED = {
    "documents": [{
        "id": 1, "title": "Book", "category": "Test", "subcategory": None,
        "document_type": None, "payment_method": None, "amount": None, "date": None,
        "import_date": None, "notes": None, "ocr_text": None, "ocr_language": None,
        "file_path": "files/1_book.epub", "original_file_path": None,
        "created_at": "2026-01-01T00:00:00Z", "source": "migrated", "source_legacy_id": 1,
        "thumbnail_path": None,
    }],
    "tags": [], "document_tags": [], "people": [], "document_people": [], "settings": [],
}

async def thumb_info(page, name):
    return await page.evaluate("""
        async (name) => {
            try {
                const dir = await window.__TEST_ROOT.getDirectoryHandle('thumbnails');
                const f = await (await dir.getFileHandle(name)).getFile();
                const b = new Uint8Array(await f.arrayBuffer());
                const bmp = await createImageBitmap(new Blob([b]));
                const c = document.createElement('canvas');
                c.width = bmp.width; c.height = bmp.height;
                const ctx = c.getContext('2d');
                ctx.drawImage(bmp, 0, 0);
                const px = ctx.getImageData(bmp.width >> 1, bmp.height >> 1, 1, 1).data;
                return { exists: true, head: [b[0], b[1]], size: [bmp.width, bmp.height], centre: [px[0], px[1], px[2]] };
            } catch(e) { return { exists: false }; }
        }
    """, name)

async def persisted_docs(page):
    return (await page.evaluate("""
        (async () => {
            const fh = await window.__TEST_ROOT.getFileHandle('library.sqlite');
            return JSON.parse(await (await fh.getFile()).text());
        })()
    """))['documents']

async def wait_until(fn, timeout_s=15):
    """Polls an async predicate every 200 ms; returns its last value (truthy on success)."""
    end = asyncio.get_event_loop().time() + timeout_s
    while True:
        try: v = await fn()
        except Exception: v = False
        if v or asyncio.get_event_loop().time() >= end: return v
        await asyncio.sleep(0.2)

async def capture(page, title, name, mime, data):
    """Adds the file through the capture dialog and gives the saved row back."""
    await page.click('#add-btn')
    await page.wait_for_timeout(100)
    await page.set_input_files('#file-input', files=[{'name': name, 'mimeType': mime, 'buffer': data}])
    await page.wait_for_timeout(100)
    await page.fill('#f-title', title)
    await page.click('#save-doc-btn')
    async def row(): return next((d for d in await persisted_docs(page) if d['title'] == title), None)
    saved = await wait_until(row)
    await page.wait_for_selector('#save-doc-btn', state='hidden', timeout=15000)
    return saved

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        errors = []

        async def route_handler(route):
            if route.request.url.startswith('file:'): await route.continue_()
            else: await route.fulfill(body="/* stubbed */", content_type='application/javascript')

        async def open_page(script, root):
            page = await browser.new_page()
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.on("console", lambda msg: errors.append(f"[console.{msg.type}] {msg.text}") if msg.type == "error" else None)
            await page.route('**/*', route_handler)
            await page.add_init_script(script)
            await page.goto(f"file://{APP_PATH}")
            await page.wait_for_timeout(200)
            await page.evaluate(f"window.__TEST_ROOT = {root};")
            await page.click("#open-btn")
            await page.wait_for_timeout(400)
            return page

        # === 1: each book, added through the capture dialog ===
        stub_js = open('stub_studio2.js').read()
        page = await open_page(stub_js, "window.__makeEmptyRoot()")
        await page.click("#init-btn")
        await page.wait_for_timeout(200)
        for name, what, mime, data, size, colour in BOOKS:
            row = await capture(page, what, name, mime, data)
            t = await thumb_info(page, f"{row['id']}.jpg")
            if size is None:
                print(f"{what}: saved without a preview:", not row['thumbnail_path'] and not t['exists'])
            else:
                ok = (t['exists'] and bool(row['thumbnail_path']) and t['head'] == [255, 216] and t['size'] == list(size)
                      and all(abs(a - b) < 12 for a, b in zip(t['centre'], colour)))
                print(f"{what}: the preview is the cover, {size[0]} x {size[1]}:", ok)
                if not ok: print("   got", t)
        await page.close()

        # === 2: "Create missing previews" counts an EPUB and makes its preview ===
        page = await open_page(stub_js + f"""
        window.__makeEpubRoot = function() {{
            const root = new FakeDirHandle('TestLib');
            root._children.set('library.sqlite', new FakeFileHandle('library.sqlite', new TextEncoder().encode(JSON.stringify({json.dumps(SEED)}))));
            const filesDir = new FakeDirHandle('files');
            root._children.set('files', filesDir);
            const bytes = Uint8Array.from(atob('{base64.b64encode(BOOKS[0][3]).decode()}'), c => c.charCodeAt(0));
            filesDir._children.set('1_book.epub', new FakeFileHandle('1_book.epub', bytes));
            return root;
        }};
        """, "window.__makeEpubRoot()")
        await page.click("#view-grid-btn")
        await page.wait_for_timeout(300)
        btn = page.locator('#create-previews-btn')
        shown = await btn.is_visible()
        print("Create missing previews is shown for an EPUB:", shown)
        print("the button counts 1 document:", shown and '(1)' in await btn.inner_text())
        if shown: await btn.click()
        async def made(): return (await thumb_info(page, '1.jpg'))['exists']
        print("the bulk job made the EPUB's preview:", bool(await wait_until(made, 5)))

        print("no page or console errors:", errors == [])
        if errors: print(errors)
        await browser.close()

asyncio.run(main())
