# BibleVerse — Walk with the Word. Read • Study • Grow.

BibleVerse is a Bible reading companion for desktop and web, built with
[Flet](https://flet.dev) (Flutter for Python). One codebase runs as a native
desktop window on **Windows, macOS and Linux** and as a **browser app** on the
same machine or a server. Everything in this repository is plain Python —
there is no build step, no JavaScript toolchain and no database server
required for everyday reading.

## What's new in v1.6.18 — SQLite-only storage

All PostgreSQL support was removed; the app now ships one storage backend,
local SQLite. The former `PostgresStore` / PostgreSQL content store are
replaced by `core.bible_store` (scripture content in
`<data dir>/bibleverse_content.db`, same import/export/management tooling),
`open_user_store` always returns the local `MobileDB`, and the
`BIBLEVERSE_STORE` / `BIBLEVERSE_PG_*` environment variables are no longer
read. `psycopg2-binary` is gone from the requirements — the dependency
install works on any Python ≥3.10 with no database server. Existing SQLite
installs keep their data untouched; deployments that had been running on a
PostgreSQL server re-import translations with
`scripts/import_bible_json.py` (user data is not migrated from PostgreSQL).

## What's new in v1.6.17 — admin forms that fill the card

The admin Broadcasts composer's Title / Version / Message fields (and the
same fields on the Fundraising composer) stopped at their intrinsic ~300dp
width inside the card. They now use the app's documented full-width field
language — edge-to-edge, matching the banner and the submit button.
Gate: `tests/test_v1617_admin_field_widths.py` (builds the real screens at
phone and expanded widths and asserts the widget widths).

## What's new in v1.6.16 — production-ready, provably

The v1.6.15 production-readiness assessment is implemented: **CI now
exists and gates every push** (static checks + the full suite on Python
3.10–3.12), the bootstrap admin password
rides the same strength policy as every other password (and `.env.example`
no longer ships a weak default), tracked events no longer write to the
store on the UI thread, the personal store keeps daily rolling backups,
and the backup restore is rehearsed monthly by
`scripts/restore_drill.py`. Full per-finding status:
[`docs/PRODUCTION_READINESS_REVIEW.md`](docs/PRODUCTION_READINESS_REVIEW.md).
Gate: `tests/test_v1616_release_gate.py`.

## What's new in v1.4 — the living, graphical app

The 1.4 series turned the interface graphical without adding a single
runtime dependency or any network traffic — every colour rides the
Ink / theme token system, so accent skins and dark mode stay correct.

## What's new in v1.6.11 — the reading tools are 3 columns × 2 rows

The home screen's six reading tools (Search · Bookmarks · Notes · Prayer ·
Memorize · Bible study) re-flowed into two columns × three rows on phones:
v1.6.8's honest `item_min` arithmetic (IN-14) silently overrode the grid's
pinned `lo=3, hi=3` bounds — a 412dp phone computes `412 // 150 = 2`.
`lo == hi` is now a documented fixed-column contract (the CSS
`repeat(N, 1fr)` equivalent) checked before the auto-fit and the admin-lane
`avail_width` paths, so the tools render 3 columns × 2 rows in reading
order at every width; auto-fit callers (`lo < hi`) keep IN-14's semantics.
Gate: `tests/test_v1611_fixed_grid.py`.

## What's new in v1.6.10 — the analytics grey boxes are gone

The Admin Console → Analytics tab painted solid-grey error boxes where the
engagement row (Overview), the retention summary row and the ingestion card
(Settings) belong.  Bisected with real-Flutter browser captures: v1.6.8
(OV-07) gave `C.stat_block` a default of `expand=False`, and Flet treats any
non-None expand as a flex child — illegal inside a `wrap=True` Row, so
Flutter raised a RenderFlex assertion and grey-boxed each subtree.  The
default is `None` again (profile's non-wrap row keeps its explicit
`expand=True` width contract), the Live auto-refresh detach guard survives
flet 1.2.0's raise-on-detached `.page` read, the analytics section is
deep-linkable via stack params, and the QA walkthrough now captures the
retention + settings sections that sat below the old shot's fold.
Gate: `tests/test_v1610_analytics_grey_boxes.py`.

## What's new in v1.6.9 — one-row password fields

The password boxes on Sign in, Create Account and Change Password rendered
three rows tall: the password-rule sentence rode in `hint_text`, where it
wrapped and stretched the field while the email field beside it stayed one
row.  The rule now sits in a small muted note under the field
(`C.field_note`), every single-line field is clamped to `maxLines=1` so no
hint can ever inflate it again, and the rule sentence itself stays visible
before submit (R-11 intent kept).  Gate: `tests/test_v169_field_note.py`.

## What's new in v1.6.8 — the full UI-audit corrective pass

Every crash and visible bug from the full UI audit is fixed: the Sync screen
and two-column Bible reading render again (fatal Flutter layout assertions),
the change-password Save button submits, Escape / Android back works on every
screen, analytics exports honour the selected report, the Live auto-refresh
stops leaking threads, search/export/folder/donate edge cases behave, and the
cross-refs sheet, Appearance header, compare screen and Home greeting date
speak all 12 languages.  The full list, by audit ID, is in
[`docs/CHANGELOG.md`](docs/CHANGELOG.md).

## What's new in v1.6.7 — the admin console nav polish

The reported console defects are fixed at the root: tab switching re-renders
the whole shell (the nav highlight, header title and queue badges follow —
"Overview" no longer stays active forever), every filter row shares one
console-chip language (the navy-on-navy "invisible text" active chips are
gone), the analytics range chips / cohort heatmap / report tables stay inside
the frame (wrapping and scroll lanes instead of clipping), and the mobile
section rail gained icons, always-on queue badges, a hidden scrollbar and an
auto-reveal of the active chip.  Gate: `tests/test_v167_admin_nav_polish.py`.

## What's new in v1.6 — Advanced User Analytics & Admin Intelligence

The 1.6 release adds the project's first analytics subsystem: a privacy-first `analytics/` package (migration 016, eight tables, both stores) with DAU/WAU/MAU, cohort retention, guest conversion funnels, session analytics and reading analytics — surfaced as a nine-section **Analytics** tab in the admin dashboard with CSV/PDF exports.  Guests stay anonymous (installation ids only), metadata is whitelist-validated (never note contents or search text), every account can opt out, and `BIBLEVERSE_ANALYTICS_DISABLED=1` switches the whole subsystem off.  See [`docs/ANALYTICS.md`](docs/ANALYTICS.md).

## What's new in v1.5 — the interface experience pass

The 1.5 release implements the approved UX/UI review (51 findings): the
reader now remembers where you were and how you got there (working system
back, scroll memory, history written once per chapter open), the
ambient-motion preference gates every animation, deletes offer Undo and
confirm consistently, sign-in shows a real busy state off the UI thread,
search failures stop masquerading as "no results", the Sync screen finally
speaks all 12 languages, and the partial-translation fallback explains
itself.  Full list in [`docs/CHANGELOG.md`](docs/CHANGELOG.md) under
[1.5.0]; the gate is `tests/test_v150_ux_pass.py`.

- **v1.4.1 — the living banner.** The Home hero became a photo reel: the
  contextual hero art opens, then the banner set crossfades every 8 s with
  a Ken Burns drift (alternating zoom and pan, dawn → daylight → still
  waters → dusk). An *"Ambient banner motion"* preference in Appearance
  pins it still for motion-sensitive users and shared devices.
- **v1.4.2 — the tappable banner.** Fixed the reported dead notification
  bell: the photo hero's grain and vignette overlays painted on top of the
  content and swallowed every tap beneath them. The overlays are now
  pointer-transparent (`ft.TransparentPointer`), so the bell, the Continue
  Reading card and the verse-card actions all fire — verified live in a
  headless-browser session.
- **v1.4.3 — the graphical depth pass.** The Home dashboard answers "how am
  I doing?" with charts: a GitHub-style **90-day reading calendar**, a
  glanceable **stat strip** (chapters · streak · Bible progress · active
  journeys), **progress rings** on Discover journeys, **picture-book
  gradient covers** with name-derived monograms in Library collections, and
  a **genre-grouped book picker** (Law · History · Wisdom · Prophets ·
  Gospels & Acts · Letters · Prophecy) that scans like a table of contents.
- **v1.4.4 — the personal-records pass.** The streak grew a **milestone
  medal ladder** (3 · 7 · 30 · 100 · 365 days), crossing the daily goal
  fires a one-shot **confetti burst**, Statistics gained **weekly-reading
  bars** and **Old/New-Testament coverage rings**, Discover / Library /
  Collections share the staggered entrance motion, and feast days tint the
  devotional hero with the liturgical season's hue.
- **v1.4.5 — the documentation release.** All project documentation now
  lives in one place: the former `doc/` and `docs/` folders are merged into
  a single **`docs/`** with a map in `docs/README.md`, the manual and
  architecture pages are refreshed for the v1.4 graphics, and stale links
  are gone.
- **v1.4.6 — the tappable collection card.** Fixed the `NameError` crash
  when tapping a Library collection card — the row's tap handler
  referenced a name that was never in scope; the app object is now passed
  through, with a regression gate so no deferred-handler crash of this
  class can come back.

Earlier highlights — the Hillscripts redesign (1.1.0: rebuilt Home
dashboard, categorised Discover, searchable Library with folders, memorisation
drills), database-backed Scripture storage (1.2.0; SQLite-only since
1.6.18), the responsive
three-shell layout (1.3.0: phones / tablets / desktop rail), and the
verified-donations workflow (1.3.1) — are detailed in
[`docs/CHANGELOG.md`](docs/CHANGELOG.md). The design history lives in the
root [`REDESIGN.md`](REDESIGN.md).

## What the app actually does

- **Read the Bible** — the full Protestant canon (66 books / 1,189 chapters)
  in your language, with verse numbers rendered in the local script, a
  serif/serif-bold reader, four reader themes (Light, Sepia, Dark, Black) and
  adjustable font size and line height.
- **Parallel reading** — compare up to **three additional translations**
  under every verse (for example Garo | English | Hindi), with any
  installed versions.
- **Search** — ranked full-text search with multi-word AND matching,
  quoted phrase search, predictive completions, Old/New Testament and
  current-book scope filters, search across any installed translation, and
  matched-term highlighting in results.
- **Personal library** — bookmarks, five-colour highlights (whole verse or a
  selected portion), private notes, reading history and per-book progress.
- **Discover** — six reading plans (Peace, Faith, Hope, Love, Wisdom,
  Strength) with day-by-day devotionals, topic collections (Love, Faith,
  Forgiveness, …) and a daily verse of the day.
- **Memorize** — spaced-repetition trainer: add any verse, review it with
  Again / Good / Easy grading and see what is due today.
- **Study tools** — curated **cross-references** for the most-studied
  verses, a concise **Bible dictionary** with related verses, **chapter
  insights** computed from the text you are reading (no invented
  commentary), a **Bible timeline** with approximate dates, a personal
  **sermon library** with outline building and text export, and an optional
  **AI assistant** that quotes only installed translations and verifies
  every reference it cites (needs deployment configuration; otherwise
  shown as *Coming soon in future version*).
- **Extras** — prayer journal, Bible quiz, shareable verse-card images,
  verse-wallpaper studio, reading statistics with weekly bars and canon
  coverage rings, streaks with milestone medals.
- **Cloud sync (optional)** — bookmarks, highlights, notes, memorisation,
  reading progress, reading days, sermons and plan progress synchronise
  through a documented REST API (`server/api.py`, `/api/v1/…`; see
  [`docs/SYNC_API.md`](docs/SYNC_API.md)) with last-write-wins conflict
  resolution and deletion tombstones. Fully offline-first: without a
  configured server nothing changes.
- **Accounts & sharing** — optional accounts (guest mode needs no sign-up),
  session-based sign-in, password change, a one-time recovery code, data
  export as JSON and account deletion. Everything stays in a local SQLite
  file — no database server is required, and every deployment is
  local-first.
- **Admin dashboard** — user management, donation ledger (UPI, India) with
  a verify → activate workflow, fundraising appeals, and usage statistics
  for the deployment operator.

## Languages

| Layer | What you get |
| --- | --- |
| App interface (menus, buttons, headings) | 12 languages: English, हिन्दी, मराठी, বাংলা, ગુજરાતી, ਪੰਜਾਬੀ, தமிழ், తెలుగు, ಕನ್ನಡ, മലയാളം, Khasi, A·chik (Garo). Every language carries the full key set (enforced by `tests/test_i18n_coverage.py`). |
| Scripture, bundled and ready offline | **English** (KJV), **हिन्दी** (Hindi IRV), **অসমীয়া** (Assamese IRV). |
| Scripture, install in-app | Public-domain and openly-licensed versions (KJV, Hindi IRV, Assamese IRV) — one tap from the reader's *Scripture Language* sheet when a translation server is reachable. Copyrighted versions (NIV, ESV, NKJV, BSI languages) are held back by the publisher's licence gate until written permission is on file (see [`docs/TRANSLATION_PUBLISHING.md`](docs/TRANSLATION_PUBLISHING.md)). |
| Scripture slots reserved | বাংলা (Bengali BSI), தமிழ், తెలుగు, മലയാളം, ಕನ್ನಡ, ગુજરાતી, मराठी, ਪੰਜਾਬੀ, ଓଡ଼ିଆ, **Khasi (Ka Baibl)**, **Mizo ṭawng**, A·chik (Garo) — shown honestly as *Coming soon in future version* until a corpus is published (see [`docs/CONTRIBUTING.md`](docs/CONTRIBUTING.md) for how to add one). |

The reader's translation info sheet shows, for every version, the measured
completeness (books, chapters with text, verse coverage) and its recorded
publisher, copyright, licence and attribution — measured from the installed
file, never claimed.

Fonts for every Indic script ship in `assets/fonts/indic/`; the reader and
the interface pick the right one automatically.

## Quick start

You need **Python 3.10 or newer** (3.12 recommended). No compiler, no
virtualenv wizardry — although a virtual environment is good practice.

### 1. Get the code

Unzip/extract this folder anywhere you like, then open a terminal in it.

### 2. Install dependencies

**Windows (PowerShell):**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Linux / macOS (bash/zsh):**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

> Linux note: the desktop window needs GTK. On Debian/Ubuntu install it once
> with `sudo apt install python3-gi gir1.2-gtk-3.0 libgirepository1.0-dev`
> if Flet complains about a missing display stack. Most desktop distros
> already have everything.

### 3. Run

```bash
python main.py            # Windows: py main.py
```

A phone-shaped window (412 × 900) opens. First run shows a setup wizard:
pick your language, and the matching scripture translation is activated
automatically.

Other ways to run:

```bash
python main.py --web            # serve the app on http://localhost:8550
python main.py --web 9000       # choose the port
python main.py --shots DIR      # visual walkthrough: PNG screenshots of key screens
python main.py --shots DIR --shots-size "412x915,768x1024,1180x820"   # multi-size (responsive QA)
python main.py --migrate        # apply pending schema migrations and exit
python main.py --prune-expired  # hard-delete expired soft-deleted accounts (cron)
python main.py --version
```

### 4. (Optional) put your own settings in `.env`

```bash
cp .env.example .env    # Windows: copy .env.example .env
```

Everything is optional — with no `.env` the app runs fully offline with
its local SQLite stores. See the commented `.env.example` for donation,
logging and translation-server settings.

## Where your data lives

Since v1.2.0, **Scripture content lives in a database**
(`bible_translations` / `bible_books` / `bible_verses`) — since v1.6.18 in
the local SQLite file `bibleverse_content.db`, filled by importing the
corpora; the JSON files in `assets/json/` remain the offline fallback and
the import source.

| OS | Default data directory (override with `BIBLEVERSE_DATA_DIR`) |
| --- | --- |
| Windows | `C:\Users\<you>\.bibleverse\` |
| Linux | `~/.bibleverse/` |
| macOS | `~/.bibleverse/` |

Inside it: `bibleverse_users.db` (SQLite account/library store),
`bibleverse_content.db` (SQLite scripture store, created on first import),
`translations\` (scripture corpora installed from a translation server plus
their `registry.json`), and `device.id` / `session.token` (per-device
session). Set `BIBLEVERSE_DATA_DIR` in `.env` or the environment to
relocate.

## Downloading more Bible translations

1. Start a translation server once (any machine, or the same PC):

   ```bash
   python server/serve_translations.py --port 8770
   ```

2. Point the app at it (put this line in `.env`, or set it before launching):

   ```bash
   BIBLEVERSE_CATALOG_URL=http://127.0.0.1:8770/catalog.json
   ```

3. In the app: **Bible → version button (top bar) → Scripture Language**,
   tap **GET** next to a version, and it installs with a live progress bar.
   Installed versions activate immediately, persist across restarts and
   never leave partial files behind (checksum + corpus validation +
   atomic install).

Hosting the folder on nginx, GitHub Pages or S3 works exactly the same —
see `server/README.md` and [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md).

## Documentation

Everything is documented in [`docs/`](docs/README.md) — start there for the
map. The most-used pages:

| Document | What it covers |
| --- | --- |
| [`docs/DOCUMENTATION.md`](docs/DOCUMENTATION.md) | The full manual: features screen by screen, architecture, configuration reference, data safety. |
| [`docs/CHANGELOG.md`](docs/CHANGELOG.md) | Every notable change since v1.0.0. |
| [`docs/INSTALL_WINDOWS.md`](docs/INSTALL_WINDOWS.md) | Windows install guide. |
| [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md) | Server, Docker, nginx, systemd, backups. |
| [`docs/SECURITY.md`](docs/SECURITY.md) | Security model and operator responsibilities. |
| [`docs/CONTRIBUTING.md`](docs/CONTRIBUTING.md) | Dev setup and how to contribute translations. |

## Troubleshooting

| Symptom | Cause & fix |
| --- | --- |
| "Check server" in the picker says the server is unreachable | No translation server is running at `BIBLEVERSE_CATALOG_URL`. Start one (`python server/serve_translations.py`) or point the URL at your hosted catalog. The default is `http://127.0.0.1:8770/catalog.json`. |
| A download fails with "Checksum mismatch" | The file on the server changed but `catalog.json` is stale. Re-run `python resources/gen_catalog.py` on the server folder (or `serve_translations.py --force`) and retry. |
| A language shows "Coming soon" and no GET button | Its corpus is not published on the connected server yet. That badge is deliberate — the app never installs an empty scaffold. |
| The desktop window does not open on Linux | Missing GTK stack: `sudo apt install python3-gi gir1.2-gtk-3.0 libgirepository1.0-dev` (Debian/Ubuntu), then run again. |
| Fonts look wrong for a script | Use the bundled fonts: run the app from its own folder so `assets/fonts/` resolves. Do not delete `assets/fonts/indic/`. |
| Forgot the admin password | Use the account's recovery code (Profile → Recovery code), or an admin rescue temporary password from another admin. Setting `BIBLEVERSE_ADMIN_PASSWORD` only seeds a NEW bootstrap admin — it never rotates an existing one (v1.4.8 doc fix). |
| Search feels slow the very first time | The full-text index builds once in a background thread at startup; subsequent searches are instant. |
| The hero banner seems to move when I don't want it to | Appearance → Motion → turn **Ambient banner motion** off; the reel pins still (the same switch serves motion-sensitive users and shared devices). |

## Running the tests

```bash
pip install pytest
pytest tests/            # ~1,200 tests: engine, stores, UI sweep, i18n coverage, security
```

The suite runs entirely offline on SQLite (`.github/workflows/ci.yml`
gates the same suite on every push).

## License & content notes

Application code: MIT (see the header of this repository's license file if
yours adds one). **Scripture corpora actually bundled in this repository:**
KJV (public domain), Hindi IRV and Assamese IRV (CC BY-SA, attribution
recorded in `resources/category.json`). Every other translation listed in
the registry (NIV, ESV, NKJV, BSI languages, Khasi Baibl, Mizo Bible, …)
ships as an **empty scaffold only** — its text is never distributed here
and installs only from a translation server operated by someone who holds
or has secured the distribution rights (the catalog generator refuses to
publish copyrighted text without the operator's explicit rights
confirmation; see [`docs/TRANSLATION_PUBLISHING.md`](docs/TRANSLATION_PUBLISHING.md)
and `scripts/check_rights.py`). When you publish a translation server, make
sure you have the right to distribute the corpora you place on it.
