import os, sys, json, asyncio
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from playwright.async_api import async_playwright

APP = os.path.abspath('../dossiary.html')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.abspath('../../dossiary-osx/MacCore/Tests/MacCoreTests/Fixtures/unreferenced-cases.json')
OLD = 7200

def f(path, age=OLD): return {"path": path, "ageSeconds": age}
def d(file=None, original=None): return {"file": file, "original": original}

CASES = [
    ("a file no document names", [d("files/1_a.pdf")], [f("files/1_a.pdf"), f("files/9_left.pdf")], ["files/9_left.pdf"], 0),
    ("originals in subfolders", [d("files/1_a.pdf", "files/abc/a.pdf")], [f("files/1_a.pdf"), f("files/abc/a.pdf"), f("files/abc/b.pdf")], ["files/abc/b.pdf"], 0),
    ("search file of a document, and an orphaned one", [d("files/1_a.pdf")], [f("files/1_a.pdf"), f("files/1_a.txt"), f("files/2_gone.txt")], ["files/2_gone.txt"], 0),
    ("case and Unicode form do not matter", [d("files/1_Müller.PDF")], [f("files/1_mu\u0308ller.pdf"), f("files/1_MU\u0308LLER.txt")], [], 0),
    ("hidden names and swap files", [], [f("files/.DS_Store"), f("files/._1_a.pdf"), f("files/.tmp/x.pdf"), f("files/a.pdf.crswap")], [], 0),
    ("recent files are counted, not listed", [], [f("files/new.pdf", 60), f("files/old.pdf", 3700)], ["files/old.pdf"], 1),
    ("listed in code-unit order", [], [f("files/b.pdf"), f("files/B.pdf.bak"), f("files/a.pdf")], ["files/B.pdf.bak", "files/a.pdf", "files/b.pdf"], 0),
    ("a document without file_path but with an original", [d(None, "files/abc/o.pdf")], [f("files/abc/o.pdf"), f("files/abc/x.pdf")], ["files/abc/x.pdf"], 0),
    ("an original differing from the disk name in case and Unicode form only", [d("files/1_a.pdf", "files/abc/\u00c4rger.PDF")], [f("files/1_a.pdf"), f("files/abc/A\u0308rger.pdf")], [], 0),
    ("several dots: the search file drops only the last extension", [d("files/1_a.b.c.pdf")], [f("files/1_a.b.c.pdf"), f("files/1_a.b.c.txt"), f("files/1_a.b.txt")], ["files/1_a.b.txt"], 0),
    ("a dot followed by a space counts as the extension for the search file", [d("files/3_Nr. 5 Rechnung")], [f("files/3_Nr. 5 Rechnung"), f("files/3_Nr.txt")], [], 0),
]

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        async def route(r):
            if any(x in r.request.url for x in ('sql-wasm.js', 'tesseract', 'jspdf', 'pdf.js')):
                await r.fulfill(body="/* stubbed */", content_type='application/javascript')
            else:
                await r.continue_()
        await page.route('**/*', route)
        await page.add_init_script(path='stub_studio2.js')
        await page.goto(f"file://{APP}")
        await page.wait_for_timeout(200)
        out = []
        failures = 0
        for name, docs, files, listed, recent in CASES:
            got = await page.evaluate("""([docs, files]) => {
                const now = 1800000000000;
                return window.DossiaryUnreferenced.unreferencedPaths(
                    files.map(x => ({ path: x.path, modified: now - x.ageSeconds * 1000 })),
                    docs.map(x => ({ file_path: x.file, original_file_path: x.original })), now);
            }""", [docs, files])
            ok = got == {"listed": listed, "tooRecent": recent}
            if ok:
                print(f"{name}: True")
            else:
                failures += 1
                print(f"{name}: False")
                print(f"  expected: listed={json.dumps(listed, ensure_ascii=False)} tooRecent={recent}")
                print(f"  actual:   listed={json.dumps(got['listed'], ensure_ascii=False)} tooRecent={got['tooRecent']}")
            out.append({"name": name, "docs": docs, "files": files, "listed": got["listed"], "tooRecent": got["tooRecent"]})
        await browser.close()
        if failures:
            print(f"{failures} of {len(CASES)} cases differ from the expected answer; nothing written to {OUT}")
            sys.exit(1)
        with open(OUT, 'w', encoding='utf-8') as fh:
            json.dump(out, fh, ensure_ascii=False, indent=1)
            fh.write('\n')
        print(f"all {len(CASES)} cases match; wrote {OUT}")

asyncio.run(main())
