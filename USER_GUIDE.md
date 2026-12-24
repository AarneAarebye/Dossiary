# Dossiary User Guide

*New to Dossiary? Start here. Looking for the technical details — the
database schema, migration internals, testing setup? See
[README.md](README.md) instead. This guide is deliberately non-technical.*

*[Diese Anleitung auf Deutsch](USER_GUIDE.de.md) · [Esta guía en español](USER_GUIDE.es.md) · [Ce guide en français](USER_GUIDE.fr.md) · [简体中文版](USER_GUIDE.zh-Hans.md) · [繁體中文版](USER_GUIDE.zh-Hant.md) · [Այս ուղեցույցը հայերեն](USER_GUIDE.hy.md)*

## What is Dossiary?

Dossiary is a private, personal document archive. You scan or photograph
your paper documents — invoices, letters, receipts, contracts, whatever
you'd otherwise stuff in a drawer — and Dossiary keeps them organized,
searchable, and readable, forever.

A few things make it different from a typical "document management app":

- **It's just a file.** One `dossiary.html` file, downloaded once. No
  installation, no account, no subscription.
- **When you use a local library, your documents stay on your
  computer.** Dossiary runs in your browser and reads and writes data
  directly in a folder you choose on your own disk. Nothing is uploaded.
  To use a library on other devices too, you can set up Dossiary Sync
  separately.
- **You keep the data even if you stop using the app.** Your library is
  a plain folder of files (a small database file plus your original
  documents) that you can open, copy, or back up like any other folder.

If that sounds appealing, the rest of this guide walks through actually
using it.

## Getting started

1. **Download `dossiary.html`** from the
   [GitHub repository](https://github.com/AarneAarebye/Dossiary) and open
   it in Chrome or Edge (it needs one of those two browsers — Safari and
   Firefox don't support the underlying technology it relies on to read
   and write files on your disk).
2. You'll see a "No library open" screen. This is normal — it's the very
   first thing you see before you've picked a folder for your archive.

   ![The "No library open" starting screen](docs/user-guide/en/01-no-library.png)

3. Click **Open or create a library…** and choose where your library should
   live — your Documents folder, for example. Your browser will ask for
   permission to read and write to that folder; allow it, since that's how
   Dossiary saves your documents.
4. Since there's no library there yet, Dossiary offers to create one:

   ![Dossiary offering to create a new library in the chosen folder](docs/user-guide/en/02-empty-folder.png)

   Type a name (or keep "My Documents") and click **Create library in
   this folder**. Dossiary creates a folder named after it, ending in
   `.dossiary` — `My Documents.dossiary` — and puts a small database file
   and a couple of folders inside. That's the entire footprint; nothing
   else touches your disk. (If you already made an empty folder for the
   library yourself, pick that one and click **Use this folder as the
   library** instead.)
5. You now have an empty, ready-to-use library:

   ![A freshly created, empty library, ready for its first document](docs/user-guide/en/03-library-ready.png)

The next time you want to use Dossiary, just open `dossiary.html` again —
it remembers this library and offers to reopen it with one click.

## Adding your first document

Click **+ Add document**. This opens the capture form:

![The blank "Add document" capture form](docs/user-guide/en/04-capture-blank.png)

1. Click the dashed box at the top and choose a file — a photo or scan of
   your document (JPEG/PNG), or a PDF. (If you haven't scanned it yet, the
   "Need to scan a paper document first?" link gives quick pointers for
   your operating system's built-in scanning tools.)
2. Once a file is chosen, click **Make searchable**. This reads the text out of
   the image so it becomes searchable later — Dossiary recognizes both
   English and German by default (other languages are selectable too).
   Give it a few seconds; the extracted text appears in the box below,
   editable if OCR got anything wrong:

   ![OCR finished running, with recognized text filled in](docs/user-guide/en/05-capture-ocr.png)

3. Fill in the rest: pick or type a **Document Type** (Invoice, Letter,
   Receipt — whatever makes sense; new types are created just by typing
   them), a **Title**, the document's actual **Date**, a **Category**,
   and any **Tags** you want to filter by later. None of this is
   mandatory beyond a Document Type — fill in only what's useful to you.

   ![The capture form filled out and ready to save](docs/user-guide/en/06-capture-filled.png)

4. Click **Save document**. That's it — your document is now in your
   library, permanently, alongside its extracted text.

Repeat this for as many documents as you like. Dossiary shows your
documents as preview tiles:

![The documents as preview tiles after a few captures](docs/user-guide/en/07-table.png)

The **☰ List / ▦ Grid** switch next to "Showing N of M documents" changes
to a table, with one row per document, and back; the slider next to it
sets the tile size. **▤ Calendar**, on the same switch, shows a month at
a time with each document on its date.

## Finding it again

The whole point of doing this is being able to find something again in
seconds, months or years later. Above your documents:

- **Search** looks across titles, categories, notes, tags, file names,
  and the OCR'd text — so even if you don't remember what you called
  something, typing a word you know was *on* the document will usually
  find it.
- **Filters** (category, type, person) narrow the list to just what
  matches.
- In the table, click any **column header** to sort by it; the tiles
  follow the same order.

![Search results filtered down to one matching document](docs/user-guide/en/08-search.png)

## The everyday paper pile

Capturing one document at a time through the form works, but most people
don't get their paperwork one piece at a time — it arrives as a stack, or
comes off a scanner in a batch. Dossiary has a lighter-weight path for
that: the **Inbox**.

Every library has an `inbox` folder sitting right next to your library
file. Drop scanned files into it — by dragging them there yourself, from
your scanner's own "save to folder" feature, or (for a fully automated
version) using the included `scan_watch.py` helper script described in
the technical README — and then click **Check inbox** in Dossiary.

Every file waiting there gets added immediately, with just a
filename-based title and nothing else filled in, and lands in a review
queue rather than your main document list:

![The Inbox review queue with a newly added, unreviewed scan](docs/user-guide/en/09-inbox.png)

Click into one to fill in the details you care about (category, type,
tags, date) at your own pace, then mark it **Done** — or **Archive** it,
or **Delete** it if it turns out to be nothing worth keeping. Nothing is
ever silently discarded; every one of these actions can be undone from
the document's own detail view.

![A document's detail view, mid-review, showing its available actions](docs/user-guide/en/10-review-detail.png)

This is the practical answer to "how do I get my whole paper archive in":
scan everything into the Inbox in batches, then work through the review
queue whenever you have a few spare minutes, instead of having to
carefully fill in a form for every single sheet of paper the moment you
scan it.

## Scanning straight into Dossiary

If you have a scanner, Dossiary can scan into the Inbox for you. It needs a
small helper app on your computer: [dossiary-scan-helper](https://github.com/AarneAarebye/dossiary-scan-helper)
for most scanners, or [scanix500](https://github.com/AarneAarebye/iX500) for
a ScanSnap iX500.

1. Start the helper.
2. Click **📷 Scan**. The first time, the dialog asks for a pairing code:
   choose **Pair a Browser…** in the helper's menu and type the 6-digit
   code it shows.
3. Pick your scanner and settings, then click **Scan**. The pages arrive in
   the Inbox, ready to review.

Dossiary remembers your scanner and settings for next time. With a scanner
that can split a stack on blank sheets, tick **Split the stack at blank
sheets** in the dialog to turn one stack into several documents: just put a
blank sheet between them (Scan Multi).

To scan a photo, choose **JPEG** or **PNG** under **Format** (the document
feeder only scans PDFs) and the size of the print under **Paper size**, for
example 10 × 15 cm. Resolutions that would give an enormous image aren't
offered for the standard sizes.

## Your iPhone or iPad

The Dossiary app on iPhone and iPad shows your libraries away from your
desk. It gets them from [Dossiary Sync](https://github.com/AarneAarebye/dossiary-sync),
a small separate app on your Mac that you install and share each library
with once (see its own instructions).

Dossiary in the browser only connects to Dossiary Sync, so that a synced
library stays safe while you edit it here:

1. Choose **🛠 Tools → 🔗 Dossiary Sync…**.
2. The first time, click **Connect**: Dossiary Sync shows a code in a
   notification on your Mac. Type it into the dialog.

Saving on the Mac writes straight to the library on disk. Changes made on the
phone are applied at once, even while Dossiary is open on the Mac. If a save
on the Mac collides with a change from the phone, the phone's change wins and
the Mac's version is kept aside in the library's `.kept-aside` folder. If you
have connected Dossiary to Dossiary Sync (above), Dossiary Sync sorts
this out and Dossiary only shows a message in its status line saying that the
Mac's changes from that day couldn't be combined and are kept safe. If you
haven't, Dossiary shows a notice that names the folder.

When a save on the Mac and a change from another device meet, a current
Dossiary Sync combines the two. If both changed the same detail of a
document, the value from the Mac is used, and a notice above the documents
says so. **Show** lists what was replaced: **Restore** brings the other value
back, **Dismiss** only removes the entry. Entries disappear after 30 days.

## A quick tour of everything else

Once you're comfortable with the basics above, there's more worth
knowing about — each is genuinely useful, but none of it is necessary to
get started, so this section is intentionally brief.

- **Reports** — totals grouped by category, type, or person, with a date
  range filter and a pie chart of where the money went. Useful for tax
  season or expense reimbursement. Click a row or a slice to see the
  documents behind it.

  ![The Reports view, showing document counts and totals per category](docs/user-guide/en/11-reports.png)

- **Splitting a receipt** — one receipt can cover several categories (a
  supermarket bill with groceries and household items). Below the fields
  of the add or edit form, click **+ Split across categories** and add a
  line per category with its amount, plus an optional note. Whatever you
  don't split stays with the document's own category. Reports by category
  then count each part where it belongs, and filtering by a category also
  finds documents that are partly in it.

- **A tidier toolbar** — don't use some of the toolbar's buttons (no
  scanner, say)? **🛠 Tools → 👁 Toolbar buttons…** hides them for this
  library; ticking them again brings them back.

- **Sharing** — **Share…** in a document's panel (or under More ▾ for
  several selected documents) sends the files with Mail, Messages, AirDrop
  or any other app your system offers.

- **Collections** — save a group of documents together, either by hand
  (select and add, or drag documents onto the collection's name in the
  sidebar) or as a "Smart Collection" that automatically
  keeps matching your current search/filter as new documents arrive.
  Folders (in Tools → Manage collections) keep a long list tidy.

  ![The Manage Collections dialog](docs/user-guide/en/12-collections.png)

- **Archive** — a "no longer need to see this in my everyday list, but
  don't delete it" flag, separate from the Waste bin.
- **Waste bin** — deleting a document doesn't destroy anything on disk;
  it moves to the Waste bin, fully restorable, forever (there's no
  "empty bin" button — this app never permanently destroys your data).
- **Library check** — go to **🛠 Tools → 🔍 Library check** and look under
  "Unreferenced files" for files in the library's files folder that no
  document uses. The check skips files changed within the last hour. **Open**
  displays PDFs, images, and text files in the browser and downloads other
  file types. **Add to library** creates a new document from the file. This
  action isn't available for .txt files because they're usually search files
  left behind by removed documents. To add a .txt file anyway, drop it onto
  the page. **Remove** takes one file out of the files folder; **Remove all**
  takes out all listed files. These actions move files to the library's
  hidden .removed folder rather than deleting them. The app never empties
  that folder automatically. In a synced library, removing files also removes
  them from the hub and your other devices.
- **Custom fields** — beyond the built-in fields, you can add your own
  (Author, Paid, Reimbursable, whatever your documents need) right from
  the capture or edit form, per document type.
- **Reminders** — give a custom field the "Reminder" type (Renewal Date,
  Warranty End, whatever needs a follow-up), and Dossiary lets you know
  when it's due — either automatically when you open the library, or on
  demand via the toolbar's "🔔 Check reminders" button, with a snooze if
  you're not ready to deal with it yet. For a quick one-off without
  setting up a field at all, right-click any document and choose "Add
  reminder." Nothing runs in the background — Dossiary only ever checks
  when you actually open it or click the button.

- **One library per year** — when you create a new library, "Copy the
  setup of" can start it with another library's custom fields, document
  types, field descriptions, Smart Collections and settings. Its documents
  stay where they are.

## Where to go next

- Curious how Dossiary actually stores your data, or want the full list
  of features and their edge cases? See the technical
  [README](README.md).
- Migrating from an old Mariner Paperless library? See
  [MIGRATION.md](MIGRATION.md) — that's a one-time conversion step, not
  something this guide covers.
