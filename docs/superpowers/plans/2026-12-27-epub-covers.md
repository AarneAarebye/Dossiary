# EPUB Cover Previews Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** An EPUB's preview is its cover, made by the page and by the Mac app.

**Architecture:** Each app gets a small zip reader that reads only the entries it needs, and a cover finder on top of it. The cover's bytes then go through the app's existing image-to-preview code. The iPhone app needs no change.

**Tech Stack:** Page: plain JavaScript, `Blob.slice`, `DecompressionStream`, `DOMParser`; Playwright tests. Mac: Swift, Foundation `FileHandle` and `XMLDocument`, Compression; XCTest.

**Spec:** `docs/superpowers/specs/2026-12-27-epub-covers-design.md`

## Global Constraints

- Page 1.81.0, Mac app 0.37.0. No new library, no new interface texts.
- Preview: longest side at most 640 px, never enlarged, uncropped, JPEG on white.
- Unpacked limits, enforced while unpacking: XML files 5 MB, cover 20 MB. No limit on the book's own size.
- Covers: JPEG, PNG, GIF, WebP, recognised by their first bytes. No SVG.
- Zip methods 0 and 8 only; Zip64 and encrypted entries give no preview.
- Any failure means "No preview", without a message, console error or thrown error.
- Nothing from the book is inserted into the page.
- Never switch branches in the main checkouts before the home tests are done; the page work happens in
  `dossiary-page/.worktrees/epub-covers`.

## Review Focus

- A zip written as a stream has zero sizes in its local headers: the sizes must come from the central directory.
- Package files with a namespace prefix (`<opf:item>`): the cover is still found.
- Cover paths with `%20` or `../`, and a package file at the top of the zip: they resolve; a path out of the book gives no preview.
- A copy-protected book whose cover bytes are scrambled: no preview, no error.
- An EPUB with an empty or generic file type: the `.epub` name is enough.

---

### Task 1: The page

**Files:**
- Modify: `dossiary.html` (new block after `nullAfter()`, before `getPdfPageCount()`; `generateThumbnail()`; `docsMissingPreview()`; `APP_VERSION`)
- Create: `tests/test_epub_preview.py`
- Modify: `README.md`, `README.de.md`, `docs/architecture/02-data-and-fields.md`

**Interfaces (all inside the page's script):**
- `isEpubFile(file): boolean`: type `application/epub+zip` or name ending in `.epub`, any case.
- `async zipDirectory(file): Map<string, {method, flags, compressedSize, size, offset}>`: throws when unreadable.
- `async zipEntryBytes(file, entry, maxBytes): Uint8Array`: throws on encryption (flag bit 0), another method, or more than `maxBytes` output.
- `epubPath(opfPath, href): string | null`: the entry name; null when it leaves the book.
- `async epubCoverFile(file): File | null`: the cover with its image type set.

- [ ] **Step 1: Write `tests/test_epub_preview.py`**

Copy the frame, helpers and printed `label: True` style of `tests/test_rtf_preview.py`, without the rtf.js probe. Build
the books with Python's `zipfile` and the pictures with Pillow:

```python
def book(opf, files, opf_path='OEBPS/content.opf', method=zipfile.ZIP_DEFLATED, stream=False) -> bytes
# META-INF/container.xml names opf_path; stream=True writes to an unseekable object, so local headers carry no sizes
```

One check for each row. "Preview" means that `<id>.jpg` exists, starts with FF D8 and has the given size:

| Book | Expected |
|---|---|
| EPUB 3, `properties="cover-image"`, 900×1200 PNG | preview 480×640 |
| EPUB 2, `<meta name="cover" content="c1"/>`, item id `c1`, file `img/a.jpg`, 900×1200 | preview 480×640 |
| No cover named, items `a.jpg` and `my-cover.jpg` (300×400) | preview 300×400 |
| EPUB 3 cover and a different picture named `cover.jpg` | the `cover-image` one (compare the centre pixel's colour) |
| Stored entries (`ZIP_STORED`) | preview |
| `stream=True` | preview |
| `<opf:package>` with prefixed elements | preview |
| href `../my%20art/front.png`, package in `OEBPS/` | preview |
| `content.opf` at the top level | preview |
| type `application/octet-stream`, name `Book.EPUB` | preview |
| href `../../front.png`, package in `OEBPS/` | none |
| No cover picture | none |
| Cover item is random bytes | none |
| Cover entry of 20 MB + 1 byte of zeros after a PNG header | none |
| `b'not a zip'` | none |

After each "none" row, the document is saved and its `thumbnail_path` is empty. Then add the grid check from the RTF
test with a seeded `files/1_book.epub` (bytes passed as base64): the button shows `(1)`, and the job writes `1.jpg`.
Last check: no page or console errors.

- [ ] **Step 2: Run it, see it fail**

Run: `~/.venvs/playwright/bin/python tests/test_epub_preview.py`
Expected: the "preview" rows print `False`; the "none" rows already print `True`.

- [ ] **Step 3: Implement the functions above**

- End record: search the last 65,557 bytes backwards for `50 4B 05 06`. Throw on Zip64 values (`0xFFFF`, `0xFFFFFFFF`).
- An entry's data starts at `offset + 30 + nameLength + extraLength`, both lengths read from its **local** header; the
  compressed size comes from the central directory. Read with `file.slice()`, never the whole file.
- Inflate through `DecompressionStream('deflate-raw')` with a reader loop that cancels once past `maxBytes`.
- Parse with `DOMParser` as `application/xml`, find elements with `getElementsByTagNameNS('*', …)`, and treat a
  `parsererror` as failure.
- Cover order: `properties` contains the word `cover-image`; the item whose id equals `<meta name="cover">`'s content;
  the first `image/jpeg` or `image/png` item with "cover" in its id or href, any case.
- `generateThumbnail()`: a branch after RTF, wrapped in try/catch returning null, that calls
  `generateThumbnail(coverFile)`, so the image branch does the scaling.
- `docsMissingPreview()`: add `epub` to the pattern.

- [ ] **Step 4: Run the new test and its neighbours**

Run: `cd tests && for t in epub_preview rtf_preview thumbnails unused_previews grid_view; do ~/.venvs/playwright/bin/python test_$t.py; done`
Expected: every check prints `True`.

- [ ] **Step 5: Docs and version**

`APP_VERSION` becomes `1.81.0`. README (en and de): name EPUB covers in the "Create missing previews" sentence and in the
list of how previews are made. Architecture note: four input types, the cover order, the limits, the spec's path.

- [ ] **Step 6: Run the full page suite, output to the scratchpad**

Expected: no failed check that `feature/combine-changes` doesn't also have.

- [ ] **Step 7: Commit**

```bash
git add dossiary.html tests/test_epub_preview.py README.md README.de.md docs/architecture/02-data-and-fields.md
git commit -m "feat: 1.81.0: an EPUB's preview is its cover"
```

### Task 2: The Mac app

Starts only after the home tests: the build VM tests the main `dossiary-osx` checkout, which must stay on
`feature/combine-changes` until then. Afterwards create `feature/epub-covers` there from the branch that holds 0.36.0.

**Files (in `dossiary-osx`):**
- Create: `MacCore/Sources/MacCore/ZipReader.swift`, `MacCore/Sources/MacCore/EpubCover.swift`
- Modify: `MacCore/Sources/MacCore/Previews.swift` (`isPreviewable`, `make(from:)`, `loadImage`, the type's comment)
- Create: `MacCore/Tests/MacCoreTests/EpubCoverTests.swift`; modify `PreviewsTests.swift`
- Create: `MacCore/Tests/MacCoreTests/Fixtures/epub/*.epub`
- Modify: `README.md`, `AGENTS.md`, `docs/parity-checklist.md`, `project.yml`

**Interfaces:**
- `struct ZipReader { init(url: URL) throws; var names: Set<String> { get }; func data(_ name: String, maxBytes: Int) throws -> Data }`
- `enum EpubCover { static func imageData(from url: URL) -> Data? }`
- `Previews.loadImage` takes a `CGImageSource`, so a file and a cover's data share it.

- [ ] **Step 1: Fixtures.** Add a `--write-fixtures <folder>` option to the page's `tests/test_epub_preview.py` that
  writes every book of the table under a fixed name. The over-limit book compresses to a few KB, so all can be committed.

- [ ] **Step 2: Write the failing tests**

`EpubCoverTests`: `imageData` is non-nil for each "preview" book and nil for each "none" book, with the same names as in
the page's table. `PreviewsTests`: a document with `files/3.epub` is in `candidates.missing`; `prepare` on the EPUB 3 book
gives `.made`, and `longestSide` of the result is 640; on the book without a cover it gives `.failed` and writes no file.

- [ ] **Step 3: Implement**

Same rules as in Task 1. Read with `FileHandle` seeks. Inflate with `compression_stream` and `COMPRESSION_ZLIB` (raw
deflate), stopping past `maxBytes`. Parse with `XMLDocument` and the option `.nodeLoadExternalEntitiesNever`, matching on
`localName`. Check the first bytes for JPEG, PNG, GIF or WebP.

- [ ] **Step 4: Run in the build VM**

Run: `id=$(/Volumes/Makes/Projects/Paperless/dossiary-tart/submit.sh tests mac-core) && /Volumes/Makes/Projects/Paperless/dossiary-tart/submit.sh --wait $id`
Expected: `done exit 0`, and `EpubCoverTests` in the log.

- [ ] **Step 5: Docs and version, commit**

`MARKETING_VERSION` 0.37.0 in `project.yml` and the regenerated project file. README, AGENTS and the parity checklist
name EPUB next to PDF, JPEG and PNG.

```bash
git commit -m "feat: 0.37.0: Create Missing Previews takes an EPUB's cover"
```

## Afterwards (with the owner)

Try two or three real EPUBs in the page and on the Mac, look at one on the iPhone, then release the page and the Mac app
together, raising `expectedPageVersion` with the page's release.
