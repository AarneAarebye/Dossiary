# Dossiary

*[Diese Anleitung auf Deutsch lesen](README.de.md)*

**New here? Start with the [User Guide](USER_GUIDE.md) instead** — this
README covers the technical internals (schema, architecture, testing).

A local-first, browser-based document archive: capture, OCR, tag, and browse
your own documents — no server, no account, no upload. Everything lives in
one SQLite database and a folder of files on your own disk, opened and
written directly by the browser.

## Why

Most document-management tools want your files in their cloud. Dossiary
is the opposite: it's a single HTML file that reads and writes a
folder you choose, using the browser's
[File System Access API](https://developer.mozilla.org/en-US/docs/Web/API/File_System_API)
and [sql.js](https://github.com/sql-js/sql.js) (SQLite compiled to
WebAssembly) — nothing is ever uploaded anywhere. Point it at a folder,
and that folder *is* your archive.

It also has no native-code dependency of any kind, so it runs identically on
Apple Silicon or Intel, macOS/Windows/Linux — anywhere a modern Chromium
browser runs — indefinitely, with no risk of the "Intel-only app stops
working" problem that motivated this project in the first place.

## Features

- **Library details** — give a library a title and a short description.
  Both are saved in the library itself, so every device that opens it shows
  them. Edit them from Tools → Library details…, by clicking the library's
  name in the header, or with the ✎ pencil on an entry in Recent libraries.
  The title appears in the header and in the Recent libraries list (the
  folder name is shown while it is empty).
- **Recent libraries** — the last 5 libraries you've opened show up on the
  startup screen; click one to reopen it with a single permission-confirm
  click, no need to browse to the folder again. This works by storing the
  folder's access handle in your browser's IndexedDB and re-requesting
  permission on it, not by uploading or copying anything — the data itself
  is never touched until you click. Remove an entry with its ✕ (e.g. on a
  shared computer, or a library you're done with) — there's no separate
  setting to turn this off; removing is the opt-out. Note that on `file://`
  pages, IndexedDB storage is shared across every local file you open in
  the browser, so in principle any other local HTML page you open could
  read a stored library's access handle too — though it would still need
  you to click Allow on a permission prompt naming the real folder.
- **Browse** — sortable, searchable, filterable list of every document in
  the library, with Category/Type/People filters and, for any custom field
  toggled into the generic column system (see "Any single-valued custom
  field can become a table column, a filter, and offer autocomplete"
  below), its own filter dropdown too. Search matches title, category,
  subcategory, document type, notes, OCR text, tags, people, and every
  custom field's value. Amount gets a dedicated **range filter** instead of
  a dropdown (a dropdown of every distinct amount wouldn't be useful) — a
  min and a max number input in the toolbar, either or both optional, plus
  a separate "Amount not set" checkbox for finding documents with no saved
  Amount at all (which disables the min/max inputs while checked, since the
  two are mutually exclusive ways of filtering the same field).
- **Capture** — add a new document (PDF or image), with client-side OCR via
  [Tesseract.js](https://github.com/naptha/tesseract.js) running entirely in
  your browser. Language options: German, English, or both auto-detected
  together, plus single-language French, Spanish, Chinese (Simplified),
  Chinese (Traditional / Cantonese — Tesseract has no separate Cantonese
  model, since Cantonese text is written with the same traditional-character
  script), and Armenian. For JPEG/PNG images, and for scanned PDFs with no real text
  layer of their own, this also builds a **searchable PDF** — the
  image with an invisible, selectable text layer positioned over each
  recognized word (the same "sandwich" technique tools like `ocrmypdf`
  use) — while the original image is preserved untouched in a folder
  named by its own SHA-256 (`files/<sha256>/<name>`), so it can never be
  changed without that showing. Documents already in the library get the same
  treatment later via the detail panel's **Make searchable** button: it
  OCRs a saved scan and rebuilds it as a searchable PDF, keeping the
  untouched original (PDFs that already contain text are left alone).
  Select several documents to do the same for all of them from the
  bulk-action bar's **More ▾** menu: they're processed one after another, with progress, a
  Stop button, and a summary of what succeeded. **Library check** shows
  what isn't searchable yet in two counts: PDFs not checked yet (a quick
  "Check for text" opens each one to look for a text layer, without OCR --
  most PDFs from Mariner or a ScanSnap already have one) and documents that
  need OCR, which you can show in the table or make searchable in one go. A
  document whose OCR text you've typed in yourself is already searchable and
  isn't counted. When OCR finds no text at all (a blank page, a photo,
  handwriting), that's reported as such rather than as a failure; try
  another OCR language. If a file can't be saved, the message names it and
  says why — a read-only file, for example, needs its "Locked" setting
  removed in Finder.
  A PDF's own text is also copied into the document's OCR text when that's
  empty, so the app's search (and Spotlight) find it by its contents; the
  duplicate check does this for free while it reads the files anyway, and
  Library check counts PDFs whose text isn't in search yet so "Check for
  text" can catch up older ones too.
  If you're starting from a paper document, a "Need to
  scan a paper document first?" toggle in the capture form explains how to
  scan it first — Image Capture or Preview on macOS, the Windows Scan app
  on Windows, detected automatically — since a browser has no way to drive
  scanner hardware directly — see Limitations below.
- **Scanning** — 📷 **Scan** opens a dialog listing every scanner a scan
  helper on this computer offers, with only the settings that scanner
  supports (paper source, both sides, color, resolution, for a flatbed
  scanner that offers them the format (PDF, JPEG or PNG, for photos) and the
  paper size, and for the ScanSnap iX500 "split on blank pages"). Two helpers are supported:
  [dossiary-scan-helper](https://github.com/AarneAarebye/dossiary-scan-helper)
  for most scanners (macOS and Windows), and
  [scanix500](https://github.com/AarneAarebye/iX500) for a ScanSnap iX500.
  Dossiary finds them by itself on ports 8766 and 8765; a helper on another
  port can be entered in the dialog or in Field Settings. Each browser pairs
  with a helper once: the helper's "Pair a Browser…" shows a 6-digit code to
  type into the dialog. Scanned pages land in the Inbox. To turn a stack
  into several documents (Scan Multi), tick "Split the
  stack at blank sheets" (offered by scanners that can do it, such as the
  iX500) and put a blank sheet between the documents: a sheet with nothing
  on either side starts a new document and is left out. Ticking it also ticks "Skip blank
  pages", which removes the blank backs of one-sided letters, and the scan
  button then reads "Scan and split". Dossiary remembers the last scanner
  and settings per library. (There used to be a separate 📸 Scan Multi
  button for this; since v1.51 it's the checkbox.) What each combination
  gives, for a stack of one- and two-sided letters scanned two-sided with
  blank separator sheets (the dialog shows the same table under "What do
  these options do?"):

  | Split | Skip | Result |
  |---|---|---|
  | ✓ | ✓ | One document per letter, blank backs removed |
  | ✓ | – | One document per letter, blank backs kept |
  | – | ✓ | One document, all blank pages removed, separator sheets too |
  | – | – | One document with every page |

  The scanner doesn't have to be attached to this computer. An iX500 can
  hang off a Raspberry Pi running scanix500-server: Dossiary still talks
  only to the scan helper on its own computer (version 0.3.0 or later),
  which pairs with the Pi once ("Add network scanner…", then pressing Scan
  on the iX500) and forwards each scan over HTTPS with a pinned
  certificate. The PDF comes back as soon as the paper has gone through;
  the Pi makes it searchable in the background, and the searchable PDF
  then replaces the scan, with the original kept.

  ![Dossiary talks to the scan helper on localhost; only the helper's hop to scanix500-server on the Raspberry Pi crosses the network. A measured 6-page duplex scan reaches the Inbox after 27 s and is searchable after about 179 s, against 332 s if the Pi recognised the text first.](docs/images/pi-scan-path.svg)
- **Inbox** — a lightweight amber banner appears on opening a library if its
  `inbox/` folder (at the library root, alongside `library.sqlite` and
  `files/`, and created automatically the same way `files/` is — no manual
  setup needed before dropping a file in by hand or pointing `scan_watch.py`
  at it) has any files waiting in it. Click "Add all" (or the toolbar's
  always-visible "📥 Check inbox" button, for anything staged after the
  library's already open) to add every staged file with default values
  (just the file, plus a filename-derived title) — the rest of the metadata
  is left blank for you to fill in from the document's own Edit dialog
  afterward. This pairs with the standalone
  [`scan_watch.py`](#scan_watchpy-watched-folder-helper) script below, which
  moves finished scans from wherever your scan software saves them into that
  `inbox/` folder — Dossiary itself never watches the filesystem or
  writes a document automatically; adding files from the inbox always
  requires this explicit click.
- **Drag and drop** — drop one or more files anywhere on the page while a
  library is open, and each becomes its own document, added to the review
  queue below with the same defaults the Inbox uses.
- **Review queue** — a second stage after the Inbox: every document added
  from the inbox (category, type, and date all still blank at that point)
  is automatically flagged "needs review" and shown in the "🚩 Inbox" nav
  item alongside "📁 All Documents" and "🗑 Waste bin," instead of sorting
  to a possibly-unnoticed spot in the main table. Click a queued document to
  open it, then "Edit" to fill in its metadata. Only the explicit "Done"
  button — in the document's own detail view — clears the flag and moves
  it out of the queue; saving an intermediate edit does not, so you can
  save your progress partway through without losing your place in the
  queue. Any document can be flagged this way, not just inbox imports —
  open a document and click "Flag for review" if you want to come back to
  it later. Flagging and archiving are independent: flagging an archived
  document doesn't unarchive it, and vice versa — an archived document
  lives in the **📦 Archive** view (and in the main table with "Show
  archived" ticked), same as any other archived document.
- **Archive view** — "📦 Archive" in the nav lists every archived document,
  with its count, so All Documents + Inbox + Archive + Waste bin always add
  up to the library's total. Select documents there and the bulk bar's
  button becomes **Unarchive**.
- **Suggested values while reviewing** — when a document in the review
  queue has OCR text, its Edit form suggests a date, an amount and a
  currency read from that text (the first plausible date; the amount only
  from a line naming a total). Suggestions are amber with a "please check"
  note, only fill empty fields, and clear the moment you edit them. Running
  OCR in the capture or Edit form suggests them too.
- **Autofill from earlier documents** — type a title an earlier document
  already has (a merchant or sender you've filed before) and the empty
  Document Type, Category, Subcategory, Payment method and Currency are
  filled in from the most recent one, marked amber with a note saying where
  they came from. Values you've entered are never replaced.
- **Rename or merge values** — "🛠 Tools → ✎ Rename or merge values…"
  lists the categories, subcategories, document types, tags, people, or
  values of a text custom field, each with how many documents use it.
  Rename one to fix a typo everywhere at once; rename it to a value that
  already exists (e.g. "Grocery" → "Groceries", "Food" → "food") to merge
  the two. Smart Collections, a type's field setup and the default type
  follow along.
- **Backup** — "🛠 Tools → 🗄 Back up library…" copies the whole library
  into a new dated folder inside a folder you choose (an external disk, a
  different cloud). A backup is just another library folder: to restore,
  open it. Every backup also contains `dossiary.html` and a short
  `How to open.txt`, so it opens on any computer with Chrome or Edge even
  without Dossiary installed. A reminder on opening the library (every 30
  days by default, adjustable, or off) tells you when a backup is due.
- **Grid view** — documents are shown as preview tiles by default; the
  **☰ List / ▦ Grid** switch at the right of the "Showing N of M" line
  changes to a table and back, with a slider for the tile size; the choice is remembered per
  library. Tiles work like rows (with their own **Select all visible** above them): click to see details, double-click to
  open, right-click for the menu, tick to select, J/K to move. Documents
  without a preview show a placeholder, and **Create missing previews**
  makes them for the listed documents (images, PDFs, RTF files and, since 1.81.0, EPUBs; it can be stopped). New previews
  are twice as sharp as before and stored as compact JPEGs; **Recreate
  older previews** replaces small ones (for example those migrated from
  Mariner) with sharp ones, leaving any that are already large enough
  alone. Library check then offers to delete the old preview files no
  document uses any more.
- **Split by category** — in the capture and Edit forms, **+ Split across categories**
  divides a document's Amount into lines, each with a category, an amount
  and an optional note (one supermarket receipt: groceries plus household
  items); whatever isn't split stays with the document's own category. The
  lines can't add up to more than the Amount. Reports broken down by
  Category count each line under its own category (the grand total doesn't
  change), and the Category filter and Smart Collection category rules
  find a document through its lines too. The lines show in the detail
  panel and the Spotlight sidecar, and renaming or merging a category
  updates them.
- **Calendar view** — the third option on the same switch
  (**▤ Calendar**): a month grid with each document on its own date,
  starting on your language's first weekday, with ‹ › to change month and
  **Today** to come back. **Document Date | Date Added** chooses which date
  places a document: the document's own date (documents without one are
  listed below the month), or the day it was added to the library. The
  choice is remembered per library, like the view. It shows whatever
  the search and filters list, and its entries work like rows (click,
  double-click, right-click, drag onto a collection, J/K).
- **Page tools** — **Edit pages…** in the detail panel shows a PDF's pages:
  rotate them, reorder them, remove them, add pages from another PDF or an
  image, or split the document with ✂ into several (each part becomes its
  own document with the same category, tags, people and fields). To join
  documents, select them and choose **More ▾ → Combine…**: their pages go
  into one PDF, in an order you choose; the document whose details you
  keep gets the combined file and the others move to the Waste bin with
  their files untouched. The original file is always kept.
- **Export** — select documents and choose **More ▾ → Export…** in the
  bulk-action bar to copy their files into a folder you pick. Each export
  creates its own new subfolder there (named by its title and the date and
  time, e.g. `Tax 2025 · 2026-11-08 14-32`, or `Export …` without a title), so
  exports never mix; the files are named by date and title,
  with an optional `index.csv` of their details (amount, currency, tags,
  custom fields…) — handy for a tax advisor. Exported PDFs carry their
  details in the PDF's own properties too (title, subject from category
  and type, tags as keywords), so they show in Finder's Get Info or a PDF
  reader; this can be switched off, and a PDF that can't be opened is
  copied unchanged. Nothing in the library changes — only the copies get
  the details. The dialog also has an optional **Title** and **Description**
  for the export (prefilled from the library's own, changeable for this
  export only, up to 60 and 300 characters). With the `index.csv` they are
  saved as an `export-details.json` beside it, and shown when the folder is
  imported; leave both empty and no such file is written.
- **Export as library** — select documents, choose **More ▾ → Export…** and
  pick **New library** under **Export as** to make a new, ready-to-open `<Name>.dossiary` library from
  them: to hand documents to someone, or to split a library. **Copy** leaves
  this library as it is; **Move** puts the documents in this library's Waste
  bin once the new library is written (restoring them undoes it). The new
  library gets only the fields and settings these documents use, or
  everything from this library if you choose. A document whose file can't
  be read is left out and listed.
  **What to create** can also bundle Dossiary itself: the library plus a copy
  of `dossiary.html` and a short `How to open.txt`, as a folder, a `.zip`
  file, or both — something you can send to a person who doesn't have
  Dossiary. They unzip it, open `dossiary.html` in Chrome or Edge on a
  computer, and choose the library folder. Dossiary downloads its own copy at
  the version you're running; offline, it asks you once to choose
  `dossiary.html` and remembers it. The zip isn't compressed (scans barely
  shrink), so large bundles are better sent by AirDrop, a shared folder or a
  USB stick than by email.
- **Import a folder or earlier export** — **Tools → Import a folder or
  earlier export…** adds every file in a
  folder you pick as a new document. If the folder has an `index.csv` (as
  Export writes it), each file listed there gets its title, date, category,
  tags, amount and other details back and is filed; any other file — or
  every file, when there's no `index.csv` — goes to the Inbox for review.
  The folder isn't changed, and files already in the library are skipped. The Date Added column
  is read under its earlier name "Imported" too (exports before 1.77.0). If the folder has an
  `index.csv`, you can also add the imported documents to a new or an
  existing collection; only the files listed in `index.csv` are added (a
  skipped duplicate that has a row is added too). Smart collections are not
  offered. The choice starts on **A new collection**, named after the
  export's title (or the folder's name) plus the date and time, e.g.
  `Birgit's papers · 2026-11-07 14:32` — change it, or pick **No collection**.
  If the folder also has the `export-details.json` an export writes, the
  dialog shows its title and description under "About this export"; the
  file itself is never imported as a document. Dossiary versions before 1.61.0
  don't know this file and would add it to the Inbox as a document.
  If you pick a folder that holds several exports (a folder without its own
  `index.csv` but with export subfolders), the dialog lists them with title,
  description and the number of files listed, all ticked; you import the
  ticked ones in one go, each into its own new collection (or all into no
  collection or one existing one). If one export fails, the next still runs.
  Extra `index (2).csv` files from older exports made into the same folder are
  skipped, not imported as documents (unless the folder's `index.csv` lists
  them: then they are exported documents and come back as such). Dossiary versions before 1.63.0 see only
  the subfolders of such a parent folder; pick an export subfolder instead.
- **Share** — **Share…** (in a document's panel, or More ▾ for a selection)
  hands the files to your system's share sheet — Mail, Messages, AirDrop or
  any other app that offers it — named like exported copies and, for PDFs,
  with the same details. The files are read first, then you click
  **Share**. In a browser that can't share files, the dialog offers Export
  plus an email already listing the documents, to attach them yourself.
- **A list opens with a document selected** (since 1.81.0) — the one you
  selected there last, or the first. It is remembered in this browser, for
  each library and each view.
- **Keyboard shortcuts** — press **?** for the list. J/K (or ↓/↑) move
  through the documents, E edits, D marks the current one Done and moves to
  the next, Enter opens its file; in the Edit form Ctrl/⌘+Enter saves and
  Ctrl/⌘+Shift+Enter is Save & Done — handy for working through the review
  queue.
- **Waste bin** — "Delete" on a document doesn't actually destroy anything;
  it just moves the document to the "🗑 Waste bin" (from the toolbar),
  where it stays until you click "Restore" — there is no "empty bin"
  action anywhere, so nothing you delete is ever truly gone. A deleted
  document is hidden everywhere else, including the main table with "Show
  archived" checked and the review queue, and its detail view only offers
  Restore until you do. Files on disk, thumbnails, and the sidecar `.txt`
  are never touched either way.
- **Reports** — a 4th nav view totals your documents by Category, Type,
  People, Tags, or any custom field, grouped by currency so amounts in different
  currencies are never added together, with a date-range filter and a
  print-friendly layout for tax season or expense reimbursement. Click any
  row, including a currency's Grand total, to jump to the documents
  behind that number in the regular table, with a "← Back to Reports"
  link to return. Each currency also gets a pie chart of its totals beside
  the table, which doubles as the legend (the 7 largest values get their
  own colour, the rest share "Other"); clicking a slice works like
  clicking its row. Negative totals are left out of the chart, and a
  People or Tags breakdown gets none, since a document counts once per
  name there.
- **Collections** — organize documents into your own named groupings, reachable from an expandable Collections section in the nav. Manual collections are hand-picked lists (select documents in the table to bulk-add them to a collection, bulk-archive, bulk-delete, or bulk-flag for review, or add one at a time from a document's own detail view, or drag rows or grid tiles onto a manual collection in the nav — a checked row brings the whole checked selection along); Smart Collections are live views defined by rules — *field, condition, value*, matching all or any of them — that keep matching new documents automatically. Create one from scratch (Tools → Manage collections → **+ New smart collection**), or save the toolbar's current filters with **☆ Save as Smart Collection**; either way it can be changed later with **Edit rules…**. Collections can be grouped into folders (Tools → Manage collections → **+ New folder**, then pick a folder per collection); each folder folds open and shut in the nav, and deleting one keeps its collections. Rules cover text (is, contains, …), tags and people (includes), numbers such as Amount (at least, at most, between), checkboxes, archived/in-review status, empty/not empty, and dates — including relative ones like *in the last 30 days*, *this month* or *last year*, re-evaluated every day.
- **Spotlight/Finder search** — every captured document also gets a plain
  `.txt` sidecar file (title, category, tags, notes, OCR text, custom
  field values) written next to it, so macOS's built-in file search can
  find documents by fields that otherwise only live inside
  `library.sqlite`. A `.txt` document doesn't get a separate search
  file because that file would have the same name as the document's own
  file. This isn't a real Spotlight *integration* (not
  possible from a browser — see Limitations below); it's just an ordinary
  text file that happens to get indexed like any other.
- **Custom fields, fully generic** — text, number, date, checkbox, and
  person fields (Organization, Year, Date From, Paid, Reimbursable,
  Author, Collaborator — whatever your library uses) are all modeled the
  same way, backfilled from Mariner's own field definitions and values.
  Not a fixed set of hardcoded fields. A person-type field works like
  People itself (see "Tag & organize" below): comma-separated, a document
  can relate to more than one person through it, and every person-type
  field shares the same underlying list of names, so someone typed into
  Author autocompletes and searches the same as one typed into People.
- **Reminders** — give any custom field the `Reminder` type (alongside
  Text/Number/Date/Checkbox/Person) to turn it into a due-date source —
  Renewal Date, Warranty End, Inspection Due, whatever you need, and a
  document can carry more than one. Dossiary checks what's due whenever a
  library opens, and on demand via the toolbar's "🔔 Check reminders"
  button, listing anything due or overdue (soonest/most-overdue first)
  with a per-row snooze — 1 week, 1 month, 3 months, or a custom date —
  for anything you're not ready to handle yet; a snoozed reminder
  resurfaces on its own once the snooze passes, no un-snooze step needed.
  "Dismiss" stops reminding you about that field on that document for
  good (re-enable it from the Edit form), and "Delete" clears the
  reminder date itself.
  This is checked on demand only — see Limitations below.
- **Quick "Add reminder"** — right-click any document (or use its detail
  view) for a one-click reminder that needs no field configured first:
  Today, Tomorrow, Next week, or a custom date. It's the same `Reminder`
  field type under the hood, via a single reserved field created
  automatically the first time you use it.
- **Tag & organize** — category, subcategory, document type, payment
  method, amount, date, notes, people, custom fields, and free-form tags
  per document — a document can relate to more than one person, filterable
  the same way tags are
- **Open originals** — one click to open the actual file from disk
- **File paths shown in the detail view** — a `File` line (and `Original`,
  for the untouched copy of the file as you added it, kept for nearly
  every document captured or added via the Inbox) showing the
  path relative to your library folder, so you can find it yourself in
  Finder (macOS), File Explorer (Windows), or your file manager (Linux).
  Browsers have no API to reveal a file in the OS's file manager directly
  or expose its absolute path, so this is as close as the app can get.
  Each line also shows that file's size (e.g. `· 2.4 MB`), so you can
  compare a searchable PDF with the original it was built from, or
  "missing" if the file can't be found.
- **Detail panel and context menu** — clicking a row shows its details
  and actions (Open file, Edit, Archive, Flag for review, Add to
  collection, Delete, ...) in a side panel next to the table; the toolbar
  can collapse it to give the table more width. Right-click a row for the
  same actions in a context menu, and double-click a row to open its file.
- **Edit** — select any document, then "Edit" to update its metadata (title,
  category, subcategory, type, payment method, amount, date, people, tags,
  custom field values, notes, OCR text) after the fact. This only ever
  changes `library.sqlite` — the underlying file on disk is never touched
  or replaced.
- **Bulk edit** — check several rows and click "Edit" in the bulk-action
  bar (or right-click a checked row) to set fields across all of them at
  once. Only fields you tick "Apply to all" for are written; Tags and
  person-type fields can either add to what each document already has or
  replace it. A hint warns when the selected documents currently disagree
  on a field you're about to overwrite.
- **Library check** — "🛠 Tools → 🔍 Library check" looks for
  problems across the whole library: exact duplicate files (by content
  hash) and likely duplicates (same title and date), documents whose file
  or original is missing on disk (with a "Re-link…" button to pick the
  file again), tags or people no longer used by any document, and custom
  fields no document has a value for — noting when one is still set up
  for a document type, or only used by documents in the Waste bin (each
  with Delete, after confirmation; deleting a field also removes its
  per-type setup, its description, and any Smart Collection filter on
  it). It also lists Unreferenced files: files in `files/` that no
  document uses, excluding files changed within the last hour. You can
  open individual files, add them as new documents, or remove them
  individually or all at once. The add action isn't available for `.txt`
  files, which are usually search files left behind by removed documents.
  Removed files move to the library's hidden `.removed` folder.
  Clicking a document in a duplicate group
  shows just that group in the table, so you can compare the copies and
  archive or delete the extras, with a link back to Library check. If a
  group turns out not to be a real duplicate, tick its "Not a duplicate"
  box: it moves under one collapsed line, "Marked as not a duplicate",
  below the groups still waiting for a decision (and reappears unmarked if
  another document later joins it). Open the line to see the marked groups
  or to untick one. The
  first run has to read every file once to fingerprint it, which can take
  a while on a large or cloud-synced library (iCloud Drive files may need
  to download first); it reads several files at once, saves progress as
  it goes, and has a Stop button, so the next Library check simply picks
  up where it left off. Capture also warns when you pick a file
  that's already in the library, and the Inbox/drag-and-drop skip exact
  duplicates and say so on the status line.
- **Storage stats** — "🛠 Tools → 💾 Storage stats" shows how much
  disk space the library folder uses: documents (split into active files,
  preserved originals, and untracked files no document points to),
  previews, inbox, and the database itself. Read-only; nothing is changed.
- **Dossiary Sync** — "🛠 Tools → 🔗 Dossiary Sync…" connects Dossiary
  once to [Dossiary Sync](https://github.com/AarneAarebye/dossiary-sync)
  on this Mac (it shows a code in a notification; only `127.0.0.1` is ever
  contacted), so that while a synced library is open the page checks it
  with Dossiary Sync: it picks up newer versions, its own saves move the
  base on, and a deletion elsewhere is noticed.
  While a shared library's first version uploads to the Pi, the status
  line shows "Uploading to the Pi… m:ss" with the time so far, says when
  the Pi can't be reached or the upload has a problem, and says when it is
  done.
- **New scans** — with Dossiary Sync 0.46.0 connected, the hub's admin sees
  scans made on the hub without a computer: a line above the documents (and on
  the start screen) says how many are waiting. "Show" lists them with their
  pages; each one is added to the open library, where it waits in the Inbox
  view, or deleted (the hub keeps it for 30 days).
- **A tidy toolbar** — the toolbar keeps what you use every day (Check
  inbox, Check reminders, Scan, Add document, Details, Columns); occasional
  actions — Manage fields, Manage collections, Library check, and Storage
  stats — live in the "🛠 Tools" dropdown next to it. "⇄ Switch library"
  sits right next to the open library's name in the header; it returns to
  the start screen, where you pick a recent library or open another
  folder. Buttons you never use (no scanner, say) can be hidden with
  "🛠 Tools → 👁 Toolbar buttons…"; the choice is saved per library, and
  Add document and Tools always stay.
- **Configurable columns & filters** — the "⚙ Columns" button in the
  toolbar lets you show/hide table columns (Category, Type, Payment method,
  People, Date, Date Added, Amount, Tags, and File type — the file's
  extension such as PDF or JPG, hidden until you switch it on); each one
  that supports filtering
  shows or hides its matching filter dropdown at the same time. The choice
  is saved in `library.sqlite` itself, so it travels with the library
  folder rather than being tied to one browser or device. Any custom field
  flagged to show as a column also gets its own filter dropdown here, the
  same way the built-in fields do.
- **The table header stays visible while scrolling** — useful once a
  library has enough documents that the list genuinely scrolls. The
  document list itself is a bounded, independently-scrolling area (not
  the whole page), so column headers (and the ability to click one to
  sort) are always in reach no matter how far down the list you are.
- **Document previews** — every document can show a small preview image in
  its detail view. Migrated documents get Mariner's own thumbnail, copied
  over directly by `migrate_to_new_library.py`. Newly captured documents
  get one generated automatically (an image gets downscaled directly; a
  PDF gets its first page rendered via [pdf.js](https://mozilla.github.io/pdf.js/);
  an RTF gets its first page drawn via [rtf.js](https://github.com/tbluemel/rtf.js);
  an EPUB shows its cover, if it has one).
  A "Generate preview" / "Regenerate preview" button in the detail view
  lets you create one on demand for any document that's missing one, or
  refresh an existing one.
- **Dynamic fields per document type** — capture/edit forms only show the
  custom fields (and People) actually configured for whatever document
  type you've picked, in the configured order, mirroring how Mariner
  Paperless itself decided which fields to display per type. An
  unconfigured document type (a brand new type, or a library where this
  wasn't tracked) shows none of its custom fields at all — matching
  Mariner's own behavior, where fields have to be explicitly assigned to
  a type before they show up.
- **Date defaults to today when capturing** — since that's right for a
  freshly-received document but wrong for a backlog of older mail, it's
  visually flagged (amber-tinted, with a "double-check this" note) until
  you actually touch the field, so an unreviewed guess doesn't quietly
  pass for a real value.
- **Clear button on every datalist field, plus Amount and Currency** — a
  small "✕" on Category, Subcategory, Document Type, Payment method,
  People, Tags, Amount, and Currency, in both capture and edit forms,
  clears that one field and refocuses it — for the datalist-backed fields,
  this pops the full list of existing values back up instead of staying
  filtered to whatever was typed before, handy when you want to pick a
  different value from the list rather than retype one.
- **Make an existing document searchable** — the Edit dialog has its own
  "Make searchable" button. For a document that isn't searchable yet it
  queues Dossiary's own OCR in the background (like a scan's fallback; the
  text and the searchable PDF appear in the document when it's done, and
  the OCR text box is locked until then). For a document that already has
  a text layer it just reads the text out of the saved file into the OCR
  text field, rendering every page of a PDF to an image first.
- **Document Type is placed prominently, near the top of both forms** —
  since it's the one field that determines whether Organization, People,
  or any custom fields show up at all (see "Dynamic fields per document
  type"), it's deliberately not just another field in the middle of the
  form. It follows the title and date (since 1.80.0, as in the details
  panel); everything below it reflects that choice.
- **Field settings** — "🛠 Tools → ⚙ Manage fields" opens a dialog for
  managing which fields show per document type (and in what order), plus
  a default document type and a default currency that pre-fill the Add
  Document form (see "Amount has a linked Currency field" below), plus two
  per-field checkboxes — **Column** and **Autocomplete** (see below) —
  available for any real custom field. Mirrors Mariner Paperless's own
  Document Types / Fields / Display Fields screen: pick a type on the
  left, add fields to it from the middle column, reorder or remove them on
  the right — changes save immediately. The type list holds the document
  types already in use (a brand new type comes into existence by typing it
  into the Add/Edit form, not from this dialog). A type no document uses
  but that still has fields set up gets a **Remove field setup** button
  under the list, which takes it off the list (its fields and values stay);
  removing such a type's last field does the same. To set up a type you've
  just typed, use **Set up fields for this type…** under Document Type in
  the Add/Edit form: it opens this dialog on top of the form with that type
  selected, and closing it brings you back to the form with the new fields
  in place and everything you'd typed kept. The dialog is also scoped to
  toggling/reordering *existing* custom fields — it doesn't create new ones from scratch (see
  below for where that happens instead). Any custom field can be
  **renamed** from the ✎ button next to it in the dialog's Field
  Descriptions list — its values, per-type setup, description, and any
  Smart Collection filtering on it all follow the new name. People,
  Amount, Currency, Payment method, and Reminder can't be renamed, since
  the app relies on those names. **Payment method is a completely
  ordinary custom field** — despite being a mandatory, always-present field
  in Mariner itself, there's no reason for a general-purpose tool to keep
  it as a hardcoded special case, so it's just one more row in the Fields
  list: toggleable per document type, reorderable, and (see below)
  column/filter/autocomplete-able exactly like anything else. Amount keeps
  a small, deliberate exception — see "Amount has a linked Currency field."
  Reclassifying a document to a type where a field isn't configured never
  discards the value already saved — it's just not shown until you either
  add the field back for that type or reclassify again. The detail view's
  header reflects this too: Payment and Amount only appear there when a
  document actually has a value for them, rather than always showing an
  empty placeholder.
- **Any custom field can become a table column, a filter, and
  offer autocomplete** — two checkboxes next to each field in Field
  Settings' Fields list (People keeps its own built-in column instead).
  **Column** adds a sortable table column (click its header
  to sort, numerically for Number-type fields) and, for Text/Checkbox/
  Person fields, a toolbar filter dropdown built from the real distinct values
  already in your library — Number/Date fields get the column without a
  filter dropdown, the same way the built-in Date and Amount columns
  already work, since a dropdown listing every distinct number or date
  isn't useful. A person-type field like Author shows its names as pills,
  and its filter finds every document that includes the chosen name.
  **Autocomplete** (Text fields only) offers previously-used
  values while typing — the same underlying mechanism Payment method
  itself now uses. Both start off for a newly created field, so a fresh
  custom field doesn't clutter the table or toolbar until you decide it's
  worth surfacing there.
- **Any field can carry a short description** — Field Settings' "Field
  Descriptions" section lists every field, built-in (Category, Subcategory,
  Document Type, Date, Tags) and custom alike, each with its own optional
  text. Useful for a field whose name alone doesn't say enough — e.g.
  clarifying that "Organization" can hold a person's name too, not just a
  company's. Once set, it shows as a small hint line under the field's
  label in both the capture and edit forms; a field with nothing set shows
  no hint at all. Document Type is the one field that already had its own
  built-in hint ("Not in the list? Type a new one — it'll be created.") —
  adding a description there shows both, stacked, rather than replacing
  the original.
- **Add a custom field right from the capture/edit forms** — a
  "+ Add a custom field" toggle below the custom fields, hidden until you've
  entered a document type (a field always has to attach to *some* type).
  Pick a name and a type (Text/Number/Date/Checkbox/Person — no Currency
  option; for a monetary value use the built-in Amount field instead, which the
  form reminds you of), and it's created and immediately shown on the
  document you're filling out — no trip to Field Settings required, and no
  document type needed there in advance either, which matters for a
  library that's never had a custom field at all (nothing pre-migrated
  from Mariner, and nothing created yet). Adding a field this way never
  disturbs anything already typed into the document's *other* fields — a
  real risk that was deliberately designed around, not just tested for; a
  naive implementation that simply re-rendered the whole custom-fields area
  would have silently discarded whatever was already filled in. A name
  that's already in use is rejected rather than silently attached to the
  current type or duplicated — use Field Settings (which already lists
  every existing field) for that instead.
- **Amount has a linked Currency field** — both are ordinary custom fields
  under the hood now (their capture/edit form inputs are two normal,
  independently-positioned fields, each with its own clear button). Amount
  alone keeps one deliberate exception from the fully generic system above:
  it never gets Column/Autocomplete checkboxes in Field Settings, and its
  *table column and detail-view line* always stay combined with Currency
  into one "123.45 EUR" display (amount, then currency, consistently)
  rather than becoming its own column — sorting that combined Amount column
  sorts by the raw number only, and there's no currency conversion, since
  this is a personal document archive, not an accounting tool. **Currency
  itself is a completely ordinary custom field, same as Payment method** —
  it gets its own optional table column, toolbar filter dropdown (listing
  every distinct currency actually used in your library, plus "— Not set
  —"), and autocomplete, toggleable via Field Settings' Column/Autocomplete
  checkboxes exactly like any other text field, entirely independent of the
  combined Amount/Currency display above (that display keeps working
  unchanged whether or not Currency's own column happens to be toggled on).
  Currency's autocomplete draws from currencies already used in the
  library rather than a fixed dropdown, since real documents mix symbols
  like "€"/"$" and codes like "EUR"/"USD", and free text makes it
  impossible to know whether a given value is meant as a prefix symbol or a
  suffix code. A **default currency**, set once in Field Settings, is
  optional and unset by default — when configured, it pre-fills new
  captures' Currency field the same way the Date field pre-fills to today:
  visually flagged as a guess (amber, with a "double-check this" hint)
  until you actually touch the field. It's a per-library setting, not a
  hardcoded assumption, since Dossiary is a general-purpose,
  single-file, downloadable tool — a fixed default would just be silently
  wrong for anyone whose library isn't in that one currency. Editing guesses
  too, but only for a document that already has a real amount and no
  currency saved — e.g. one captured before a default currency was ever
  set — so that gap can actually be closed rather than requiring the
  Currency to be retyped from scratch. Any other blank Currency in Edit
  (no amount, or an amount of zero) is left alone: that's the document's
  real, saved state, not something to guess at.
- **Editing never hides data behind a configuration change** — if a
  document has a value in a field that isn't (or is no longer) configured
  to display for its current type — reclassified, or the field got
  removed from that type's setup in Field Settings — the Edit dialog
  still shows it, appended after the normally-configured fields and
  visually marked ("Not shown for this document type"), so you always
  have the chance to review, fix, or clear it. It just won't appear again
  once cleared, or once you change the document's type to something that
  doesn't include it and don't touch it.
- **Seven interface languages** — the whole UI (not just OCR — see
  "Capture" above) is available in English, German, Spanish, French,
  Chinese (Simplified), Chinese (Traditional), and Armenian (Հայերեն), picked from the
  language menu in the footer; it starts by matching your browser's own
  language and remembers whichever you pick from then on.

## Getting started

1. Open `dossiary.html` directly in **Chrome or Edge** (double-click
   it, or drag it into a browser window — don't use an embedded preview
   pane; folder write access requires a real top-level page).
2. Click **"Open or create a library…"** and choose a folder. If it already has a
   `library.sqlite` (e.g. from a migration — see below), it opens straight
   into your existing documents. Otherwise you're offered to create a new
   library there: give it a name and Dossiary creates a `<name>.dossiary`
   folder inside the chosen one (the same naming migrated libraries use),
   or click **Use this folder as the library** to set up the chosen folder
   itself. The `.dossiary` ending is only a naming convention — a browser
   app can't register a file type, so it stays an ordinary folder, and any
   folder with a `library.sqlite` opens either way. **Copy the setup of**
   can start the new library with another library's custom fields,
   document types and their field order, field descriptions, Smart
   Collections and settings (handy for one library per year) — picked
   from your recent libraries or any library folder, which is only read.
   Documents, tags, people, manual collections and the last-backup date
   are never copied.
3. Click **"＋ Add document"** to capture something new.

### Installing it as an app (currently unavailable)

Chrome and Edge both have a feature that turns a page you have open into
something that looks and launches like a native app — its own icon and
window, no tabs or address bar. This used to work for a file opened
directly from disk, but current versions of both browsers restrict it to
pages served from a real `http://`/`https://` origin — opening
`dossiary.html` directly (`file://...`) greys out both **Create
Shortcut…** (Chrome) and **Install this site as an app** (Edge), confirmed
in both browsers. This is a browser platform restriction on the `file://`
protocol itself, not a bug in this app or something a manifest could fix.

Opening the file directly in a regular browser tab works exactly the same
either way — this was always just a cosmetic convenience, never required.
If you want the "own window" look badly enough to work around it, the only
real option is serving the file over `http://` instead of opening it
directly (e.g. `python3 -m http.server` from the library's folder, then
opening `http://localhost:8000/dossiary.html`) — but that reintroduces
exactly the "needs a server" step this project exists to avoid, so it's
not something recommended here by default.

### Coming from another tool?

If you're migrating from the discontinued Mariner Paperless app, see
[MIGRATION.md](MIGRATION.md) for the conversion tools and steps.

### scan_watch.py (watched-folder helper)

A small standalone Python script (stdlib only — no `pip install` needed) that
watches a folder your scan software saves finished scans into (e.g. ScanSnap
Home's own "save to folder" destination) and moves each stabilized file into
a Dossiary library's `inbox/` folder, for the in-app Inbox feature
described above to pick up:

```
python3 scan_watch.py --drop-folder ~/Scans --library ~/Documents/MyLibrary
```

It runs continuously by default (checking every `--poll-interval` seconds,
default 2), or once with `--once`. A file is only moved once it hasn't been
modified for `--settle-seconds` (default 2), so a scan still being written
isn't grabbed mid-write.

This is deliberately filesystem-only — it never touches `library.sqlite`
itself, doesn't assign document IDs, and doesn't set any metadata. Dossiary
is the library's sole writer to `library.sqlite` (it loads the whole
database into memory in the browser tab and only writes it back out on an
explicit save), so a second process inserting rows directly could silently
lose work to whichever side saved last. Keeping this script to "just move
the file" sidesteps that risk entirely, and means nothing is ever added to
your archive without an explicit click inside the app itself, in keeping
with Dossiary's own "no silent writes" design (documents are only
ever written from something you clicked, not from data arriving on disk on
its own).

## Database schema

```mermaid
erDiagram
  documents }o--o{ tags : "tagged (document_tags)"
  documents }o--o{ people : "involves (document_people, vestigial)"
  documents }o--o{ fields : "custom field values (document_field_values)"
  documents }o--o{ fields : "person-field values (document_field_people)"
  documents }o--o{ people : "person-field values (document_field_people)"
  fields ||--o{ document_type_fields : "field_name matches fields.name (by name, not FK)"

  documents {
    int id PK
    string title
    string category
    string subcategory
    string document_type
    string payment_method
    float amount
    string currency
    string date
    string import_date
    string notes
    string ocr_text
    string ocr_language
    string file_path
    string original_file_path
    string created_at
    string source
    int source_legacy_id
    string thumbnail_path
    int archived
    int needs_review
    int deleted
    int searchable_pdf_built
  }
  tags {
    int id PK
    string name
  }
  people {
    int id PK
    string name
  }
  fields {
    int id PK
    string name
    string type
    int show_as_column
    int autocomplete
  }
  document_type_fields {
    string document_type
    string field_name
    int position
  }
```

`document_type_fields.document_type` and `documents.document_type` match by
plain-text name, not a SQLite foreign key — like `category`/`subcategory`/
`payment_method` on `documents` itself, this schema stores resolved names
directly as `TEXT` rather than keeping separate lookup tables, so there's
nothing left to declare a real foreign key against. `document_field_people`
is genuinely a three-way relationship (document × field × person), shown
above as two separate binary lines for legibility rather than as its own
box. `document_people` is vestigial — see below. `settings` isn't shown
here since it's a plain key-value table with no relationships to anything
else; see its own description below.

The diagram above is a relational overview; the full column-by-column
listing (types, defaults, and the reasoning behind vestigial/nullable
columns) follows:

```
documents
    id                  INTEGER PRIMARY KEY
    title               TEXT
    category            TEXT
    subcategory         TEXT     -- independent of category, NOT a child of it (see note below)
    document_type       TEXT
    payment_method      TEXT     -- VESTIGIAL -- see "fields"/"document_field_values"
    amount              REAL     -- below. Neither read nor written anymore; kept
    currency            TEXT     -- (never dropped) so old bytes aren't destroyed.
    date                TEXT     -- ISO 8601, the document's own date (e.g. invoice date)
    import_date         TEXT     -- ISO 8601, when the document was scanned/captured/imported
                                  -- (for migrated documents, this comes from Mariner's own
                                  -- import date; for captured documents, it equals created_at)
    notes               TEXT
    ocr_text            TEXT
    ocr_language        TEXT     -- 'deu' / 'eng' / 'eng+deu' / NULL
    file_path           TEXT     -- relative to library root, e.g. "files/3_invoice.pdf"
    original_file_path  TEXT     -- relative to library root; now set for every new
                                  -- document (Inbox or capture), not just searchable PDFs.
                                  -- Since 1.76.0 "files/<sha256>/<name>": the folder is named
                                  -- by the original's own SHA-256 (= file_hash), so originals
                                  -- never change (Dossiary Sync 0.35.0 refuses any change;
                                  -- `hub migrate-originals` moves older "files/<id>_<name>/")
    searchable_pdf_built INTEGER -- 0/1, default 0; whether Dossiary's own OCR+jsPDF
                                  -- pipeline built the file currently at file_path --
                                  -- original_file_path's presence alone no longer means this
    created_at          TEXT     -- ISO 8601, when the record was created
    source              TEXT     -- 'migrated', 'captured', or 'scan-inbox'
    source_legacy_id    INTEGER  -- traceability only, for migrated documents
    thumbnail_path      TEXT     -- relative to library root, nullable
    archived            INTEGER  -- 0/1, default 0; reversible "no longer needed" flag,
                                  -- hidden from the default view -- see Features above
    needs_review        INTEGER  -- 0/1, default 0; "not yet reviewed" flag, shown in the
                                  -- review queue instead of the main table -- see Features above
    deleted             INTEGER  -- 0/1, default 0; soft-delete flag, reachable only from the
                                  -- Waste bin -- see Features above. No file/thumbnail/sidecar
                                  -- is ever touched, and there's no "empty bin" purge feature.

tags
    id    INTEGER PRIMARY KEY
    name  TEXT UNIQUE

document_tags
    document_id  INTEGER
    tag_id       INTEGER
    PRIMARY KEY (document_id, tag_id)

people
    id    INTEGER PRIMARY KEY
    name  TEXT UNIQUE

document_people
    document_id  INTEGER      -- VESTIGIAL -- see "fields"/"document_field_people" below.
    person_id    INTEGER      -- Neither read nor written anymore; kept (never dropped)
    PRIMARY KEY (document_id, person_id)   -- so old bytes aren't destroyed.

settings
    key    TEXT PRIMARY KEY
    value  TEXT

fields
    id                INTEGER PRIMARY KEY
    name              TEXT UNIQUE
    type              TEXT      -- 'text', 'number', 'date', 'checkbox', 'person', or 'reminder'
    show_as_column    INTEGER   -- 0/1; adds a sortable table column (ticking it also switches it on in visible_columns), and (text/
                                  -- checkbox types only) a toolbar filter dropdown.
                                  -- Not offered for 'person'-type fields (see below).
    autocomplete      INTEGER   -- 0/1; text-type fields only -- offers previously-
                                  -- used values while typing

document_field_values
    document_id  INTEGER
    field_id     INTEGER
    value        TEXT     -- always stored as text; interpreted per fields.type when read.
    PRIMARY KEY (document_id, field_id)   -- Not used for 'person'-type fields -- see below.

document_field_people
    document_id  INTEGER
    field_id     INTEGER  -- a `fields` row of type 'person' -- People, Author, Collaborator, ...
    person_id    INTEGER
    PRIMARY KEY (document_id, field_id, person_id)

document_type_fields
    document_type  TEXT
    field_name     TEXT      -- a name from `fields` -- includes 'People' itself now, not
                              -- just custom fields (see below)
    position       INTEGER   -- display order within this document type
    PRIMARY KEY (document_type, field_name)
```

`settings` is a small key-value table for app preferences that should
travel with the library rather than live in browser storage — currently
`visible_columns` (a JSON array of which table columns and their
matching filters are shown), `default_document_type` (pre-fills the Add
Document form's Document Type field), and `default_currency` (pre-fills
new captures' Currency field as a dismissible guess — see Features above;
unset by default, since this is a general-purpose tool with no currency
that's correct to assume for everyone).

**Custom fields are fully generic** (`fields` + `document_field_values` for
single-valued types, `fields` + `document_field_people` for `person`-type
fields) — Organization, Year, Date From, Paid, Payment method, Amount,
Currency, People, Author, Collaborator, whatever your library actually
uses. Each field has a type (`text`/`number`/`date`/`checkbox`/`person`/
`reminder`) that determines how it's rendered and how its value gets interpreted,
plus the `show_as_column`/`autocomplete` capability flags described above
(People itself keeps its own fixed column and filter instead; other
`person`-type fields get Column, never Autocomplete). Populated by `migrate_to_new_library.py` from Mariner's own
field definitions and real values for migrated libraries, and by two
one-time, idempotent migrations run on every library open:
`migrateSentinelFieldsToGeneric()` for Payment method/Amount/Currency,
and `migratePeopleToGenericField()` for People itself — both promote what
used to be a hardcoded special case (dedicated `documents` columns for
the former, the singleton `document_people` table for the latter) into
ordinary `fields` rows, copying across any value already saved under the
old shape. New fields, including new `person`-type fields, can also be
created directly from the capture/edit forms (a "+ Add a custom field"
toggle) — see Features above.

`document_type_fields` drives the capture/edit forms' dynamic field
behavior (see "Dynamic fields per document type" above): for a document
type present in this table, only the listed fields — People included,
since it's an ordinary field name here now, not a special case — show,
in the given order. A type absent from this table shows **none** of its
custom fields at all, matching Mariner's own behavior (fields must be
explicitly assigned to a type before they display). Populated by
`migrate_to_new_library.py`, which decodes Mariner's own per-type
display-field configuration; its `'People'` rows needed no migration of
their own when People was promoted to a real field, since the column
already stored that literal string and keeps matching unchanged.

Any `person`-type field (People, Author, Collaborator, ...) works like
tags: a document can relate to more than one person through it (a joint
bill, co-authors, a shared appointment, etc.), so it's a many-to-many
relationship (`document_field_people`, keyed by which field as well as
which document), not a single string value — and every person-type field
shares the same underlying `people` table, so a name typed into Author
autocompletes and searches the same as one typed into People. For
migrated documents, People specifically is backfilled from Mariner's
"Person" custom field — which sometimes held multiple names joined with
"&" (e.g. "Arne & Jana") — split into individual people so that filtering
by one name finds every document they're part of, not just ones where
they're the *only* name. That "&"-splitting only ever happened once,
historically, in `migrate_to_new_library.py`'s own migration step; within
the app itself, every person-type field has only ever used comma-separated
input.

`subcategory` is despite its name **not** nested under `category` — that's
how Mariner's own schema worked (no foreign key between the two tables),
and it holds in the data too: the same subcategory name shows up under
different categories on different documents (e.g. "Dentist" appears under
both "Medical" and "Health"). It's carried over as-is: a second, independent
classification field.

Unlike People, **most custom fields are plain values, not split on "&".**
Person is genuinely multi-valued in practice ("Arne & Jana" means two
people); most other fields aren't — a real "Organization" value can
legitimately contain "&" as part of one name (e.g. "Dres. Ernestus & Cop,
Sandhausen", a German medical practice partnership; "Stadtwerke Walldorf
GmbH & Co. KG"), and splitting on it would corrupt the name rather than
separate genuinely distinct values.

## Limitations

- **No real Spotlight/Core Spotlight integration.** A browser-based app has
  no access to `CSSearchableIndex` or the ability to register a Spotlight
  importer — both require native code installed at the system level. The
  `.txt` sidecar files get *incidental* Spotlight benefit (since Spotlight
  indexes any plain text file's content), but this is a workaround, not a
  true integration, and it doesn't cover PDFs without a text layer.
- **No direct scanner integration.** A browser has no API to drive scanner
  hardware or launch a native app like Image Capture or Windows Scan — the
  capture form's "Need to scan a paper document first?" toggle only offers
  instructions (tailored to your OS — Image Capture/Preview on macOS,
  Windows Scan on Windows, a generic pointer elsewhere) for scanning outside
  the app and then picking the resulting file with the normal file picker;
  it can't trigger a scan itself, on its own. For a more
  automated "scan → shows up ready to review" workflow, see the Inbox
  feature and [`scan_watch.py`](#scan_watchpy-watched-folder-helper) above
  — that still requires an explicit in-app click to actually add each file
  as a document, by design.

  The toolbar's "📷 Scan" button (see Features above) is
  the one way Dossiary *does* trigger a real scan -- but only by talking to
  a separate helper app on the same computer, not by gaining any
  scanner-hardware access itself; the underlying platform limitation above
  is still real and unchanged. See the Scanning feature above for the two
  supported helpers, discovery and one-time pairing.
- **Reconnecting a recent library still needs one click.** Browsers won't
  let a page silently regain filesystem access after a reload — even with
  a library remembered in the Recent libraries list (see Features above),
  reopening it takes one explicit click to re-confirm permission. This is
  a browser security requirement, not something Dossiary can skip.
- **Searchable PDFs from a PDF upload are rasterized.** A scanned PDF
  with no real text gets rebuilt as page images plus an invisible text
  layer, so the rebuilt copy is image-only; the untouched original is kept
  alongside it. A PDF that already contains real text is left as-is and
  not OCR'd at capture. Other image formats (WEBP, GIF, TIFF) are OCR'd
  for extracted text but not turned into a searchable PDF, since jsPDF's
  image embedding is only used here with JPEG/PNG.
- **Searchable PDF text positioning is best-effort.** Word bounding boxes
  come directly from Tesseract; horizontal stretching to exactly match each
  word's width isn't attempted (only position and approximate font size
  are), so the invisible text layer may not align pixel-for-pixel with the
  visible word underneath on close inspection — it should still select and
  search correctly.
- **Preview generation only covers images and PDFs.** Other file types
  (if you ever capture something else) won't get a preview — "Generate
  preview" will just report it can't handle that format.
- **Field Settings itself still doesn't create new custom fields.** The
  "⚙ Manage fields" dialog only lets you toggle, reorder, and rename
  *existing* fields (and Library check deletes unused ones). Creating a
  brand-new field from scratch is done from the capture/edit forms
  instead — see "Add a custom field
  right from the capture/edit forms" above.
- **No push notifications or background reminder checking.** Reminders are
  checked only when a library opens, or when you click "Check reminders" —
  a static, single-page app with no server has no way to run code, or wake
  a browser tab, while it isn't open. This is the same "no silent,
  automatic work" principle behind Inbox's own "Check inbox" button above,
  applied to a read-only check instead of a write.
- **Requires Chrome or Edge.** Safari and Firefox don't support the write
  side of the File System Access API as of writing.
- **Needs network on first use**, to fetch the sql.js, Tesseract.js, jsPDF,
  pdf.js, pdf-lib and rtf.js WebAssembly/JS bundles from their CDNs. Your
  documents never leave your machine. After first use, the browser caches the
  code libraries listed above, except Tesseract.js. Dossiary libraries, previews
  of new PDF and RTF files, and page tools can then work offline, provided the
  cached resources remain available. OCR (Tesseract.js), including the creation
  of searchable PDFs, requires either a network connection or the necessary
  resources in the browser's cache each time it is used.

## License

MIT — see [LICENSE](LICENSE).

## Development

There's a real, runnable Playwright regression suite in `tests/` (99
scripts, no real user data — every test seeds its own synthetic library
state). Each is standalone: `cd tests && python3 test_<name>.py`. See
`CLAUDE.md`'s "How this was tested" section for what's covered and how
the stubbing approach works, if you're making changes and want to verify
them the same way. See [CONTRIBUTING.md](CONTRIBUTING.md) for more.

## Third-party libraries

Dossiary itself has no dependencies to install — everything below is
loaded from a CDN at runtime, only when a feature that needs it is actually
used (OCR, generating a searchable PDF, rendering a PDF page for a
preview/OCR, or reading an RTF for a preview). None of it ever touches your documents
except locally, in your own browser.

| Library | Used for | License |
|---|---|---|
| [sql.js](https://github.com/sql-js/sql.js) | Reading/writing `library.sqlite` (SQLite compiled to WebAssembly) | MIT |
| [Tesseract.js](https://github.com/naptha/tesseract.js) | OCR text extraction | Apache-2.0 |
| [jsPDF](https://github.com/parallax/jsPDF) | Building the searchable PDF layer for captured images | MIT |
| [pdf.js](https://github.com/mozilla/pdf.js) | Rendering a PDF's first page (for previews and OCR) | Apache-2.0 |
| [rtf.js](https://github.com/tbluemel/rtf.js) | Reading RTF documents to make previews (first page) | MIT |
| [pdf-lib](https://github.com/Hopding/pdf-lib) | Editing pages: rotating, reordering, splitting and combining PDFs | MIT |

Same in-app, via the "Libraries" link in the footer.
