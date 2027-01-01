# Previews for EPUB documents: the book's cover (design)

Date: 2026-12-27. Page 1.81.0, Mac app 0.37.0. Status: approved in conversation ("cover is enough").

## Why

EPUBs can be dropped into the page, but their grid cards say "No preview". The cover makes a book recognisable.

## Goals

- An EPUB's preview is its cover: whole, uncropped, longest side at most 640 px, never enlarged, JPEG on white.
- The page makes it when an EPUB is added, with "Regenerate preview", and with "Create missing previews (N)", which
  counts EPUBs.
- The Mac app's "Create Missing Previews" does the same. The iPhone app shows the resulting files unchanged.
- No cover, or a damaged, encrypted or oversized file: "No preview" stays, without an error message.

## Not goals

Reading a book in Dossiary, full-text search, title and author from the book, adding EPUBs on the Mac or iPhone,
drawing a text page for a book without a cover, changing what Quick Look shows in the Mac's preview pane.

## Approaches

1. **Read the cover picture out of the file (chosen).** Small, no new library, the same result in the page and on the
   Mac. A book that names no cover gets no preview.
2. **Render the first page with an EPUB library (epub.js).** Covers books without a cover picture, but needs another
   CDN library, and draws the book's own HTML in the page.
3. **Quick Look thumbnails on the Mac only.** Little code, but nothing in the page, and what Quick Look gives for an
   EPUB is unverified.

## How it works

- An EPUB is recognised by the `.epub` extension or, in the page, the type `application/epub+zip`.
- Zip: read the end record and the central directory, then only the entries needed, with ranged reads. Methods 0
  (stored) and 8 (deflate). The page unpacks with `DecompressionStream('deflate-raw')`, the Mac with Apple's
  Compression framework. Zip64 and encrypted entries give no preview.
- `META-INF/container.xml` names the package file. The cover is, in this order: the manifest item whose `properties`
  contain `cover-image` (EPUB 3); the item whose id is the content of `<meta name="cover">` (EPUB 2); the first
  JPEG or PNG item with "cover" in its id or path. When one isn't a usable picture (often it is the cover's page), the
  next is tried, up to eight. The meta may also give the item's path, and `image/jpg` counts as JPEG (after the review).
- The item's path is percent-decoded and resolved against the package file's folder; a path out of the book is refused.
- Only JPEG, PNG, GIF and WebP covers. No SVG.
- Limits, checked while unpacking and not only from the sizes the file states: XML files 5 MB, cover 20 MB. The book
  itself has no size limit, since it isn't read whole.
- Nothing from the book is inserted into the page or run: XML is only parsed, the cover is only decoded as an image.

## Tests and docs

- Page: a Playwright test in the style of `test_rtf_preview.py`, with EPUBs built in the test: EPUB 3, EPUB 2, the
  name fallback, stored and deflated entries, no cover, broken file, oversized cover, "Create missing previews".
- Mac: the same cases in MacCore's tests, and EPUB among the preview candidates.
- README (en, de), architecture notes, the Mac's README and parity checklist name EPUB. No new interface texts.

## Release

Built on `feature/epub-covers` branches from the unreleased `feature/combine-changes`, in separate worktrees so the
checkouts for the home tests stay as they are. Released after those tests, page and Mac app together.

## Builder's calls

The name fallback, the picture types and the limits above; the version numbers.
