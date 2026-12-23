import os as _os
_os.chdir(_os.path.dirname(_os.path.abspath(__file__)))  # so relative paths (dossiary.html, stub_studio2.js, fake_folder/...) work regardless of the CWD this test is invoked from

import os as _os2
APP_PATH = _os2.path.abspath(_os2.path.join('..', 'dossiary.html'))  # tests/ sits alongside dossiary.html at the repo root

import asyncio, json
from playwright.async_api import async_playwright

# Doc 1/2: both in All Documents, different categories -- lets us prove a category
#          filter narrows within a view rather than just within the whole library.
# Doc 3: flagged for review (Inbox view), title contains "Invoice" like doc 1 --
#        lets us prove search composes with the Inbox view's own document set.
# Doc 4: deleted (Waste bin view), title contains "Invoice" too -- same idea for
#        Waste bin.
SEED = {
    "documents": [
        {
            "id": 1, "title": "Old Invoice", "category": "Finance", "document_type": "Invoice",
            "date": "2026-01-01T00:00:00+00:00", "notes": None, "ocr_text": None, "ocr_language": None,
            "file_path": "files/1_a.pdf", "original_file_path": None,
            "created_at": "2026-01-01T00:00:00+00:00", "source": "captured", "source_legacy_id": None,
            "archived": 0, "needs_review": 0, "deleted": 0,
        },
        {
            "id": 2, "title": "Grocery Receipt", "category": "Personal", "document_type": "Receipt",
            "date": "2026-01-02T00:00:00+00:00", "notes": None, "ocr_text": None, "ocr_language": None,
            "file_path": "files/2_b.pdf", "original_file_path": None,
            "created_at": "2026-01-02T00:00:00+00:00", "source": "captured", "source_legacy_id": None,
            "archived": 0, "needs_review": 0, "deleted": 0,
        },
        {
            "id": 3, "title": "Pending Invoice", "category": None, "document_type": None,
            "date": None, "notes": None, "ocr_text": None, "ocr_language": None,
            "file_path": "files/3_c.pdf", "original_file_path": None,
            "created_at": "2026-01-03T00:00:00+00:00", "source": "scan-inbox", "source_legacy_id": None,
            "archived": 0, "needs_review": 1, "deleted": 0,
        },
        {
            "id": 4, "title": "Old Invoice Copy", "category": "Finance", "document_type": "Invoice",
            "date": "2026-01-04T00:00:00+00:00", "notes": None, "ocr_text": None, "ocr_language": None,
            "file_path": "files/4_d.pdf", "original_file_path": None,
            "created_at": "2026-01-04T00:00:00+00:00", "source": "captured", "source_legacy_id": None,
            "archived": 0, "needs_review": 0, "deleted": 1,
        },
    ],
    "tags": [], "document_tags": [],
}

async def read_settings(page):
    return await page.evaluate("""
        (async () => {
            const fh = await window.__TEST_ROOT.getFileHandle('library.sqlite');
            const f = await fh.getFile();
            return JSON.parse(await f.text()).settings;
        })()
    """)

async def main():
    async with async_playwright() as p:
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
        stub_js = open('stub_studio2.js').read()
        await page.add_init_script(stub_js)
        await page.goto(f"file://{APP_PATH}")
        await page.wait_for_timeout(200)
        await page.evaluate(f"window.__TEST_ROOT = window.__makeSeededRoot({json.dumps(SEED)});")
        await page.click("#open-btn")
        await page.wait_for_timeout(300)

        # === Scenario 1: the old review-queue/waste-bin UI is genuinely gone ===
        waste_bin_btn_count = await page.locator('#waste-bin-btn').count()
        review_queue_count = await page.locator('#review-queue').count()
        print("#waste-bin-btn no longer exists:", waste_bin_btn_count == 0)
        print("#review-queue no longer exists:", review_queue_count == 0)

        # === Scenario 2: the Check inbox button directly adds staged files (no modal)
        # with no navigation when there's nothing to add ===
        inbox_check_count = await page.locator('#inbox-check-btn').count()
        print("#inbox-check-btn still present:", inbox_check_count == 1)
        nav_before = await page.locator('#nav-item-all.active').count()
        await page.click('#inbox-check-btn')
        await page.wait_for_timeout(200)
        nav_after = await page.locator('#nav-item-all.active').count()
        print("Check inbox with no staged files doesn't navigate:", nav_before == 1 and nav_after == 1)
        status = await page.locator('#status').inner_text()
        print("status line says no files waiting:", 'No files waiting' in status)

        # === Scenario 3: category filter composes with the Inbox nav view -- doc 3
        # is the only Inbox document, and it has no category, so filtering by
        # "Finance" should hide it even though it's otherwise in scope ===
        await page.click('#nav-item-inbox')
        await page.wait_for_timeout(150)
        inbox_before_filter = await page.locator('#doc-tbody tr').evaluate_all('els => els.map(e => e.dataset.id)')
        print("Inbox view before filtering:", inbox_before_filter)
        # populateFilters() only lists categories/types that exist among allDocs, so
        # "Finance" is available even though it doesn't appear on any Inbox document.
        await page.select_option('#category-filter', 'Finance')
        await page.wait_for_timeout(150)
        inbox_after_filter = await page.locator('#doc-tbody tr').evaluate_all('els => els.map(e => e.dataset.id)')
        print("Inbox view filtered by an unrelated category shows nothing:", inbox_after_filter)
        await page.select_option('#category-filter', '')
        await page.wait_for_timeout(150)

        # === Scenario 4: search composes with the Waste bin nav view -- both All
        # Documents docs 1/4 contain "Invoice", but only doc 4 is in Waste bin ===
        await page.click('#nav-item-trash')
        await page.wait_for_timeout(150)
        await page.fill('#search', 'Invoice')
        await page.wait_for_timeout(150)
        trash_search_ids = await page.locator('#doc-tbody tr').evaluate_all('els => els.map(e => e.dataset.id)')
        print("Waste bin filtered by search 'Invoice' shows only doc 4, not doc 1:", trash_search_ids)
        await page.click('#search-clear')
        await page.wait_for_timeout(150)

        # === Scenario 5: search also composes with All Documents (sanity check the
        # same mechanism still works on the default view) ===
        await page.click('#nav-item-all')
        await page.wait_for_timeout(150)
        await page.fill('#search', 'Invoice')
        await page.wait_for_timeout(150)
        all_search_ids = await page.locator('#doc-tbody tr').evaluate_all('els => els.map(e => e.dataset.id)')
        print("All Documents filtered by search 'Invoice' shows only doc 1:", all_search_ids)
        await page.click('#search-clear')
        await page.wait_for_timeout(150)

        # === Scenario 6: badge counts are correct on load and stay live after a
        # mutation (archiving doc 2 doesn't change any nav badge, since archived
        # docs without needs_review/deleted still count toward All Documents only
        # once "Show archived" independently reveals them -- but the count itself,
        # per renderNav()'s own definition, reflects matchesView() with the CURRENT
        # showArchivedToggle state, so archiving doc 2 while unchecked should drop
        # the All Documents count by one) ===
        all_count_initial = await page.locator('#nav-count-all').inner_text()
        inbox_count_initial = await page.locator('#nav-count-inbox').inner_text()
        trash_count_initial = await page.locator('#nav-count-trash').inner_text()
        print("initial badges (all, inbox, trash):", all_count_initial, inbox_count_initial, trash_count_initial)

        await page.click('tr[data-id="2"]')
        await page.wait_for_timeout(200)
        await page.click('#archive-toggle-btn')
        await page.wait_for_timeout(200)
        all_count_after_archive = await page.locator('#nav-count-all').inner_text()
        print("All Documents badge drops by one after archiving doc 2 (Show archived unchecked):", all_count_after_archive)

        # === Scenario 7: nav_style setting persists across a reopen ===
        # No nav_style row was ever seeded for this library, so it should be showing
        # the default -- sidebar -- before any toggle click.
        main_layout_class_default = await page.get_attribute('#main-layout', 'class')
        print("main-layout defaults to nav-style-sidebar with no persisted setting:", main_layout_class_default)

        # One click switches away from the default, to top tabs.
        await page.click('#nav-style-toggle')
        await page.wait_for_timeout(200)
        main_layout_class = await page.get_attribute('#main-layout', 'class')
        print("main-layout loses nav-style-sidebar class after toggling to tabs:", main_layout_class)
        settings_after_toggle = await read_settings(page)
        nav_style_row = next((s for s in settings_after_toggle if s['key'] == 'nav_style'), None)
        print("nav_style persisted as 'tabs':", nav_style_row['value'] if nav_style_row else None)

        # Reopen the library via "Switch library" -- a real reopen would read the
        # still-persisted nav_style setting back from the same on-disk
        # library.sqlite; here that's simulated by re-seeding a fresh root with
        # nav_style already set, matching this suite's existing convention for
        # "does a preference survive a reopen" checks (test_recent_libraries.py
        # and others do the same). window.__TEST_ROOT must be updated BEFORE
        # clicking #reload-btn, since that click's handler calls openLibrary()
        # (and therefore the stubbed showDirectoryPicker()) synchronously.
        # Explicitly persisting 'tabs' here (rather than 'sidebar') is the
        # meaningful case now that sidebar is the default -- it proves a
        # non-default persisted value survives reopen, not just whatever the
        # default already happens to be.
        seed_with_style = dict(SEED)
        seed_with_style['settings'] = [{'key': 'nav_style', 'value': 'tabs'}]
        await page.evaluate(f"window.__TEST_ROOT = window.__makeSeededRoot({json.dumps(seed_with_style)}); window.__TEST_ROOT.name = 'TestLib';")
        await page.click('#reload-btn'); await page.click('#open-btn')
        await page.wait_for_timeout(300)
        main_layout_class_after_reopen = await page.get_attribute('#main-layout', 'class')
        print("nav-style-sidebar class absent after reopening with 'tabs' persisted:", main_layout_class_after_reopen)

        # === A library with enough manual collections makes the sidebar
        # nav's own content taller than the space above the fixed footer --
        # #app-nav previously had no bound of its own (unlike .table-wrap),
        # so it simply grew past the footer's own fixed position, leaving
        # .nav-style-toggle (and often several trailing collection items)
        # genuinely unreachable underneath it, not just visually clipped.
        # Needs a seed large enough to make the geometry check non-vacuous,
        # matching test_footer_pin.py/test_collections.py's own convention --
        # 15 collections at a realistic non-fullscreen 900px-tall viewport is
        # enough to overflow. ===
        many_collections_seed = dict(SEED)
        many_collections_seed['settings'] = [{'key': 'nav_style', 'value': 'sidebar'}]
        many_collections_seed['collections'] = [
            {'id': i, 'name': f'Collection {i}', 'kind': 'manual', 'criteria': None}
            for i in range(1, 16)
        ]
        many_collections_seed['collection_documents'] = []
        await page.set_viewport_size({'width': 1280, 'height': 900})
        await page.evaluate(f"window.__TEST_ROOT = window.__makeSeededRoot({json.dumps(many_collections_seed)}); window.__TEST_ROOT.name = 'TestLib';")
        await page.click('#reload-btn'); await page.click('#open-btn')
        await page.wait_for_timeout(300)

        nav_overflow_info = await page.evaluate("""
            () => {
                const nav = document.getElementById('app-nav');
                return { scrollHeight: nav.scrollHeight, clientHeight: nav.clientHeight };
            }
        """)
        # Prove the constraint is actually binding before trusting the
        # bottom-edge check that follows -- an unconstrained nav would report
        # scrollHeight === clientHeight here, which would make the next
        # assertion pass vacuously regardless of whether the fix is present.
        print("sidebar nav content genuinely exceeds its own box (constraint is binding):", nav_overflow_info['scrollHeight'] > nav_overflow_info['clientHeight'])

        footer_top = await page.evaluate("document.querySelector('footer').getBoundingClientRect().top")
        nav_bottom = await page.evaluate("document.getElementById('app-nav').getBoundingClientRect().bottom")
        print("sidebar nav's own bottom edge does not extend past the fixed footer's top edge:", nav_bottom <= footer_top + 0.5)

        # Scroll the nav to its own bottom and confirm the toggle button is
        # both fully on-screen and genuinely clickable there -- reproducing
        # the exact reported bug ("hidden behind the footer") and confirming
        # the fix, not just the geometry.
        await page.evaluate("document.getElementById('app-nav').scrollTop = document.getElementById('app-nav').scrollHeight")
        await page.wait_for_timeout(100)
        toggle_reachable = await page.evaluate("""
            () => {
                const btn = document.getElementById('nav-style-toggle');
                const rect = btn.getBoundingClientRect();
                const footerTop = document.querySelector('footer').getBoundingClientRect().top;
                return rect.bottom <= footerTop + 0.5 && rect.top >= 0;
            }
        """)
        print("nav-style-toggle is fully within the viewport after scrolling the nav to the bottom:", toggle_reachable)
        await page.click('#nav-style-toggle', timeout=3000)
        await page.wait_for_timeout(200)
        style_after_click = await page.get_attribute('#main-layout', 'class')
        print("nav-style-toggle is genuinely clickable, not intercepted by the footer:", 'nav-style-sidebar' not in style_after_click)

        print("JS ERRORS:", errors)
        await browser.close()

asyncio.run(main())
