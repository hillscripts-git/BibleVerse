# BibleVerse — Walk with the Word.  Read. Reflect. Grow.
#
# Central configuration: branding, UPI donation details, design tokens
# (colours, radii, spacing, typography) and defaults.  The token values
# follow the BibleVerse Android UI/UX design specification.
from __future__ import annotations

# ---------------------------------------------------------------------------
# .env file loading (v1.6.0) — zero-dependency, runs before ANY env var read.
#
# The app reads its settings and secrets from the
# BIBLEVERSE_* environment variables.  v1.6.0 adds conventional .env file
# support so a deployment keeps those settings in one git-ignored place.
# Lookup order (first existing file wins):
#
#   1. $BIBLEVERSE_ENV_FILE      — explicit path (read from the real env)
#   2. <project root>/.env       — next to appconfig.py
#   3. $PWD/.env                 — current working directory
#
# Real environment variables ALWAYS win over .env values (12-factor rule,
# python-dotenv's default, and what `docker compose env_file` operators
# expect), so `BIBLEVERSE_DATA_DIR=/tmp/bv python main.py` overrides the
# file.  If python-dotenv happens to be installed it is used for maximum
# .env syntax compatibility; otherwise the built-in parser below handles
# the common subset: KEY=VALUE, `export KEY=VALUE`, 'single quoted',
# "double quoted" (with \n \t \" escapes), and unquoted values with an
# inline ` # comment`.  Blank lines and # comments are ignored.
# ---------------------------------------------------------------------------
import os as _os_env  # noqa: E402
from pathlib import Path as _EnvPath  # noqa: E402


def _parse_env_text(text: str) -> dict:
    """Minimal .env parser — the common subset, no external dependency."""
    out: dict = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export "):].lstrip()
        if "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip()
        if not key:
            continue
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            quote = value[0]
            value = value[1:-1]
            if quote == '"':
                value = (value.replace('\\"', '"').replace("\\\\", "\\")
                         .replace("\\n", "\n").replace("\\t", "\t"))
        else:
            # inline comment on an unquoted value:  KEY=value  # note
            for _i, _ch in enumerate(value):
                if _ch == "#" and (_i == 0 or value[_i - 1] in " \t"):
                    value = value[:_i].rstrip()
                    break
        out[key] = value
    return out


def _load_env_file(path) -> str:
    """Merge a .env file into os.environ WITHOUT overriding existing vars.

    Returns the path as a string on success, "" if the file is unreadable.
    """
    try:
        text = _EnvPath(path).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""
    for key, value in _parse_env_text(text).items():
        if key not in _os_env.environ:
            _os_env.environ[key] = value
    return str(path)


def _dotenv_bootstrap() -> str:
    """Find and load the first .env file; returns its path or ""."""
    explicit = _os_env.environ.get("BIBLEVERSE_ENV_FILE", "").strip()
    candidates = [explicit] if explicit else [
        str(_EnvPath(__file__).resolve().parent / ".env"),
        str(_EnvPath.cwd() / ".env"),
    ]
    for cand in candidates:
        if not cand or not _EnvPath(cand).is_file():
            continue
        try:  # python-dotenv, when already installed, wins (fuller syntax)
            from dotenv import load_dotenv  # type: ignore[import-not-found]
            if load_dotenv(cand, override=False):
                return cand
        except ImportError:
            pass
        return _load_env_file(cand)
    return ""


# Path of the .env file actually loaded ("" when none was found) — exposed
# for diagnostics (scripts/check_env.py, the About screen, support tickets).
ENV_FILE_LOADED = _dotenv_bootstrap()
del _dotenv_bootstrap  # the bootstrap helpers above are one-shot, boot-time only

from i18n_ui import I18N_UI, PLAN_DAY_I18N, STORE_ERR_I18N, I18N_V150, store_error  # noqa: F401,E402
from i18n_components import I18N_COMPONENTS  # noqa: F401,E402  (v1.2.5 component screens)
from i18n_v110 import merge_into as _merge_i18n_v110  # noqa: E402  (v1.1.0 strings)
from i18n_v160 import merge_into as _merge_i18n_v160  # noqa: E402  (v1.6.0 analytics strings)
import os as _os_upi  # noqa: E402

APP_NAME = "BibleVerse"
APP_TAGLINE = "Walk with the Word"
# v1.4.1 appeal pass (2026 graphics pass 6): the beta poster's three pillars
# become THE motto everywhere — splash pill, About dialog — replacing the
# old "Read. Reflect. Grow." so marketing and app say the same thing.
APP_MESSAGE = "Read • Study • Grow"
# v1.3.0 — responsive layout: the same codebase now adapts to phone and
# tablet sizes — breakpoint classes (compact < 600dp, medium < 840dp,
# expanded above), a centred/capped content column, a navigation rail on
# wide windows and auto-fit grids — with the 412dp phone art board unchanged.
# Keep in sync with the `version` field in pyproject.toml (single source of
# truth: this constant).
APP_VERSION = "1.6.18"
PACKAGE_DOMAIN = "app.bibleverse"
TRANSLATION = "Hillscripts Publishing"
APP_DEVELOPER = "Developed by Hillscripts"
SUPPORT_EMAIL = _os_upi.environ.get("BIBLEVERSE_GIVING_CONTACT") or "hillscripts@proton.me"

# Audio Bible (Listen) feature flag — v1.1.0 ships with the whole audio
# surface hidden: the reader's headphones + playback-speed buttons, the
# Settings → Reading preferences "Audio Bible" group, and the TTS engine
# call behind them.  The underlying code stays in place (ui/bible.py
# _audio(), pyttsx3 detection in main.py); flip this to True to bring the
# feature back once the voice experience is ready.
AUDIO_ENABLED = False

# ---------------------------------------------------------------------------
# UPI donation configuration (override per-deployment via BIBLEVERSE_UPI_*
# env vars — never commit a real ministry's UPI ID to source).
# ---------------------------------------------------------------------------
# v1.2.3 (audit §6.7): NO default handle.  The old fallback pointed donors at
# a placeholder upstream address when an operator forgot BIBLEVERSE_UPI_ID;
# the donate screen now shows an honest "not configured" state instead.
UPI_ID = _os_upi.environ.get("BIBLEVERSE_UPI_ID", "").strip()
UPI_NAME = _os_upi.environ.get("BIBLEVERSE_UPI_NAME") or "BibleVerse Bible App"
CURRENCY = "INR"
DONATION_PRESETS = [100, 250, 500, 1000]
CURRENCY_SYMBOL = "\u20b9"  # ₹
DONATIONS_CONFIGURED = bool(UPI_ID)
del _os_upi

# ---------------------------------------------------------------------------
# Design tokens — colour system (hex strings, #RRGGBB)
# ---------------------------------------------------------------------------
class Palette:
    """BibleVerse brand palette — Hillscripts design tokens (v1.1.0),
    refreshed by the premium UI redesign (2026 graphics pass 2).

    The redesign shifts the brand onto the premium Christian identity:
    Deep Navy (#101D32) grounds the dark theme, Scripture Gold (#DDB64C) is
    the default accent, Growth Green (#218653) carries progress/faith
    visuals and Warm Paper (#F7F5EF) is the light-mode canvas.  Every screen
    must read colours from here or from ui.theme.Ink — no hardcoded hexes
    in feature code.
    """

    PRIMARY = "#218653"          # Growth Green — primary brand colour
    PRIMARY_DEEP = "#1B6E43"     # Secondary Green (pressed / deeper accent)
    ON_PRIMARY = "#FFFFFF"

    GREEN = "#218653"            # Growth Green — faith, growth, progress
    GREEN_LIGHT = "#55C07E"      # dark-mode green accent (secondary green)
    GREEN_SOFT_BG = "#E7F1EA"    # soft tint for chips / tiles on light surfaces

    CHARCOAL = "#212529"         # Primary text
    CREAM = "#F7F5EF"            # Background — Warm Paper
    SURFACE_TINT = "#F2EFE7"     # Soft background tint (surface2)
    WARM_BEIGE = "#F5E6D0"       # Warm Beige / sepia base
    WHITE = "#FFFFFF"            # Surface — Card White

    SUCCESS = "#2E7D32"
    WARNING = "#F59E0B"
    ERROR = "#DC2626"

    # v1.4 redesign: the dark theme is Deep Navy, never pure grey
    NAVY = "#101D32"             # Deep Navy — dark-mode canvas
    DARK_BG = "#101D32"
    DARK_SURFACE = "#1C2839"     # dark card surface
    DARK_SURFACE2 = "#252D38"    # Dark Surface — tinted fills / chips
    DARK_TEXT = "#F2F5FA"
    DARK_MUTED = "#A7B4C6"

    # v1.2.2 (audit §4.15): MUTED must hold WCAG AA (4.5:1) on BOTH light
    # surfaces — #6E6B61 measures 5.3:1 on Card White and 4.9:1 on Warm Paper.
    MUTED = "#6E6B61"
    BORDER = "#E7E3D9"


# Reader (scripture) themes — section 36 of the spec.
# key -> (background, text, muted, selection-ish accent)
READING_THEMES: dict[str, dict] = {
    "light":  {"label": "Light",  "bg": "#FFFDF8", "text": "#1F2937", "muted": "#6B7280"},
    "sepia":  {"label": "Sepia",  "bg": "#F5E6D0", "text": "#43342a", "muted": "#8a7a66"},
    "dark":   {"label": "Dark",   "bg": "#1C1C1C", "text": "#F5F5F5", "muted": "#A1A1AA"},
    "black":  {"label": "Black",  "bg": "#000000", "text": "#D4D4D8", "muted": "#71717A"},
    "custom": {"label": "Custom", "bg": "#FFFDF8", "text": "#1F2937", "muted": "#6B7280"},
}

# Custom reading-theme swatches the user may pick from (section 36).
CUSTOM_BG_SWATCHES = ["#FFFDF8", "#F5E6D0", "#EFF6FF", "#F0FDF4", "#1C1C1C", "#000000"]
CUSTOM_TEXT_SWATCHES = ["#1F2937", "#43342a", "#334155", "#14532d", "#F5F5F5", "#D4D4D8"]

# Highlight colours — section 19 (yellow/orange/green/blue/purple).
HIGHLIGHT_COLORS: dict[str, str] = {
    "yellow": "#FACC15",
    "orange": "#F59E0B",
    "green":  "#4ADE80",
    "blue":   "#60A5FA",
    "purple": "#C084FC",
}
# Legacy names written by earlier versions of the app -> new names.
HIGHLIGHT_ALIASES = {"gold": "yellow", "emerald": "green", "rose": "orange", "violet": "purple"}

# Accent choices for the app chrome (personalisation, Profile > Appearance).
# v1.1.1 hotfix: the common theme color is true gold — the old amber default
# read orange in practice ("change the color to golden as common theme
# color" — product decision).  The 2026 premium redesign re-grounds the
# registry on the refreshed identity: Scripture Gold #DDB64C and Growth
# Green #218653; rose and violet stay as selectable accents.  Accounts
# stored on older keys migrate through ACCENT_ALIASES.
ACCENTS: dict[str, dict] = {
    "gold":    {"label": "Gold",    "hex": "#DDB64C"},
    "green":   {"label": "Green",   "hex": "#218653"},
    "rose":    {"label": "Rose",    "hex": "#E11D48"},
    "violet":  {"label": "Violet",  "hex": "#7C3AED"},
}
ACCENT_ALIASES = {"amber": "gold", "emerald": "green", "hillscripts": "green"}
ACCENT_DEFAULT = "gold"

# ---------------------------------------------------------------------------
# Radii & spacing (dp) — sections 7, 41, 49
# ---------------------------------------------------------------------------
RADIUS_SM = 8
RADIUS_MD = 12
RADIUS_LG = 16
RADIUS_XL = 24
BUTTON_RADIUS = 14
INPUT_RADIUS = 12

SPACING_XS = 4
SPACING_SM = 8
SPACING_MD = 16
SPACING_LG = 24
SPACING_XL = 32

TOUCH_TARGET = 48

# ---------------------------------------------------------------------------
# Typography scale (sp) — section 6
# ---------------------------------------------------------------------------
TYPE_DISPLAY = 34
TYPE_HEADLINE = 28
TYPE_HEADING = 22
TYPE_SUBHEADING = 18
TYPE_BODY = 16
TYPE_CAPTION = 13

VERSE_SIZE_MIN = 13
VERSE_SIZE_MAX = 28
# v1.0.9 (user request #5): fresh-install reading defaults move to the
# compact end of the scale — 13sp verse text on a 1.2 line height.  Both
# values sit exactly on the configured minimums and stay user-adjustable
# from the Aa sliders in Profile → Reading (VERSE_SIZE_MIN..MAX).
VERSE_SIZE_DEFAULT = 13
LINE_HEIGHT_MIN = 1.2
LINE_HEIGHT_MAX = 2.0
LINE_HEIGHT_DEFAULT = 1.2

# Reading plans the app ships with (see core/plans.py).
FEATURED_PLAN_IDS = ["peace-7", "faith-5", "hope-7", "love-5", "wisdom-7", "strength-5"]

# ---------------------------------------------------------------------------
# v1.0.9 typography default reset — every pre-1.0.9 account persisted the old
# defaults (font_size 16 / line_height 1.6) into its settings row, so simply
# changing the constants above would never reach existing installs.  This
# one-time remap moves accounts that still sit on the OLD default to the new
# one; deliberately customised values (anything ≠ old default) are untouched.
# The done-marker lives inside the merged "extra" JSON document so both the
# The store persists it with no schema change.
# ---------------------------------------------------------------------------
_OLD_VERSE_SIZE_DEFAULT = 16
_OLD_LINE_HEIGHT_DEFAULT = 1.6
TYPOGRAPHY_RESET_FLAG = "v109_type_reset"


def remap_old_typography_defaults(settings: dict) -> bool:
    """Move untouched reading-typography settings to the v1.0.9 defaults.

    Mutates *settings* in place (the done-marker is recorded under
    ``settings["extra"][TYPOGRAPHY_RESET_FLAG]``) and returns True when the
    caller must persist the row — either a value was remapped or the
    account is seeing this migration for the first time.  Customised values
    never match the old defaults and are left exactly as the user set them.
    """
    if not isinstance(settings, dict):
        return False
    extra = settings.setdefault("extra", {})
    if not isinstance(extra, dict):
        return False
    if extra.get(TYPOGRAPHY_RESET_FLAG):
        return False
    try:
        if float(settings.get("font_size")) == _OLD_VERSE_SIZE_DEFAULT:
            settings["font_size"] = VERSE_SIZE_DEFAULT
    except (TypeError, ValueError):
        pass
    try:
        if abs(float(settings.get("line_height")) - _OLD_LINE_HEIGHT_DEFAULT) < 1e-9:
            settings["line_height"] = LINE_HEIGHT_DEFAULT
    except (TypeError, ValueError):
        pass
    extra[TYPOGRAPHY_RESET_FLAG] = 1
    return True


SETTINGS_DEFAULTS = {
    "theme": "light",          # light | dark | system
    "accent": ACCENT_DEFAULT,  # warm golden amber (v1.1.0 product decision)
    "font_size": VERSE_SIZE_DEFAULT,
    "serif": 1,
    "notifications": 1,
    "last_book": 43,           # John
    "last_chapter": 3,
    # -- Flet/BibleVerse additions --
    "line_height": LINE_HEIGHT_DEFAULT,
    "reader_theme": "light",
    "verse_numbers": 1,
    "language": "en",            # app chrome language (UI_LANGUAGES)
    "translation": "kjv",        # scripture translation (TRANSLATIONS)
}

EXTRA_DEFAULTS = {
    # notification preferences (section 32)
    "notif_daily_verse": True,
    "notif_reading_reminder": True,
    "notif_devotional": False,
    "notif_streak": False,
    "notif_plan": True,
    # reading behaviour (section 32)
    "auto_scroll": False,
    "two_column": False,
    # v1.4.1 — the Home hero banner's ambient reel (D.hero_backdrop);
    # visual-preference side-channel, same family as two_column above
    "ambient_motion": True,
    # custom reader theme overrides (when reader_theme == "custom")
    "reader_bg": None,
    "reader_text": None,
    # v1.1.0 — daily reading goal in chapters (0 = no goal set yet);
    # chosen during onboarding, editable later from Home / Profile.
    "daily_goal": 0,
    # v1.1.0 — bookmark folders: {"<book>-<chapter>-<verse>": "<folder>"}.
    # Bookmarks without an entry live in the default "All" view; folders are
    # created inline and stored in this settings-extra bucket so no schema
    # change is needed on either store backend.
    "bookmark_folders": {},
    # v1.2.7 — the one-time donation invite (ui/auth_flow._donation_invite)
    # is shown exactly once per account, right after the first successful
    # registration; this flag lives in the account's settings-extra bucket
    # (per-user on both store backends) so the ask can never stack or repeat.
    "donation_popup_seen": False,
    # v1.6.0 — analytics opt-out (spec §13 "configurable analytics opt-out").
    # False = anonymous usage analytics are shared with the deployment
    # operator (event types + timestamps + platform only; never reading
    # content, note text or search terms).  True = this account/device stops
    # emitting analytics events entirely.  Deployment operators can disable
    # analytics for EVERYONE with BIBLEVERSE_ANALYTICS_DISABLED=1.
    "analytics_optout": False,
}

# ---------------------------------------------------------------------------
# Scripture translations — Indian regional languages (drop-in JSON modules)
# ---------------------------------------------------------------------------
# A translation becomes available the moment its JSON file exists in
# assets/json/ (same format as kjv.json — see README "Adding a translation").
# The KJV ships bundled; regional translations are drop-in modules.
# v1.0.2 — licensing metadata carried per translation (spec §3.1).
# Values are transcribed from the project's own publishing registry
# (resources/category.json); fields the project has NOT recorded stay
# empty strings and the UI shows "Not recorded".  Never invent rights.
_BSI_LICENCE = "© Bible Society of India — redistribution requires publisher permission"
_TBD_LICENCE = "Rights confirmation pending — not for redistribution until confirmed"

TRANSLATIONS: dict[str, dict] = {
    "kjv": {"label": "King James Version", "lang": "en", "file": "kjv.json", "script": "latin",
            "publisher": "Public domain", "copyright": "",
            "licence": "Public domain", "attribution": "King James Version (1769)",
            "version": "1769"},
    "hi":  {"label": "हिन्दी — Hindi IRV", "lang": "hi", "file": "hi_irv.json", "script": "devanagari",
            "publisher": "Bridge Connectivity Solutions", "copyright": "© Bridge Connectivity Solutions",
            "licence": "CC BY-SA 4.0", "attribution": "Hindi IRV 2019 — Bridge Connectivity Solutions",
            "version": "2019"},
    # Meghalaya languages (Latin script — the bundled DejaVu fonts cover them).
    # Scripture slots are registered; drop the JSON module (same format as
    # kjv.json) into assets/json/ and the translation goes live instantly.
    "grt": {"label": "A·chikku — Garo Sastro", "lang": "grt", "file": "grt_garo.json", "script": "latin",
            "licence": _TBD_LICENCE, "version": "Garo (A·chik) Bible"},
    "kha": {"label": "Khasi — Ka Baibl", "lang": "kha", "file": "kha_khasi.json", "script": "latin",
            "licence": _TBD_LICENCE, "version": "Khasi Bible"},
    "ta":  {"label": "தமிழ் — Tamil", "lang": "ta", "file": "ta_bsi.json", "script": "tamil",
            "publisher": "Bible Society of India", "copyright": "© Bible Society of India",
            "licence": _BSI_LICENCE, "version": "Tamil BSI"},
    "te":  {"label": "తెలుగు — Telugu", "lang": "te", "file": "te_bsi.json", "script": "telugu",
            "publisher": "Bible Society of India", "copyright": "© Bible Society of India",
            "licence": _BSI_LICENCE, "version": "Telugu BSI"},
    "ml":  {"label": "മലയാളം — Malayalam", "lang": "ml", "file": "ml_bsi.json", "script": "malayalam",
            "publisher": "Bible Society of India", "copyright": "© Bible Society of India",
            "licence": _BSI_LICENCE, "version": "Malayalam BSI"},
    "kn":  {"label": "ಕನ್ನಡ — Kannada", "lang": "kn", "file": "kn_bsi.json", "script": "kannada",
            "publisher": "Bible Society of India", "copyright": "© Bible Society of India",
            "licence": _BSI_LICENCE, "version": "Kannada BSI"},
    "bn":  {"label": "বাংলা — Bengali", "lang": "bn", "file": "bn_bsi.json", "script": "bengali",
            "publisher": "Bible Society of India", "copyright": "© Bible Society of India",
            "licence": _BSI_LICENCE, "version": "Bengali BSI"},
    "as":  {"label": "অসমীয়া — Assamese IRV", "lang": "as", "file": "as_irv.json", "script": "bengali",
            "publisher": "Bridge Connectivity Solutions", "copyright": "© Bridge Connectivity Solutions",
            "licence": "CC BY-SA 4.0", "attribution": "Assamese IRV 2019 — Bridge Connectivity Solutions",
            "version": "2019"},
    "lus": {"label": "Mizo ṭawng — Mizo Bible", "lang": "lus", "file": "lus_mizo.json", "script": "latin",
            "licence": _TBD_LICENCE, "version": "Mizo (Lushai) Bible"},
    "gu":  {"label": "ગુજરાતી — Gujarati", "lang": "gu", "file": "gu_bsi.json", "script": "gujarati",
            "publisher": "Bible Society of India", "copyright": "© Bible Society of India",
            "licence": _BSI_LICENCE, "version": "Gujarati BSI"},
    "mr":  {"label": "मराठी — Marathi", "lang": "mr", "file": "mr_bsi.json", "script": "devanagari",
            "publisher": "Bible Society of India", "copyright": "© Bible Society of India",
            "licence": _BSI_LICENCE, "version": "Marathi BSI"},
    "pa":  {"label": "ਪੰਜਾਬੀ — Punjabi", "lang": "pa", "file": "pa_bsi.json", "script": "gurmukhi",
            "publisher": "Bible Society of India", "copyright": "© Bible Society of India",
            "licence": _BSI_LICENCE, "version": "Punjabi BSI"},
    "or":  {"label": "ଓଡ଼ିଆ — Odia", "lang": "or", "file": "or_bsi.json", "script": "oriya",
            "publisher": "Bible Society of India", "copyright": "© Bible Society of India",
            "licence": _BSI_LICENCE, "version": "Odia BSI"},
}

# script -> registered font family (registered in main.py; Noto Sans Indic).
SCRIPT_FONTS = {
    "latin": None,  # DejaVu Serif / Sans handle latin
    "devanagari": "Noto Sans Devanagari",
    "tamil": "Noto Sans Tamil",
    "telugu": "Noto Sans Telugu",
    "malayalam": "Noto Sans Malayalam",
    "kannada": "Noto Sans Kannada",
    "bengali": "Noto Sans Bengali",
    "gujarati": "Noto Sans Gujarati",
    "gurmukhi": "Noto Sans Gurmukhi",
    "oriya": "Noto Sans Oriya",
}


def font_for_script(script: str) -> str | None:
    return SCRIPT_FONTS.get(script)


def font_for_translation(tid: str) -> str | None:
    return SCRIPT_FONTS.get(translation_meta(tid).get("script", "latin"))


# ---------------------------------------------------------------------------
# Localized digits — verse/chapter numbers rendered in the scripture's own
# script (issue: "numbering should be done in respective language for verses").
# Latin-script languages (KJV, Garo, Khasi) keep ASCII digits.
# ---------------------------------------------------------------------------
_SCRIPT_DIGITS: dict[str, str] = {
    # each row starts at its script block's ZERO code point (U+0966 etc.)
    "devanagari": "".join(chr(0x0966 + i) for i in range(10)),
    "bengali":    "".join(chr(0x09E6 + i) for i in range(10)),
    "gurmukhi":   "".join(chr(0x0A66 + i) for i in range(10)),
    "gujarati":   "".join(chr(0x0AE6 + i) for i in range(10)),
    "oriya":      "".join(chr(0x0B66 + i) for i in range(10)),
    "tamil":      "".join(chr(0x0BE6 + i) for i in range(10)),
    "telugu":     "".join(chr(0x0C66 + i) for i in range(10)),
    "kannada":    "".join(chr(0x0CE6 + i) for i in range(10)),
    "malayalam":  "".join(chr(0x0D66 + i) for i in range(10)),
}


# ---------------------------------------------------------------------------
# Translation server — install additional Bible language versions directly
# ---------------------------------------------------------------------------
# Bundled JSONs cover KJV + Hindi; every other language version can be
# downloaded in-app from a translation server (a plain static file host —
# nginx, GitHub Pages, S3, `python server/serve_translations.py`, …).
#
# The server exposes one manifest, catalog.json:
#   {"updated": "2026-01-31", "translations": [
#       {"id": "ta", "label": "தமிழ் — Tamil BSI", "lang": "ta",
#        "script": "tamil", "file": "ta_bsi.json",
#        "size": 5100000, "sha256": "<hex>", "url": "ta_bsi.json"}, ...]}
# Entry `url`s may be relative to the catalog location (or absolute
# http(s)/file URLs).  Point the app at a server with:
#   BIBLEVERSE_CATALOG_URL=https://translations.example.org/catalog.json
import os as _os_cfg  # noqa: E402

# v1.1.0 FIX: the previous default pointed at
# "http://localhost//bibleverse//resources//catalog.json" — a malformed URL
# (doubled slashes, no port, no .json route on a plain localhost) that could
# never resolve, so the picker's "Check server" always failed and every
# in-app download started from a dead address.  The default now matches the
# bundled helper server (server/serve_translations.py, port 8770); production
# deployments override it with BIBLEVERSE_CATALOG_URL.
CATALOG_URL = (_os_cfg.environ.get("BIBLEVERSE_CATALOG_URL")
               or "http://127.0.0.1:8770/catalog.json")
DOWNLOAD_TIMEOUT = 60          # seconds per request while streaming a corpus


# Runtime registry — translations installed from the server that are NOT in
# the static TRANSLATIONS table above (registered while the app runs and
# re-registered from the on-disk install registry at startup).
_RUNTIME_TRANSLATIONS: dict[str, dict] = {}

# v1.2.1 — catalog provider.  Translations stored purely in the
# database (no registry entry, no JSON file anywhere) still need their
# script/language metadata for font and localized-digit rendering.  core.bible
# registers a provider here at startup (injected, so appconfig never imports
# core modules — no cycle).  The provider fills ONLY when both the static
# registry and the runtime registry miss.
_META_PROVIDER = None


def set_translation_meta_provider(fn) -> None:
    """Register a fallback metadata provider `fn(tid) -> dict|None` (the
    translation catalog).  Pass None to unregister."""
    global _META_PROVIDER
    _META_PROVIDER = fn


def register_runtime_translation(tid: str, meta: dict) -> None:
    """Make a server-installed translation visible everywhere (picker,
    parallel view, fonts, localized digits)."""
    _RUNTIME_TRANSLATIONS[tid] = dict(meta)


def translation_meta(tid: str) -> dict:
    """Metadata for any translation — bundled registry, server-installed, or
    (v1.2.1) the catalog for database-only translations."""
    meta = TRANSLATIONS.get(tid) or _RUNTIME_TRANSLATIONS.get(tid)
    if meta:
        return meta
    if _META_PROVIDER is not None:
        try:
            return _META_PROVIDER(tid) or {}
        except Exception:
            return {}
    return {}


def all_translations() -> dict[str, dict]:
    """Static registry + runtime (server-installed) entries, registry first."""
    return {**TRANSLATIONS, **_RUNTIME_TRANSLATIONS}


def digits_for_translation(tid: str) -> str | None:
    """The 10-digit sequence for a translation's script, or None for Latin."""
    return _SCRIPT_DIGITS.get(translation_meta(tid).get("script", "latin"))


def to_local_digits(value, digits: str | None) -> str:
    """Render an int (or numeric string) with a script's digit glyphs."""
    s = str(value)
    if not digits:
        return s
    return s.translate(str.maketrans("0123456789", digits))


# ---------------------------------------------------------------------------
# App-UI languages — lightweight i18n for the most visible chrome
# ---------------------------------------------------------------------------
UI_LANGUAGES: dict[str, str] = {
    "en": "English",
    "kha": "Ktien Khasi",
    "grt": "A·chikku",
    "hi": "हिन्दी",
    "ta": "தமிழ்",
    "te": "తెలుగు",
    "ml": "മലയാളം",
    "kn": "ಕನ್ನಡ",
    "bn": "বাংলা",
    "gu": "ગુજરાતી",
    "mr": "मराठी",
    "pa": "ਪੰਜਾਬੀ",
}

I18N: dict[str, dict[str, str]] = {
    # Chrome strings: bottom-nav tabs, home headers, library tabs, profile menu.
    # Short, standard terms or transliterations (the convention Indian-language
    # UIs follow); longer sentences stay English via the fallback in t().
    "en": {"home": "Home", "bible": "Bible", "discover": "Discover", "library": "Library",
           "profile": "Profile", "continue": "Continue Reading", "todays_verse": "TODAY'S VERSE",
           "streak": "Reading Streak", "settings": "Settings",
           "good_morning": "Good morning", "good_afternoon": "Good afternoon",
           "good_evening": "Good evening", "devotional": "Daily Devotional",
           "plans": "Reading Plans", "topics": "Topics", "see_all": "See all",
           "read_today": "Read Today", "bookmarks": "Bookmarks", "notes": "Notes",
           "highlights": "Highlights", "history": "History", "statistics": "Statistics",
           "support": "Support BibleVerse", "help": "Help & Support", "about": "About BibleVerse",
           "sign_out": "Sign Out", "language": "Language", "chapters": "chapters",
           # parallel view (reading settings)
           "parallel_sw": "Parallel translation",
           "parallel_sub": "Show other translations under each verse (up to three)",
           "parallel_pick": "Parallel version",
           # verse card (share as image)
           "act_card": "Verse card", "act_card_sub": "Share as an image",
           "toast_card_saved": "Verse card saved — {file}",
           # memorization trainer
           "act_mem": "Memorize", "act_mem_sub": "Add to memorization",
           "mem_added": "Added to memorization",
           "mem_already": "Already memorizing this verse",
           "mem_removed": "Removed from memorization",
           "mem_remove": "Remove from memorization",
           "memorize": "Memorize", "memorize_sub": "Review the verses you are learning",
           "mem_due_today": "due today", "mem_due_in": "in {n}d", "mem_tomorrow": "tomorrow",
           "mem_level": "Lv {n}", "mem_learning": "Learning", "mem_mastered": "Mastered",
           "mem_review_now": "Ready for review",
           "mem_empty_t": "No verses yet",
           "mem_empty_s": "Open any verse, tap Memorize, and it will show up here for daily review.",
           "mem_reveal": "Tap to reveal",
           "mem_again": "Again", "mem_good": "Good", "mem_easy": "Easy",
           "mem_reviewed": "Reviewed — next look {when}",
           "mem_next_look": "Next look: {when}",
           "mem_not_queued": "This verse is not in your memorization queue yet.",
           # v1.2 account security & data rights (fall back to English in the
           # other 11 chrome languages until they are retranslated)
           "recovery_code": "Recovery code",
           "recovery_code_sub": "Save this code somewhere safe. It is shown only once and it is required to reset a forgotten password.",
           "recovery_row_sub": "Show or replace the code that unlocks password reset",
           "forgot_hint_code": "Tip: the recovery code was shown when your account was created, and you can see it again under Profile.",
           "err_reset_failed": "Invalid email, recovery code or password — nothing was changed",
           "pw_change": "Change password",
           "pw_change_sub": "Confirm your current password, then set a new one",
           "current_password": "Current password",
           "pw_changed": "Password updated",
           "export_data": "Export my data",
           "export_data_sub": "Save bookmarks, notes, highlights and progress as JSON",
           "toast_exported": "Export saved to {path}",
           "sign_out_all": "Sign out of all devices",
           "sign_out_all_sub": "Revoke every active session",
           "sign_out_all_confirm": "You will be signed out on this device and everywhere else.",
           "delete_account": "Delete my account",
           "delete_account_sub": "Permanently erase this account and all its data",
           "delete_account_confirm": "This permanently deletes your bookmarks, notes, highlights, progress and donations. This cannot be undone.",
           "void_word": "Mark void",
           "tt_void_rec": "Mark this entry void (kept for audit)",
           "confirm_void_rec": "Mark donation void?",
           "confirm_void_rec_sub": "{sym}{amt} from {name} will be marked void and excluded from totals. The record stays in the ledger for audit.",
           "toast_rec_void": "Entry marked void",
           "err_generic": "Something went wrong — please try again",
           "copy": "Copy", "ok": "OK", "save_w": "Save",
           # v1.3 first-run setup wizard
           "ob_lang_t": "Choose your language",
           "ob_lang_d": "Read BibleVerse in the language you are most comfortable with.",
           "ob_lang_hint": "You can change this anytime in Settings. Scripture translations for your language can be added from Discover.",},
    "hi": {"home": "होम", "bible": "बाइबल", "discover": "खोजें", "library": "लाइब्रेरी",
           "profile": "प्रोफ़ाइल", "continue": "पढ़ना जारी रखें", "todays_verse": "आज का वचन",
           "streak": "पढ़ने का क्रम", "settings": "सेटिंग्स",
           "good_morning": "सुप्रभात", "good_afternoon": "नमस्कार",
           "good_evening": "शुभ संध्या", "devotional": "दैनिक भक्ति",
           "plans": "पठन योजनाएं", "topics": "विषय", "see_all": "सभी देखें",
           "read_today": "आज पढ़ें", "bookmarks": "बुकमार्क", "notes": "नोट्स",
           "highlights": "हाइलाइट्स", "history": "इतिहास", "statistics": "आंकड़े",
           "support": "BibleVerse का समर्थन करें", "help": "सहायता और समर्थन", "about": "BibleVerse के बारे में",
           "sign_out": "साइन आउट", "language": "भाषा", "chapters": "अध्याय",
           "parallel_sw": "समानांतर अनुवाद",
           "parallel_sub": "प्रत्येक वचन के नीचे अन्य अनुवाद दिखाएं (अधिकतम तीन)",
           "parallel_pick": "समानांतर संस्करण",
           "act_card": "वचन कार्ड", "act_card_sub": "छवि के रूप में साझा करें",
           "toast_card_saved": "वचन कार्ड सहेजा गया — {file}",
           "act_mem": "याद करें", "act_mem_sub": "कंठस्थ सूची में जोड़ें",
           "mem_added": "कंठस्थ सूची में जोड़ा गया",
           "mem_already": "यह वचन पहले से याद किया जा रहा है",
           "mem_removed": "कंठस्थ सूची से हटाया गया",
           "mem_remove": "कंठस्थ सूची से हटाएं",
           "memorize": "कंठस्थ करें", "memorize_sub": "सीखे जा रहे वचनों की समीक्षा करें",
           "mem_due_today": "आज देय", "mem_due_in": "{n} दिन में", "mem_tomorrow": "कल",
           "mem_level": "स्तर {n}", "mem_learning": "सीख रहे हैं", "mem_mastered": "पूर्ण",
           "mem_review_now": "समीक्षा के लिए तैयार",
           "mem_empty_t": "अभी कोई वचन नहीं",
           "mem_empty_s": "कोई भी वचन खोलें, याद करें पर टैप करें, और वह दैनिक समीक्षा के लिए यहाँ दिखेगा।",
           "mem_reveal": "देखने के लिए टैप करें",
           "mem_again": "फिर से", "mem_good": "अच्छा", "mem_easy": "आसान",
           "mem_reviewed": "समीक्षित — अगली बार {when}",
           "mem_next_look": "अगली बार: {when}",
           "mem_not_queued": "यह वचन अभी आपकी कंठस्थ कतार में नहीं है।",
           "recovery_code": "रिकवरी कोड",
           "recovery_code_sub": "इस कोड को सुरक्षित जगह सहेजें। यह केवल एक बार दिखता है और भूला हुआ पासवर्ड रीसेट करने के लिए आवश्यक है।",
           "recovery_row_sub": "पासवर्ड रीसेट अनलॉक करने वाला कोड दिखाएं या बदलें",
           "forgot_hint_code": "सुझाव: खाता बनाते समय रिकवरी कोड दिखाया गया था, और आप इसे प्रोफ़ाइल में फिर देख सकते हैं।",
           "err_reset_failed": "अमान्य ईमेल, रिकवरी कोड या पासवर्ड — कुछ भी नहीं बदला गया",
           "pw_change": "पासवर्ड बदलें",
           "pw_change_sub": "वर्तमान पासवर्ड की पुष्टि करें, फिर नया सेट करें",
           "current_password": "वर्तमान पासवर्ड",
           "pw_changed": "पासवर्ड अपडेट हो गया",
           "export_data": "मेरा डेटा एक्सपोर्ट करें",
           "export_data_sub": "बुकमार्क, नोट्स, हाइलाइट्स और प्रगति को JSON के रूप में सहेजें",
           "toast_exported": "एक्सपोर्ट {path} में सहेजा गया",
           "sign_out_all": "सभी डिवाइस से साइन आउट करें",
           "sign_out_all_sub": "सभी सक्रिय सत्र समाप्त करें",
           "sign_out_all_confirm": "आप इस डिवाइस और हर जगह से साइन आउट हो जाएंगे।",
           "delete_account": "मेरा खाता हटाएं",
           "delete_account_sub": "इस खाते और इसके सभी डेटा को स्थायी रूप से मिटाएं",
           "delete_account_confirm": "यह आपके बुकमार्क, नोट्स, हाइलाइट्स, प्रगति और दान को स्थायी रूप से हटा देगा। इसे पूर्ववत नहीं किया जा सकता।",
           "void_word": "अमान्य चिह्नित करें",
           "tt_void_rec": "इस प्रविष्टि को अमान्य चिह्नित करें (ऑडिट के लिए रखा गया)",
           "confirm_void_rec": "दान को अमान्य चिह्नित करें?",
           "confirm_void_rec_sub": "{name} का {sym}{amt} अमान्य चिह्नित किया जाएगा और कुल से बाहर रखा जाएगा। रिकॉर्ड ऑडिट के लिए लेज़र में रहेगा।",
           "toast_rec_void": "प्रविष्टि अमान्य चिह्नित की गई",
           "err_generic": "कुछ गलत हो गया — कृपया फिर प्रयास करें",
           "copy": "कॉपी करें", "ok": "ठीक है", "save_w": "सहेजें",
           "ob_lang_t": "अपनी भाषा चुनें",
           "ob_lang_d": "BibleVerse को उस भाषा में पढ़ें जिसमें आप सबसे अधिक सहज हैं।",
           "ob_lang_hint": "आप इसे सेटिंग्स में कभी भी बदल सकते हैं। आपकी भाषा के धर्मशास्त्र अनुवाद डिस्कवर से जोड़े जा सकते हैं।",},
    "mr": {"home": "होम", "bible": "बायबल", "discover": "शोधा", "library": "लायब्ररी",
           "profile": "प्रोफाइल", "continue": "वाचन सुरू ठेवा", "todays_verse": "आजचे वचन",
           "streak": "वाचन मालिका", "settings": "सेटिंग्ज",
           "good_morning": "सुप्रभात", "good_afternoon": "नमस्कार",
           "good_evening": "शुभ संध्या", "devotional": "दैनिक भक्ती",
           "plans": "वाचन योजना", "topics": "विषय", "see_all": "सर्व पहा",
           "read_today": "आज वाचा", "bookmarks": "बुकमार्क्स", "notes": "नोट्स",
           "highlights": "हायलाइट्स", "history": "इतिहास", "statistics": "आकडेवारी",
           "support": "BibleVerse ला पाठिंबा द्या", "help": "मदत आणि समर्थन", "about": "BibleVerse बद्दल",
           "sign_out": "साइन आउट", "language": "भाषा", "chapters": "अध्याय",
           "parallel_sw": "समांतर भाषांतर",
           "parallel_sub": "प्रत्येक वचनाखाली इतर भाषांतरे दाखवा (कमाल तीन)",
           "parallel_pick": "समांतर आवृत्ती",
           "act_card": "वचन कार्ड", "act_card_sub": "प्रतिमा म्हणून शेअर करा",
           "toast_card_saved": "वचन कार्ड जतन केले — {file}",
           "act_mem": "पाठ करा", "act_mem_sub": "पाठांतराच्या यादीत जोडा",
           "mem_added": "पाठांतराच्या यादीत जोडले",
           "mem_already": "हे वचन आधीच पाठ केले जात आहे",
           "mem_removed": "पाठांतराच्या यादीतून काढले",
           "mem_remove": "पाठांतराच्या यादीतून काढा",
           "memorize": "पाठ करा", "memorize_sub": "तुम्ही शिकत असलेल्या वचनांची उजळणी करा",
           "mem_due_today": "आज देय", "mem_due_in": "{n} दिवसांत", "mem_tomorrow": "उद्या",
           "mem_level": "स्तर {n}", "mem_learning": "शिकत आहे", "mem_mastered": "पूर्ण",
           "mem_review_now": "उजळणीसाठी तयार",
           "mem_empty_t": "अजून कोणतीही वचने नाहीत",
           "mem_empty_s": "कोणतेही वचन उघडा, पाठ करा वर टॅप करा, आणि ते दैनंदिन उजळणीसाठी येथे दिसेल.",
           "mem_reveal": "पाहण्यासाठी टॅप करा",
           "mem_again": "पुन्हा", "mem_good": "चांगले", "mem_easy": "सोपे",
           "mem_reviewed": "तपासले — पुढील वेळ {when}",
           "mem_next_look": "पुढील वेळ: {when}",
           "mem_not_queued": "हे वचन अद्याप तुमच्या पाठांतर रांगेत नाही.",
           "recovery_code": "रिकव्हरी कोड",
           "recovery_code_sub": "हा कोड सुरक्षित ठिकाणी जतन करा. तो फक्त एकदाच दिसतो आणि विसरलेला पासवर्ड रीसेट करण्यासाठी आवश्यक आहे.",
           "recovery_row_sub": "पासवर्ड रीसेट अनलॉक करणारा कोड दाखवा किंवा बदला",
           "forgot_hint_code": "टिप: खाते तयार करताना रिकव्हरी कोड दाखवला होता, आणि तुम्ही तो प्रोफाइलमध्ये पुन्हा पाहू शकता.",
           "err_reset_failed": "अवैध ईमेल, रिकव्हरी कोड किंवा पासवर्ड — काहीही बदललेले नाही",
           "pw_change": "पासवर्ड बदला",
           "pw_change_sub": "सध्याचा पासवर्ड तपासा, नंतर नवीन सेट करा",
           "current_password": "सध्याचा पासवर्ड",
           "pw_changed": "पासवर्ड अद्यतनित केला",
           "export_data": "माझा डेटा एक्सपोर्ट करा",
           "export_data_sub": "बुकमार्क्स, नोट्स, हायलाइट्स आणि प्रगती JSON म्हणून जतन करा",
           "toast_exported": "एक्सपोर्ट {path} येथे जतन केले",
           "sign_out_all": "सर्व डिव्हाइसवरून साइन आउट करा",
           "sign_out_all_sub": "सर्व सक्रिय सत्रे रद्द करा",
           "sign_out_all_confirm": "तुम्ही या डिव्हाइसवरून आणि इतर सर्व ठिकाणांहून साइन आउट व्हाल.",
           "delete_account": "माझे खाते हटवा",
           "delete_account_sub": "हे खाते आणि त्याचा सर्व डेटा कायमचा मिटवा",
           "delete_account_confirm": "हे तुमचे बुकमार्क्स, नोट्स, हायलाइट्स, प्रगती आणि देणग्या कायमच्या हटवेल. हे पूर्ववत करता येणार नाही.",
           "void_word": "रद्द चिन्हांकित करा",
           "tt_void_rec": "ही नोंद रद्द चिन्हांकित करा (ऑडिटसाठी ठेवली)",
           "confirm_void_rec": "देणगी रद्द चिन्हांकित करायची?",
           "confirm_void_rec_sub": "{name} कडील {sym}{amt} रद्द चिन्हांकित केले जाईल आणि एकूण रकमेतून वगळले जाईल. नोंद ऑडिटसाठी लेजरमध्ये राहील.",
           "toast_rec_void": "नोंद रद्द चिन्हांकित केली",
           "err_generic": "काहीतरी चूक झाली — कृपया पुन्हा प्रयत्न करा",
           "copy": "कॉपी करा", "ok": "ठीक आहे", "save_w": "जतन करा",
           "ob_lang_t": "तुमची भाषा निवडा",
           "ob_lang_d": "तुम्हाला सर्वात सोयीस्कर वाटणाऱ्या भाषेत BibleVerse वाचा.",
           "ob_lang_hint": "तुम्ही हे सेटिंग्जमध्ये कधीही बदलू शकता. तुमच्या भाषेतील धर्मग्रंथ भाषांतरे डिस्कवरवरून जोडता येतील.",},
    "bn": {"home": "হোম", "bible": "বাইবেল", "discover": "আবিষ্কার", "library": "লাইব্রেরি",
           "profile": "প্রোফাইল", "continue": "পড়া চালিয়ে যান", "todays_verse": "আজকের পদ",
           "streak": "পড়ার ধারা", "settings": "সেটিংস",
           "good_morning": "সুপ্রভাত", "good_afternoon": "শুভ অপরাহ্ন",
           "good_evening": "শুভ সন্ধ্যা", "devotional": "দৈনিক ভক্তি",
           "plans": "পড়ার পরিকল্পনা", "topics": "বিষয়সমূহ", "see_all": "সব দেখুন",
           "read_today": "আজ পড়ুন", "bookmarks": "বুকমার্ক", "notes": "নোটস",
           "highlights": "হাইলাইটস", "history": "ইতিহাস", "statistics": "পরিসংখ্যান",
           "support": "BibleVerse-কে সহায়তা করুন", "help": "সাহায্য ও সহায়তা", "about": "BibleVerse সম্পর্কে",
           "sign_out": "সাইন আউট", "language": "ভাষা", "chapters": "অধ্যায়",
           "parallel_sw": "সমান্তরাল অনুবাদ",
           "parallel_sub": "প্রতিটি পদের নিচে অন্যান্য অনুবাদ দেখান (সর্বোচ্চ তিনটি)",
           "parallel_pick": "সমান্তরাল সংস্করণ",
           "act_card": "পদ কার্ড", "act_card_sub": "ছবি হিসেবে শেয়ার করুন",
           "toast_card_saved": "পদ কার্ড সংরক্ষিত হয়েছে — {file}",
           "act_mem": "মুখস্থ করুন", "act_mem_sub": "মুখস্থ তালিকায় যোগ করুন",
           "mem_added": "মুখস্থ তালিকায় যোগ করা হয়েছে",
           "mem_already": "এই পদটি ইতিমধ্যে মুখস্থ করা হচ্ছে",
           "mem_removed": "মুখস্থ তালিকা থেকে সরানো হয়েছে",
           "mem_remove": "মুখস্থ তালিকা থেকে সরান",
           "memorize": "মুখস্থ করুন", "memorize_sub": "আপনি যে পদগুলো শিখছেন তা পর্যালোচনা করুন",
           "mem_due_today": "আজ নির্ধারিত", "mem_due_in": "{n} দিনে", "mem_tomorrow": "আগামীকাল",
           "mem_level": "স্তর {n}", "mem_learning": "শিখছেন", "mem_mastered": "আয়ত্ত",
           "mem_review_now": "পর্যালোচনার জন্য প্রস্তুত",
           "mem_empty_t": "এখনও কোনো পদ নেই",
           "mem_empty_s": "যেকোনো পদ খুলুন, মুখস্থ করুন-এ ট্যাপ করুন, এবং এটি দৈনিক পর্যালোচনার জন্য এখানে দেখা যাবে।",
           "mem_reveal": "দেখতে ট্যাপ করুন",
           "mem_again": "আবার", "mem_good": "ভালো", "mem_easy": "সহজ",
           "mem_reviewed": "পর্যালোচিত — পরবর্তী দেখা {when}",
           "mem_next_look": "পরবর্তী দেখা: {when}",
           "mem_not_queued": "এই পদটি এখনও আপনার মুখস্থ সারিতে নেই।",
           "recovery_code": "রিকভারি কোড",
           "recovery_code_sub": "এই কোডটি নিরাপদ স্থানে সংরক্ষণ করুন। এটি কেবল একবারই দেখানো হয় এবং ভুলে যাওয়া পাসওয়ার্ড রিসেট করতে এটি প্রয়োজন।",
           "recovery_row_sub": "পাসওয়ার্ড রিসেট আনলক করার কোড দেখান বা প্রতিস্থাপন করুন",
           "forgot_hint_code": "টিপস: অ্যাকাউন্ট তৈরি করার সময় রিকভারি কোড দেখানো হয়েছিল, এবং আপনি প্রোফাইলে এটি আবার দেখতে পারেন।",
           "err_reset_failed": "অবৈধ ইমেইল, রিকভারি কোড বা পাসওয়ার্ড — কিছুই পরিবর্তন হয়নি",
           "pw_change": "পাসওয়ার্ড পরিবর্তন করুন",
           "pw_change_sub": "বর্তমান পাসওয়ার্ড নিশ্চিত করুন, তারপর নতুনটি সেট করুন",
           "current_password": "বর্তমান পাসওয়ার্ড",
           "pw_changed": "পাসওয়ার্ড আপডেট হয়েছে",
           "export_data": "আমার ডেটা এক্সপোর্ট করুন",
           "export_data_sub": "বুকমার্ক, নোটস, হাইলাইটস এবং অগ্রগতি JSON হিসেবে সংরক্ষণ করুন",
           "toast_exported": "এক্সপোর্ট {path}-এ সংরক্ষিত হয়েছে",
           "sign_out_all": "সব ডিভাইস থেকে সাইন আউট করুন",
           "sign_out_all_sub": "সব সক্রিয় সেশন বাতিল করুন",
           "sign_out_all_confirm": "আপনি এই ডিভাইস এবং অন্য সব জায়গা থেকে সাইন আউট হয়ে যাবেন।",
           "delete_account": "আমার অ্যাকাউন্ট মুছুন",
           "delete_account_sub": "এই অ্যাকাউন্ট এবং এর সমস্ত ডেটা স্থায়ীভাবে মুছে ফেলুন",
           "delete_account_confirm": "এটি আপনার বুকমার্ক, নোটস, হাইলাইটস, অগ্রগতি এবং দান স্থায়ীভাবে মুছে ফেলবে। এটি পূর্বাবস্থায় ফেরানো যাবে না।",
           "void_word": "বাতিল চিহ্নিত করুন",
           "tt_void_rec": "এই এন্ট্রিটি বাতিল চিহ্নিত করুন (অডিটের জন্য রাখা হবে)",
           "confirm_void_rec": "দান বাতিল চিহ্নিত করবেন?",
           "confirm_void_rec_sub": "{name}-এর {sym}{amt} বাতিল চিহ্নিত করা হবে এবং মোট থেকে বাদ দেওয়া হবে। রেকর্ডটি অডিটের জন্য লেজারে থাকবে।",
           "toast_rec_void": "এন্ট্রি বাতিল চিহ্নিত হয়েছে",
           "err_generic": "কিছু ভুল হয়েছে — অনুগ্রহ করে আবার চেষ্টা করুন",
           "copy": "কপি", "ok": "ঠিক আছে", "save_w": "সংরক্ষণ",
           "ob_lang_t": "আপনার ভাষা বেছে নিন",
           "ob_lang_d": "আপনি যে ভাষায় সবচেয়ে স্বাচ্ছন্দ্যবোধ করেন সেই ভাষায় BibleVerse পড়ুন।",
           "ob_lang_hint": "আপনি সেটিংসে যেকোনো সময় এটি পরিবর্তন করতে পারেন। আপনার ভাষার ধর্মগ্রন্থ অনুবাদ ডিসকভার থেকে যোগ করা যেতে পারে।",},
    "gu": {"home": "હોમ", "bible": "બાઈબલ", "discover": "શોધો", "library": "લાઇબ્રેરી",
           "profile": "પ્રોફાઇલ", "continue": "વાંચન ચાલુ રાખો", "todays_verse": "આજની કલમ",
           "streak": "વાંચન શ્રેણી", "settings": "સેટિંગ્સ",
           "good_morning": "સુપ્રભાત", "good_afternoon": "નમસ્તે",
           "good_evening": "શુભ સંધ્યા", "devotional": "દૈનિક ભક્તિ",
           "plans": "વાંચન યોજનાઓ", "topics": "વિષયો", "see_all": "બધું જુઓ",
           "read_today": "આજે વાંચો", "bookmarks": "બુકમાર્ક્સ", "notes": "નોટ્સ",
           "highlights": "હાઇલાઇટ્સ", "history": "ઇતિહાસ", "statistics": "આંકડા",
           "support": "BibleVerse ને સમર્થન આપો", "help": "મદદ અને સપોર્ટ", "about": "BibleVerse વિશે",
           "sign_out": "સાઇન આઉટ", "language": "ભાષા", "chapters": "પ્રકરણો",
           "parallel_sw": "સમાંતર અનુવાદ",
           "parallel_sub": "દરેક કલમ નીચે અન્ય અનુવાદો બતાવો (મહત્તમ ત્રણ)",
           "parallel_pick": "સમાંતર આવૃત્તિ",
           "act_card": "કલમ કાર્ડ", "act_card_sub": "છબી તરીકે શેર કરો",
           "toast_card_saved": "કલમ કાર્ડ સાચવ્યું — {file}",
           "act_mem": "યાદ રાખો", "act_mem_sub": "કંઠસ્થ યાદીમાં ઉમેરો",
           "mem_added": "કંઠસ્થ યાદીમાં ઉમેર્યું",
           "mem_already": "આ કલમ પહેલેથી યાદ રાખવામાં આવી રહી છે",
           "mem_removed": "કંઠસ્થ યાદીમાંથી દૂર કર્યું",
           "mem_remove": "કંઠસ્થ યાદીમાંથી દૂર કરો",
           "memorize": "કંઠસ્થ કરો", "memorize_sub": "તમે શીખી રહ્યા છો તે કલમોની સમીક્ષા કરો",
           "mem_due_today": "આજે બાકી", "mem_due_in": "{n} દિવસમાં", "mem_tomorrow": "કાલે",
           "mem_level": "સ્તર {n}", "mem_learning": "શીખી રહ્યા છે", "mem_mastered": "પૂર્ણ",
           "mem_review_now": "સમીક્ષા માટે તૈયાર",
           "mem_empty_t": "હજુ સુધી કોઈ કલમ નથી",
           "mem_empty_s": "કોઈપણ કલમ ખોલો, યાદ રાખો પર ટેપ કરો, અને તે દૈનિક સમીક્ષા માટે અહીં દેખાશે.",
           "mem_reveal": "જોવા માટે ટેપ કરો",
           "mem_again": "ફરીથી", "mem_good": "સારું", "mem_easy": "સરળ",
           "mem_reviewed": "સમીક્ષા થઈ — આગળ {when}",
           "mem_next_look": "આગળ: {when}",
           "mem_not_queued": "આ કલમ હજુ તમારી કંઠસ્થ કતારમાં નથી.",
           "recovery_code": "રિકવરી કોડ",
           "recovery_code_sub": "આ કોડ સુરક્ષિત જગ્યાએ સાચવો. તે ફક્ત એક જ વાર દેખાય છે અને ભૂલાયેલો પાસવર્ડ રીસેટ કરવા માટે જરૂરી છે.",
           "recovery_row_sub": "પાસવર્ડ રીસેટ અનલૉક કરતો કોડ બતાવો અથવા બદલો",
           "forgot_hint_code": "ટીપ: એકાઉન્ટ બનાવતી વખતે રિકવરી કોડ બતાવવામાં આવ્યો હતો, અને તમે તે પ્રોફાઇલમાં ફરી જોઈ શકો છો.",
           "err_reset_failed": "અમાન્ય ઇમેઇલ, રિકવરી કોડ અથવા પાસવર્ડ — કંઈપણ બદલાયું નથી",
           "pw_change": "પાસવર્ડ બદલો",
           "pw_change_sub": "વર્તમાન પાસવર્ડની પુષ્ટિ કરો, પછી નવો સેટ કરો",
           "current_password": "વર્તમાન પાસવર્ડ",
           "pw_changed": "પાસવર્ડ અપડેટ થયો",
           "export_data": "મારો ડેટા એક્સપોર્ટ કરો",
           "export_data_sub": "બુકમાર્ક્સ, નોટ્સ, હાઇલાઇટ્સ અને પ્રગતિ JSON તરીકે સાચવો",
           "toast_exported": "એક્સપોર્ટ {path} માં સાચવ્યું",
           "sign_out_all": "બધા ડિવાઇસ પરથી સાઇન આઉટ કરો",
           "sign_out_all_sub": "બધા સક્રિય સત્રો રદ કરો",
           "sign_out_all_confirm": "તમે આ ડિવાઇસ અને અન્ય બધી જગ્યાએથી સાઇન આઉટ થઈ જશો.",
           "delete_account": "મારું એકાઉન્ટ ડિલીટ કરો",
           "delete_account_sub": "આ એકાઉન્ટ અને તેનો બધો ડેટા કાયમી ધોરણે ભૂંસી નાખો",
           "delete_account_confirm": "આ તમારા બુકમાર્ક્સ, નોટ્સ, હાઇલાઇટ્સ, પ્રગતિ અને દાનને કાયમી ધોરણે ડિલીટ કરશે. આ પૂર્વવત કરી શકાતું નથી.",
           "void_word": "રદ ચિહ્નિત કરો",
           "tt_void_rec": "આ એન્ટ્રીને રદ ચિહ્નિત કરો (ઓડિટ માટે રાખેલ)",
           "confirm_void_rec": "દાન રદ ચિહ્નિત કરવું છે?",
           "confirm_void_rec_sub": "{name} તરફથી {sym}{amt} રદ ચિહ્નિત કરવામાં આવશે અને કુલમાંથી બાકાત રાખવામાં આવશે. રેકોર્ડ ઓડિટ માટે લેજરમાં રહેશે.",
           "toast_rec_void": "એન્ટ્રી રદ ચિહ્નિત થઈ",
           "err_generic": "કંઈક ખોટું થયું — કૃપા કરીને ફરી પ્રયાસ કરો",
           "copy": "કૉપી", "ok": "બરાબર", "save_w": "સાચવો",
           "ob_lang_t": "તમારી ભાષા પસંદ કરો",
           "ob_lang_d": "તમને સૌથી વધુ અનુકૂળ હોય તે ભાષામાં BibleVerse વાંચો.",
           "ob_lang_hint": "તમે સેટિંગ્સમાં ગમે ત્યારે આ બદલી શકો છો. તમારી ભાષાના ધર્મગ્રંથ અનુવાદો ડિસ્કવરમાંથી ઉમેરી શકાય છે.",},
    "pa": {"home": "ਹੋਮ", "bible": "ਬਾਈਬਲ", "discover": "ਖੋਜੋ", "library": "ਲਾਇਬ੍ਰੇਰੀ",
           "profile": "ਪ੍ਰੋਫਾਈਲ", "continue": "ਪੜ੍ਹਨਾ ਜਾਰੀ ਰੱਖੋ", "todays_verse": "ਅੱਜ ਦੀ ਆਇਤ",
           "streak": "ਪੜ੍ਹਨ ਦੀ ਲੜੀ", "settings": "ਸੈਟਿੰਗਾਂ",
           "good_morning": "ਸੁਪ੍ਰਭਾਤ", "good_afternoon": "ਸਤਿ ਸ੍ਰੀ ਅਕਾਲ",
           "good_evening": "ਸ਼ੁਭ ਸ਼ਾਮ", "devotional": "ਰੋਜ਼ਾਨਾ ਭਗਤੀ",
           "plans": "ਪੜ੍ਹਨ ਦੀਆਂ ਯੋਜਨਾਵਾਂ", "topics": "ਵਿਸ਼ੇ", "see_all": "ਸਭ ਵੇਖੋ",
           "read_today": "ਅੱਜ ਪੜ੍ਹੋ", "bookmarks": "ਬੁੱਕਮਾਰਕ", "notes": "ਨੋਟਸ",
           "highlights": "ਹਾਈਲਾਈਟਸ", "history": "ਇਤਿਹਾਸ", "statistics": "ਅੰਕੜੇ",
           "support": "BibleVerse ਦਾ ਸਮਰਥਨ ਕਰੋ", "help": "ਮਦਦ ਅਤੇ ਸਮਰਥਨ", "about": "BibleVerse ਬਾਰੇ",
           "sign_out": "ਸਾਈਨ ਆਊਟ", "language": "ਭਾਸ਼ਾ", "chapters": "ਅਧਿਆਏ",
           "parallel_sw": "ਸਮਾਨਾਂਤਰ ਅਨੁਵਾਦ",
           "parallel_sub": "ਹਰੇਕ ਆਇਤ ਦੇ ਹੇਠਾਂ ਹੋਰ ਅਨੁਵਾਦ ਦਿਖਾਓ (ਵੱਧ ਤੋਂ ਵੱਧ ਤਿੰਨ)",
           "parallel_pick": "ਸਮਾਨਾਂਤਰ ਸੰਸਕਰਣ",
           "act_card": "ਆਇਤ ਕਾਰਡ", "act_card_sub": "ਚਿੱਤਰ ਵਜੋਂ ਸਾਂਝਾ ਕਰੋ",
           "toast_card_saved": "ਆਇਤ ਕਾਰਡ ਸੰਭਾਲਿਆ ਗਿਆ — {file}",
           "act_mem": "ਯਾਦ ਕਰੋ", "act_mem_sub": "ਯਾਦ ਰੱਖਣ ਵਾਲੀ ਸੂਚੀ ਵਿੱਚ ਸ਼ਾਮਲ ਕਰੋ",
           "mem_added": "ਯਾਦ ਰੱਖਣ ਵਾਲੀ ਸੂਚੀ ਵਿੱਚ ਸ਼ਾਮਲ ਕੀਤਾ ਗਿਆ",
           "mem_already": "ਇਹ ਆਇਤ ਪਹਿਲਾਂ ਹੀ ਯਾਦ ਕੀਤੀ ਜਾ ਰਹੀ ਹੈ",
           "mem_removed": "ਯਾਦ ਰੱਖਣ ਵਾਲੀ ਸੂਚੀ ਵਿੱਚੋਂ ਹਟਾਇਆ ਗਿਆ",
           "mem_remove": "ਯਾਦ ਰੱਖਣ ਵਾਲੀ ਸੂਚੀ ਵਿੱਚੋਂ ਹਟਾਓ",
           "memorize": "ਯਾਦ ਕਰੋ", "memorize_sub": "ਉਹਨਾਂ ਆਇਤਾਂ ਦੀ ਸਮੀਖਿਆ ਕਰੋ ਜੋ ਤੁਸੀਂ ਸਿੱਖ ਰਹੇ ਹੋ",
           "mem_due_today": "ਅੱਜ ਬਾਕੀ", "mem_due_in": "{n} ਦਿਨਾਂ ਵਿੱਚ", "mem_tomorrow": "ਕੱਲ੍ਹ",
           "mem_level": "ਪੱਧਰ {n}", "mem_learning": "ਸਿੱਖ ਰਹੇ ਹਨ", "mem_mastered": "ਮੁਹਾਰਤ",
           "mem_review_now": "ਸਮੀਖਿਆ ਲਈ ਤਿਆਰ",
           "mem_empty_t": "ਅਜੇ ਕੋਈ ਆਇਤ ਨਹੀਂ",
           "mem_empty_s": "ਕੋਈ ਵੀ ਆਇਤ ਖੋਲ੍ਹੋ, ਯਾਦ ਕਰੋ 'ਤੇ ਟੈਪ ਕਰੋ, ਅਤੇ ਇਹ ਰੋਜ਼ਾਨਾ ਸਮੀਖਿਆ ਲਈ ਇੱਥੇ ਦਿਖਾਈ ਦੇਵੇਗੀ।",
           "mem_reveal": "ਵੇਖਣ ਲਈ ਟੈਪ ਕਰੋ",
           "mem_again": "ਫਿਰ ਤੋਂ", "mem_good": "ਚੰਗਾ", "mem_easy": "ਸੌਖਾ",
           "mem_reviewed": "ਸਮੀਖਿਆ ਕੀਤੀ — ਅਗਲੀ ਵਾਰ {when}",
           "mem_next_look": "ਅਗਲੀ ਵਾਰ: {when}",
           "mem_not_queued": "ਇਹ ਆਇਤ ਅਜੇ ਤੁਹਾਡੀ ਯਾਦ ਕਤਾਰ ਵਿੱਚ ਨਹੀਂ ਹੈ।",
           "recovery_code": "ਰਿਕਵਰੀ ਕੋਡ",
           "recovery_code_sub": "ਇਸ ਕੋਡ ਨੂੰ ਸੁਰੱਖਿਅਤ ਥਾਂ 'ਤੇ ਸੰਭਾਲੋ। ਇਹ ਸਿਰਫ਼ ਇੱਕ ਵਾਰ ਦਿਖਾਇਆ ਜਾਂਦਾ ਹੈ ਅਤੇ ਭੁੱਲਿਆ ਪਾਸਵਰਡ ਰੀਸੈਟ ਕਰਨ ਲਈ ਜ਼ਰੂਰੀ ਹੈ।",
           "recovery_row_sub": "ਪਾਸਵਰਡ ਰੀਸੈਟ ਅਨਲੌਕ ਕਰਨ ਵਾਲਾ ਕੋਡ ਦਿਖਾਓ ਜਾਂ ਬਦਲੋ",
           "forgot_hint_code": "ਸੁਝਾਅ: ਖਾਤਾ ਬਣਾਉਣ ਵੇਲੇ ਰਿਕਵਰੀ ਕੋਡ ਦਿਖਾਇਆ ਗਿਆ ਸੀ, ਅਤੇ ਤੁਸੀਂ ਇਸਨੂੰ ਪ੍ਰੋਫਾਈਲ ਵਿੱਚ ਦੁਬਾਰਾ ਵੇਖ ਸਕਦੇ ਹੋ।",
           "err_reset_failed": "ਅਵੈਧ ਈਮੇਲ, ਰਿਕਵਰੀ ਕੋਡ ਜਾਂ ਪਾਸਵਰਡ — ਕੁਝ ਵੀ ਬਦਲਿਆ ਨਹੀਂ ਗਿਆ",
           "pw_change": "ਪਾਸਵਰਡ ਬਦਲੋ",
           "pw_change_sub": "ਮੌਜੂਦਾ ਪਾਸਵਰਡ ਦੀ ਪੁਸ਼ਟੀ ਕਰੋ, ਫਿਰ ਨਵਾਂ ਸੈੱਟ ਕਰੋ",
           "current_password": "ਮੌਜੂਦਾ ਪਾਸਵਰਡ",
           "pw_changed": "ਪਾਸਵਰਡ ਅੱਪਡੇਟ ਹੋ ਗਿਆ",
           "export_data": "ਮੇਰਾ ਡਾਟਾ ਐਕਸਪੋਰਟ ਕਰੋ",
           "export_data_sub": "ਬੁੱਕਮਾਰਕ, ਨੋਟਸ, ਹਾਈਲਾਈਟਸ ਅਤੇ ਤਰੱਕੀ JSON ਵਜੋਂ ਸੰਭਾਲੋ",
           "toast_exported": "ਐਕਸਪੋਰਟ {path} ਵਿੱਚ ਸੰਭਾਲਿਆ ਗਿਆ",
           "sign_out_all": "ਸਾਰੇ ਡਿਵਾਈਸਾਂ ਤੋਂ ਸਾਈਨ ਆਊਟ ਕਰੋ",
           "sign_out_all_sub": "ਸਾਰੇ ਸਰਗਰਮ ਸੈਸ਼ਨ ਰੱਦ ਕਰੋ",
           "sign_out_all_confirm": "ਤੁਸੀਂ ਇਸ ਡਿਵਾਈਸ ਅਤੇ ਹਰ ਥਾਂ ਤੋਂ ਸਾਈਨ ਆਊਟ ਹੋ ਜਾਵੋਗੇ।",
           "delete_account": "ਮੇਰਾ ਖਾਤਾ ਮਿਟਾਓ",
           "delete_account_sub": "ਇਸ ਖਾਤੇ ਅਤੇ ਇਸਦੇ ਸਾਰੇ ਡਾਟਾ ਨੂੰ ਪੱਕੇ ਤੌਰ 'ਤੇ ਮਿਟਾਓ",
           "delete_account_confirm": "ਇਹ ਤੁਹਾਡੇ ਬੁੱਕਮਾਰਕ, ਨੋਟਸ, ਹਾਈਲਾਈਟਸ, ਤਰੱਕੀ ਅਤੇ ਦਾਨ ਨੂੰ ਪੱਕੇ ਤੌਰ 'ਤੇ ਮਿਟਾ ਦੇਵੇਗਾ। ਇਸਨੂੰ ਵਾਪਸ ਨਹੀਂ ਕੀਤਾ ਜਾ ਸਕਦਾ।",
           "void_word": "ਰੱਦ ਮੰਨੋ",
           "tt_void_rec": "ਇਸ ਐਂਟਰੀ ਨੂੰ ਰੱਦ ਮੰਨੋ (ਆਡਿਟ ਲਈ ਰੱਖਿਆ ਗਿਆ)",
           "confirm_void_rec": "ਦਾਨ ਨੂੰ ਰੱਦ ਮੰਨਣਾ ਹੈ?",
           "confirm_void_rec_sub": "{name} ਵੱਲੋਂ {sym}{amt} ਰੱਦ ਮੰਨਿਆ ਜਾਵੇਗਾ ਅਤੇ ਕੁੱਲ ਵਿੱਚੋਂ ਬਾਹਰ ਰੱਖਿਆ ਜਾਵੇਗਾ। ਰਿਕਾਰਡ ਆਡਿਟ ਲਈ ਲੇਜਰ ਵਿੱਚ ਰਹੇਗਾ।",
           "toast_rec_void": "ਐਂਟਰੀ ਰੱਦ ਮੰਨੀ ਗਈ",
           "err_generic": "ਕੁਝ ਗਲਤ ਹੋ ਗਿਆ — ਕਿਰਪਾ ਕਰਕੇ ਦੁਬਾਰਾ ਕੋਸ਼ਿਸ਼ ਕਰੋ",
           "copy": "ਕਾਪੀ", "ok": "ਠੀਕ ਹੈ", "save_w": "ਸੰਭਾਲੋ",
           "ob_lang_t": "ਆਪਣੀ ਭਾਸ਼ਾ ਚੁਣੋ",
           "ob_lang_d": "BibleVerse ਨੂੰ ਉਸ ਭਾਸ਼ਾ ਵਿੱਚ ਪੜ੍ਹੋ ਜਿਸ ਵਿੱਚ ਤੁਸੀਂ ਸਭ ਤੋਂ ਵੱਧ ਸਹਿਜ ਹੋ।",
           "ob_lang_hint": "ਤੁਸੀਂ ਇਸਨੂੰ ਸੈਟਿੰਗਾਂ ਵਿੱਚ ਕਦੇ ਵੀ ਬਦਲ ਸਕਦੇ ਹੋ। ਤੁਹਾਡੀ ਭਾਸ਼ਾ ਦੇ ਧਰਮ-ਗ੍ਰੰਥ ਅਨੁਵਾਦ ਡਿਸਕਵਰ ਤੋਂ ਸ਼ਾਮਲ ਕੀਤੇ ਜਾ ਸਕਦੇ ਹਨ।",},
    "ta": {"home": "முகப்பு", "bible": "பைபிள்", "discover": "கண்டறிக", "library": "நூலகம்",
           "profile": "சுயவிவரம்", "continue": "தொடர்ந்து படிக்கவும்", "todays_verse": "இன்றைய வசனம்",
           "streak": "வாசிப்புத் தொடர்", "settings": "அமைப்புகள்",
           "good_morning": "காலை வணக்கம்", "good_afternoon": "மதிய வணக்கம்",
           "good_evening": "மாலை வணக்கம்", "devotional": "தினசரி பக்தி",
           "plans": "வாசிப்புத் திட்டங்கள்", "topics": "தலைப்புகள்", "see_all": "அனைத்தையும் காண்க",
           "read_today": "இன்று படியுங்கள்", "bookmarks": "புக்மார்க்குகள்", "notes": "குறிப்புகள்",
           "highlights": "சிறப்பம்சங்கள்", "history": "வரலாறு", "statistics": "புள்ளிவிவரங்கள்",
           "support": "BibleVerse-க்கு ஆதரவளிக்கவும்", "help": "உதவி & ஆதரவு", "about": "BibleVerse பற்றி",
           "sign_out": "வெளியேறு", "language": "மொழி", "chapters": "அதிகாரங்கள்",
           "parallel_sw": "இணை மொழிபெயர்ப்பு",
           "parallel_sub": "ஒவ்வொரு வசனத்தின் கீழும் பிற மொழிபெயர்ப்புகளைக் காட்டு (மூன்று வரை)",
           "parallel_pick": "இணை பதிப்பு",
           "act_card": "வசன அட்டை", "act_card_sub": "படமாகப் பகிரவும்",
           "toast_card_saved": "வசன அட்டை சேமிக்கப்பட்டது — {file}",
           "act_mem": "மனனம் செய்", "act_mem_sub": "மனனப் பட்டியலில் சேர்",
           "mem_added": "மனனப் பட்டியலில் சேர்க்கப்பட்டது",
           "mem_already": "இந்த வசனம் ஏற்கனவே மனனம் செய்யப்படுகிறது",
           "mem_removed": "மனனப் பட்டியலிலிருந்து நீக்கப்பட்டது",
           "mem_remove": "மனனப் பட்டியலிலிருந்து நீக்கு",
           "memorize": "மனனம் செய்", "memorize_sub": "நீங்கள் கற்கும் வசனங்களை மதிப்பாய்வு செய்யவும்",
           "mem_due_today": "இன்று உரியது", "mem_due_in": "{n} நாட்களில்", "mem_tomorrow": "நாளை",
           "mem_level": "நிலை {n}", "mem_learning": "கற்கிறது", "mem_mastered": "தேர்ச்சி",
           "mem_review_now": "மதிப்பாய்வுக்குத் தயார்",
           "mem_empty_t": "இன்னும் வசனங்கள் இல்லை",
           "mem_empty_s": "ஏதேனும் வசனத்தைத் திறந்து, மனனம் செய் என்பதைத் தட்டவும்; தினசரி மதிப்பாய்வுக்கு இங்கு தோன்றும்.",
           "mem_reveal": "காணத் தட்டவும்",
           "mem_again": "மீண்டும்", "mem_good": "நல்லது", "mem_easy": "எளிது",
           "mem_reviewed": "மதிப்பாய்வு செய்யப்பட்டது — அடுத்து {when}",
           "mem_next_look": "அடுத்து: {when}",
           "mem_not_queued": "இந்த வசனம் இன்னும் உங்கள் மனன வரிசையில் இல்லை.",
           "recovery_code": "மீட்புக் குறியீடு",
           "recovery_code_sub": "இந்தக் குறியீட்டைப் பாதுகாப்பான இடத்தில் சேமிக்கவும். இது ஒருமுறை மட்டுமே காட்டப்படும்; மறந்த கடவுச்சொல்லை மீட்டெடுக்க இது அவசியம்.",
           "recovery_row_sub": "கடவுச்சொல் மீட்டமைப்பைத் திறக்கும் குறியீட்டைக் காட்டு அல்லது மாற்று",
           "forgot_hint_code": "குறிப்பு: கணக்கு உருவாக்கப்பட்டபோது மீட்புக் குறியீடு காட்டப்பட்டது; சுயவிவரத்தில் மீண்டும் பார்க்கலாம்.",
           "err_reset_failed": "தவறான மின்னஞ்சல், மீட்புக் குறியீடு அல்லது கடவுச்சொல் — எதுவும் மாற்றப்படவில்லை",
           "pw_change": "கடவுச்சொல்லை மாற்று",
           "pw_change_sub": "தற்போதைய கடவுச்சொல்லை உறுதிசெய்து, புதியதை அமைக்கவும்",
           "current_password": "தற்போதைய கடவுச்சொல்",
           "pw_changed": "கடவுச்சொல் புதுப்பிக்கப்பட்டது",
           "export_data": "என் தரவை ஏற்றுமதி செய்",
           "export_data_sub": "புக்மார்க்குகள், குறிப்புகள், சிறப்பம்சங்கள் மற்றும் முன்னேற்றத்தை JSON ஆகச் சேமி",
           "toast_exported": "ஏற்றுமதி {path} இல் சேமிக்கப்பட்டது",
           "sign_out_all": "அனைத்துச் சாதனங்களிலிருந்தும் வெளியேறு",
           "sign_out_all_sub": "செயலில் உள்ள அனைத்து அமர்வுகளையும் ரத்து செய்",
           "sign_out_all_confirm": "நீங்கள் இந்தச் சாதனத்திலிருந்தும் மற்ற எல்லா இடங்களிலிருந்தும் வெளியேற்றப்படுவீர்கள்.",
           "delete_account": "என் கணக்கை நீக்கு",
           "delete_account_sub": "இந்தக் கணக்கையும் அதன் எல்லாத் தரவையும் நிரந்தரமாக அழி",
           "delete_account_confirm": "இது உங்கள் புக்மார்க்குகள், குறிப்புகள், சிறப்பம்சங்கள், முன்னேற்றம் மற்றும் நன்கொடைகளை நிரந்தரமாக நீக்கும். இதை மாற்ற முடியாது.",
           "void_word": "செல்லாதது எனக் குறி",
           "tt_void_rec": "இந்தப் பதிவைச் செல்லாதது எனக் குறி (தணிக்கைக்காக வைக்கப்படும்)",
           "confirm_void_rec": "நன்கொடையைச் செல்லாதது எனக் குறிக்கவா?",
           "confirm_void_rec_sub": "{name} வழங்கிய {sym}{amt} செல்லாதது எனக் குறிக்கப்பட்டு மொத்தத்திலிருந்து நீக்கப்படும். பதிவு தணிக்கைக்காகப் பேரேட்டில் இருக்கும்.",
           "toast_rec_void": "பதிவு செல்லாதது எனக் குறிக்கப்பட்டது",
           "err_generic": "ஏதோ தவறு நடந்துவிட்டது — மீண்டும் முயற்சிக்கவும்",
           "copy": "நகலெடு", "ok": "சரி", "save_w": "சேமி",
           "ob_lang_t": "உங்கள் மொழியைத் தேர்ந்தெடுக்கவும்",
           "ob_lang_d": "உங்களுக்கு மிகவும் வசதியான மொழியில் BibleVerse ஐப் படியுங்கள்.",
           "ob_lang_hint": "அமைப்புகளில் இதை எப்போது வேண்டுமானாலும் மாற்றலாம். உங்கள் மொழிக்கான வேத மொழிபெயர்ப்புகளை Discover இலிருந்து சேர்க்கலாம்.",},
    "te": {"home": "హోమ్", "bible": "బైబిల్", "discover": "అన్వేషించండి", "library": "లైబ్రరీ",
           "profile": "ప్రొఫైల్", "continue": "చదవడం కొనసాగించండి", "todays_verse": "నేటి వచనం",
           "streak": "పఠన వరుస", "settings": "సెట్టింగ్‌లు",
           "good_morning": "శుభోదయం", "good_afternoon": "శుభ మధ్యాహ్నం",
           "good_evening": "శుభ సాయంత్రం", "devotional": "రోజువారీ భక్తి",
           "plans": "పఠన ప్రణాళికలు", "topics": "అంశాలు", "see_all": "అన్నీ చూడండి",
           "read_today": "ఈరోజు చదవండి", "bookmarks": "బుక్‌మార్క్‌లు", "notes": "గమనికలు",
           "highlights": "హైలైట్‌లు", "history": "చరిత్ర", "statistics": "గణాంకాలు",
           "support": "BibleVerse కు మద్దతు ఇవ్వండి", "help": "సహాయం & మద్దతు", "about": "BibleVerse గురించి",
           "sign_out": "సైన్ అవుట్", "language": "భాష", "chapters": "అధ్యాయాలు",
           "parallel_sw": "సమాంతర అనువాదం",
           "parallel_sub": "ప్రతి వచనం కింద ఇతర అనువాదాలను చూపండి (మూడు వరకు)",
           "parallel_pick": "సమాంతర సంస్కరణ",
           "act_card": "వచన కార్డ్", "act_card_sub": "చిత్రంగా భాగస్వామ్యం చేయండి",
           "toast_card_saved": "వచన కార్డ్ సేవ్ చేయబడింది — {file}",
           "act_mem": "కంఠస్థం చేయండి", "act_mem_sub": "కంఠస్థ జాబితాలో చేర్చండి",
           "mem_added": "కంఠస్థ జాబితాలో చేర్చబడింది",
           "mem_already": "ఈ వచనం ఇప్పటికే కంఠస్థం చేయబడుతోంది",
           "mem_removed": "కంఠస్థ జాబితా నుండి తీసివేయబడింది",
           "mem_remove": "కంఠస్థ జాబితా నుండి తీసివేయండి",
           "memorize": "కంఠస్థం చేయండి", "memorize_sub": "మీరు నేర్చుకుంటున్న వచనాలను సమీక్షించండి",
           "mem_due_today": "ఈరోజు గడువు", "mem_due_in": "{n} రోజులలో", "mem_tomorrow": "రేపు",
           "mem_level": "స్థాయి {n}", "mem_learning": "నేర్చుకుంటున్నారు", "mem_mastered": "ప్రావీణ్యం",
           "mem_review_now": "సమీక్షకు సిద్ధం",
           "mem_empty_t": "ఇంకా వచనాలు లేవు",
           "mem_empty_s": "ఏదైనా వచనాన్ని తెరిచి, కంఠస్థం చేయండి నొక్కండి; రోజువారీ సమీక్ష కోసం ఇక్కడ కనిపిస్తుంది.",
           "mem_reveal": "చూడటానికి నొక్కండి",
           "mem_again": "మళ్ళీ", "mem_good": "మంచిది", "mem_easy": "సులభం",
           "mem_reviewed": "సమీక్షించబడింది — తదుపరిసారి {when}",
           "mem_next_look": "తదుపరిసారి: {when}",
           "mem_not_queued": "ఈ వచనం ఇంకా మీ కంఠస్థ క్యూలో లేదు.",
           "recovery_code": "రికవరీ కోడ్",
           "recovery_code_sub": "ఈ కోడ్‌ను సురక్షిత ప్రదేశంలో సేవ్ చేయండి. ఇది ఒక్కసారి మాత్రమే కనిపిస్తుంది; మర్చిపోయిన పాస్‌వర్డ్ రీసెట్ చేయడానికి ఇది అవసరం.",
           "recovery_row_sub": "పాస్‌వర్డ్ రీసెట్‌ను అన్‌లాక్ చేసే కోడ్‌ను చూపండి లేదా మార్చండి",
           "forgot_hint_code": "సూచన: ఖాతా సృష్టించినప్పుడు రికవరీ కోడ్ చూపబడింది, ప్రొఫైల్‌లో మళ్ళీ చూడవచ్చు.",
           "err_reset_failed": "చెల్లని ఇమెయిల్, రికవరీ కోడ్ లేదా పాస్‌వర్డ్ — ఏదీ మార్చబడలేదు",
           "pw_change": "పాస్‌వర్డ్ మార్చండి",
           "pw_change_sub": "ప్రస్తుత పాస్‌వర్డ్‌ను నిర్ధారించి, కొత్తదాన్ని సెట్ చేయండి",
           "current_password": "ప్రస్తుత పాస్‌వర్డ్",
           "pw_changed": "పాస్‌వర్డ్ నవీకరించబడింది",
           "export_data": "నా డేటాను ఎగుమతి చేయండి",
           "export_data_sub": "బుక్‌మార్క్‌లు, గమనికలు, హైలైట్‌లు మరియు పురోగతిని JSON గా సేవ్ చేయండి",
           "toast_exported": "ఎగుమతి {path} లో సేవ్ చేయబడింది",
           "sign_out_all": "అన్ని పరికరాల నుండి సైన్ అవుట్ చేయండి",
           "sign_out_all_sub": "క్రియాశీల సెషన్‌లన్నింటినీ రద్దు చేయండి",
           "sign_out_all_confirm": "మీరు ఈ పరికరం మరియు ఇతర అన్ని చోట్ల నుండి సైన్ అవుట్ అవుతారు.",
           "delete_account": "నా ఖాతాను తొలగించండి",
           "delete_account_sub": "ఈ ఖాతాను మరియు దాని డేటా మొత్తాన్ని శాశ్వతంగా తొలగించండి",
           "delete_account_confirm": "ఇది మీ బుక్‌మార్క్‌లు, గమనికలు, హైలైట్‌లు, పురోగతి మరియు విరాళాలను శాశ్వతంగా తొలగిస్తుంది. దీన్ని రద్దు చేయలేరు.",
           "void_word": "రద్దుగా గుర్తించండి",
           "tt_void_rec": "ఈ ఎంట్రీని రద్దుగా గుర్తించండి (ఆడిట్ కోసం ఉంచబడుతుంది)",
           "confirm_void_rec": "విరాళాన్ని రద్దుగా గుర్తించాలా?",
           "confirm_void_rec_sub": "{name} నుండి {sym}{amt} రద్దుగా గుర్తించబడి మొత్తాల నుండి మినహాయించబడుతుంది. రికార్డ్ ఆడిట్ కోసం లెడ్జర్‌లో ఉంటుంది.",
           "toast_rec_void": "ఎంట్రీ రద్దుగా గుర్తించబడింది",
           "err_generic": "ఏదో తప్పు జరిగింది — దయచేసి మళ్ళీ ప్రయత్నించండి",
           "copy": "కాపీ", "ok": "సరే", "save_w": "సేవ్",
           "ob_lang_t": "మీ భాషను ఎంచుకోండి",
           "ob_lang_d": "మీకు అత్యంత సౌకర్యవంతంగా ఉన్న భాషలో BibleVerse చదవండి.",
           "ob_lang_hint": "దీన్ని సెట్టింగ్‌లలో ఎప్పుడైనా మార్చవచ్చు. మీ భాషకు సంబంధించిన లేఖన అనువాదాలను Discover నుండి జోడించవచ్చు.",},
    "kn": {"home": "ಮುಖಪುಟ", "bible": "ಬೈಬಲ್", "discover": "ಅನ್ವೇಷಿಸಿ", "library": "ಲೈಬ್ರರಿ",
           "profile": "ಪ್ರೊಫೈಲ್", "continue": "ಓದುವುದನ್ನು ಮುಂದುವರಿಸಿ", "todays_verse": "ಇಂದಿನ ವಚನ",
           "streak": "ಓದುವ ಸರಣಿ", "settings": "ಸೆಟ್ಟಿಂಗ್‌ಗಳು",
           "good_morning": "ಶುಭೋದಯ", "good_afternoon": "ಶುಭ ಮಧ್ಯಾಹ್ನ",
           "good_evening": "ಶುಭ ಸಂಜೆ", "devotional": "ದೈನಂದಿನ ಭಕ್ತಿ",
           "plans": "ಓದುವ ಯೋಜನೆಗಳು", "topics": "ವಿಷಯಗಳು", "see_all": "ಎಲ್ಲವನ್ನೂ ನೋಡಿ",
           "read_today": "ಇಂದು ಓದಿ", "bookmarks": "ಬುಕ್‌ಮಾರ್ಕ್‌ಗಳು", "notes": "ಟಿಪ್ಪಣಿಗಳು",
           "highlights": "ಹೈಲೈಟ್‌ಗಳು", "history": "ಇತಿಹಾಸ", "statistics": "ಅಂಕಿಅಂಶಗಳು",
           "support": "BibleVerse ಗೆ ಬೆಂಬಲ ನೀಡಿ", "help": "ಸಹಾಯ ಮತ್ತು ಬೆಂಬಲ", "about": "BibleVerse ಬಗ್ಗೆ",
           "sign_out": "ಸೈನ್ ಔಟ್", "language": "ಭಾಷೆ", "chapters": "ಅಧ್ಯಾಯಗಳು",
           "parallel_sw": "ಸಮಾನಾಂತರ ಅನುವಾದ",
           "parallel_sub": "ಪ್ರತಿ ವಚನದ ಕೆಳಗೆ ಇತರ ಅನುವಾದಗಳನ್ನು ತೋರಿಸಿ (ಮೂರರವರೆಗೆ)",
           "parallel_pick": "ಸಮಾನಾಂತರ ಆವೃತ್ತಿ",
           "act_card": "ವಚನ ಕಾರ್ಡ್", "act_card_sub": "ಚಿತ್ರವಾಗಿ ಹಂಚಿಕೊಳ್ಳಿ",
           "toast_card_saved": "ವಚನ ಕಾರ್ಡ್ ಉಳಿಸಲಾಗಿದೆ — {file}",
           "act_mem": "ಕಂಠಪಾಠ ಮಾಡಿ", "act_mem_sub": "ಕಂಠಪಾಠ ಪಟ್ಟಿಗೆ ಸೇರಿಸಿ",
           "mem_added": "ಕಂಠಪಾಠ ಪಟ್ಟಿಗೆ ಸೇರಿಸಲಾಗಿದೆ",
           "mem_already": "ಈ ವಚನವನ್ನು ಈಗಾಗಲೇ ಕಂಠಪಾಠ ಮಾಡಲಾಗುತ್ತಿದೆ",
           "mem_removed": "ಕಂಠಪಾಠ ಪಟ್ಟಿಯಿಂದ ತೆಗೆದುಹಾಕಲಾಗಿದೆ",
           "mem_remove": "ಕಂಠಪಾಠ ಪಟ್ಟಿಯಿಂದ ತೆಗೆದುಹಾಕಿ",
           "memorize": "ಕಂಠಪಾಠ ಮಾಡಿ", "memorize_sub": "ನೀವು ಕಲಿಯುತ್ತಿರುವ ವಚನಗಳನ್ನು ಪರಿಶೀಲಿಸಿ",
           "mem_due_today": "ಇಂದು ಬಾಕಿ", "mem_due_in": "{n} ದಿನಗಳಲ್ಲಿ", "mem_tomorrow": "ನಾಳೆ",
           "mem_level": "ಹಂತ {n}", "mem_learning": "ಕಲಿಯುತ್ತಿದ್ದಾರೆ", "mem_mastered": "ಪ್ರಾವೀಣ್ಯ",
           "mem_review_now": "ಪರಿಶೀಲನೆಗೆ ಸಿದ್ಧ",
           "mem_empty_t": "ಇನ್ನೂ ಯಾವುದೇ ವಚನಗಳಿಲ್ಲ",
           "mem_empty_s": "ಯಾವುದೇ ವಚನವನ್ನು ತೆರೆಯಿರಿ, ಕಂಠಪಾಠ ಮಾಡಿ ಟ್ಯಾಪ್ ಮಾಡಿ, ಅದು ದೈನಂದಿನ ಪರಿಶೀಲನೆಗೆ ಇಲ್ಲಿ ಕಾಣಿಸುತ್ತದೆ.",
           "mem_reveal": "ನೋಡಲು ಟ್ಯಾಪ್ ಮಾಡಿ",
           "mem_again": "ಮತ್ತೆ", "mem_good": "ಒಳ್ಳೆಯದು", "mem_easy": "ಸುಲಭ",
           "mem_reviewed": "ಪರಿಶೀಲಿಸಲಾಗಿದೆ — ಮುಂದೆ {when}",
           "mem_next_look": "ಮುಂದೆ: {when}",
           "mem_not_queued": "ಈ ವಚನವು ಇನ್ನೂ ನಿಮ್ಮ ಕಂಠಪಾಠ ಸರದಿಯಲ್ಲಿಲ್ಲ.",
           "recovery_code": "ರಿಕವರಿ ಕೋಡ್",
           "recovery_code_sub": "ಈ ಕೋಡ್ ಅನ್ನು ಸುರಕ್ಷಿತ ಸ್ಥಳದಲ್ಲಿ ಉಳಿಸಿ. ಇದು ಒಮ್ಮೆ ಮಾತ್ರ ಕಾಣಿಸುತ್ತದೆ; ಮರೆತ ಪಾಸ್‌ವರ್ಡ್ ಮರುಹೊಂದಿಸಲು ಇದು ಅಗತ್ಯ.",
           "recovery_row_sub": "ಪಾಸ್‌ವರ್ಡ್ ಮರುಹೊಂದಿಸುವಿಕೆಯನ್ನು ಅನ್‌ಲಾಕ್ ಮಾಡುವ ಕೋಡ್ ತೋರಿಸಿ ಅಥವಾ ಬದಲಾಯಿಸಿ",
           "forgot_hint_code": "ಸಲಹೆ: ಖಾತೆ ರಚಿಸಿದಾಗ ರಿಕವರಿ ಕೋಡ್ ತೋರಿಸಲಾಗಿತ್ತು, ಪ್ರೊಫೈಲ್‌ನಲ್ಲಿ ಮತ್ತೆ ನೋಡಬಹುದು.",
           "err_reset_failed": "ಅಮಾನ್ಯ ಇಮೇಲ್, ರಿಕವರಿ ಕೋಡ್ ಅಥವಾ ಪಾಸ್‌ವರ್ಡ್ — ಏನೂ ಬದಲಾಗಿಲ್ಲ",
           "pw_change": "ಪಾಸ್‌ವರ್ಡ್ ಬದಲಾಯಿಸಿ",
           "pw_change_sub": "ಪ್ರಸ್ತುತ ಪಾಸ್‌ವರ್ಡ್ ದೃಢೀಕರಿಸಿ, ನಂತರ ಹೊಸದನ್ನು ಹೊಂದಿಸಿ",
           "current_password": "ಪ್ರಸ್ತುತ ಪಾಸ್‌ವರ್ಡ್",
           "pw_changed": "ಪಾಸ್‌ವರ್ಡ್ ನವೀಕರಿಸಲಾಗಿದೆ",
           "export_data": "ನನ್ನ ಡೇಟಾ ರಫ್ತು ಮಾಡಿ",
           "export_data_sub": "ಬುಕ್‌ಮಾರ್ಕ್‌ಗಳು, ಟಿಪ್ಪಣಿಗಳು, ಹೈಲೈಟ್‌ಗಳು ಮತ್ತು ಪ್ರಗತಿಯನ್ನು JSON ಆಗಿ ಉಳಿಸಿ",
           "toast_exported": "ರಫ್ತು {path} ಗೆ ಉಳಿಸಲಾಗಿದೆ",
           "sign_out_all": "ಎಲ್ಲಾ ಸಾಧನಗಳಿಂದ ಸೈನ್ ಔಟ್ ಮಾಡಿ",
           "sign_out_all_sub": "ಎಲ್ಲಾ ಸಕ್ರಿಯ ಸೆಷನ್‌ಗಳನ್ನು ರದ್ದುಗೊಳಿಸಿ",
           "sign_out_all_confirm": "ನೀವು ಈ ಸಾಧನ ಮತ್ತು ಇತರ ಎಲ್ಲಾ ಸ್ಥಳಗಳಿಂದ ಸೈನ್ ಔಟ್ ಆಗುತ್ತೀರಿ.",
           "delete_account": "ನನ್ನ ಖಾತೆ ಅಳಿಸಿ",
           "delete_account_sub": "ಈ ಖಾತೆ ಮತ್ತು ಅದರ ಎಲ್ಲಾ ಡೇಟಾವನ್ನು ಶಾಶ್ವತವಾಗಿ ಅಳಿಸಿ",
           "delete_account_confirm": "ಇದು ನಿಮ್ಮ ಬುಕ್‌ಮಾರ್ಕ್‌ಗಳು, ಟಿಪ್ಪಣಿಗಳು, ಹೈಲೈಟ್‌ಗಳು, ಪ್ರಗತಿ ಮತ್ತು ದೇಣಿಗೆಗಳನ್ನು ಶಾಶ್ವತವಾಗಿ ಅಳಿಸುತ್ತದೆ. ಇದನ್ನು ಹಿಂತಿರುಗಿಸಲು ಸಾಧ್ಯವಿಲ್ಲ.",
           "void_word": "ರದ್ದು ಎಂದು ಗುರುತಿಸಿ",
           "tt_void_rec": "ಈ ನಮೂದನ್ನು ರದ್ದು ಎಂದು ಗುರುತಿಸಿ (ಆಡಿಟ್‌ಗಾಗಿ ಇಡಲಾಗುತ್ತದೆ)",
           "confirm_void_rec": "ದೇಣಿಗೆಯನ್ನು ರದ್ದು ಎಂದು ಗುರುತಿಸಬೇಕೇ?",
           "confirm_void_rec_sub": "{name} ಅವರಿಂದ {sym}{amt} ರದ್ದು ಎಂದು ಗುರುತಿಸಲಾಗುತ್ತದೆ ಮತ್ತು ಒಟ್ಟು ಮೊತ್ತದಿಂದ ಹೊರಗಿಡಲಾಗುತ್ತದೆ. ದಾಖಲೆಯು ಆಡಿಟ್‌ಗಾಗಿ ಲೆಡ್ಜರ್‌ನಲ್ಲಿರುತ್ತದೆ.",
           "toast_rec_void": "ನಮೂದನ್ನು ರದ್ದು ಎಂದು ಗುರುತಿಸಲಾಗಿದೆ",
           "err_generic": "ಏನೋ ತಪ್ಪಾಗಿದೆ — ದಯವಿಟ್ಟು ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ",
           "copy": "ನಕಲಿಸಿ", "ok": "ಸರಿ", "save_w": "ಉಳಿಸಿ",
           "ob_lang_t": "ನಿಮ್ಮ ಭಾಷೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ",
           "ob_lang_d": "ನಿಮಗೆ ಅತ್ಯಂತ ಅನುಕೂಲಕರವಾದ ಭಾಷೆಯಲ್ಲಿ BibleVerse ಓದಿ.",
           "ob_lang_hint": "ಇದನ್ನು ಸೆಟ್ಟಿಂಗ್‌ಗಳಲ್ಲಿ ಯಾವಾಗ ಬೇಕಾದರೂ ಬದಲಾಯಿಸಬಹುದು. ನಿಮ್ಮ ಭಾಷೆಯ ಧರ್ಮಗ್ರಂಥ ಅನುವಾದಗಳನ್ನು Discover ನಿಂದ ಸೇರಿಸಬಹುದು.",},
    "ml": {"home": "ഹോം", "bible": "ബൈബിൾ", "discover": "കണ്ടെത്തുക", "library": "ലൈബ്രറി",
           "profile": "പ്രൊഫൈൽ", "continue": "വായന തുടരുക", "todays_verse": "ഇന്നത്തെ വാക്യം",
           "streak": "വായനാ പരമ്പര", "settings": "ക്രമീകരണങ്ങൾ",
           "good_morning": "സുപ്രഭാതം", "good_afternoon": "ശുഭ ഉച്ച",
           "good_evening": "ശുഭ സന്ധ്യ", "devotional": "ദൈനംദിന ഭക്തി",
           "plans": "വായനാ പദ്ധതികൾ", "topics": "വിഷയങ്ങൾ", "see_all": "എല്ലാം കാണുക",
           "read_today": "ഇന്ന് വായിക്കുക", "bookmarks": "ബുക്ക്മാർക്കുകൾ", "notes": "കുറിപ്പുകൾ",
           "highlights": "ഹൈലൈറ്റുകൾ", "history": "ചരിത്രം", "statistics": "സ്ഥിതിവിവരക്കണക്കുകൾ",
           "support": "BibleVerse-നെ പിന്തുണയ്ക്കുക", "help": "സഹായവും പിന്തുണയും", "about": "BibleVerse കുറിച്ച്",
           "sign_out": "സൈൻ ഔട്ട്", "language": "ഭാഷ", "chapters": "അധ്യായങ്ങൾ",
           "parallel_sw": "സമാന്തര വിവർത്തനം",
           "parallel_sub": "ഓരോ വാക്യത്തിനും താഴെ മറ്റ് വിവർത്തനങ്ങൾ കാണിക്കുക (മൂന്നെണ്ണം വരെ)",
           "parallel_pick": "സമാന്തര പതിപ്പ്",
           "act_card": "വാക്യ കാർഡ്", "act_card_sub": "ചിത്രമായി പങ്കിടുക",
           "toast_card_saved": "വാക്യ കാർഡ് സേവ് ചെയ്തു — {file}",
           "act_mem": "കണ്ഠസ്ഥമാക്കുക", "act_mem_sub": "കണ്ഠസ്ഥ പട്ടികയിൽ ചേർക്കുക",
           "mem_added": "കണ്ഠസ്ഥ പട്ടികയിൽ ചേർത്തു",
           "mem_already": "ഈ വാക്യം ഇതിനകം കണ്ഠസ്ഥമാക്കുന്നുണ്ട്",
           "mem_removed": "കണ്ഠസ്ഥ പട്ടികയിൽ നിന്ന് നീക്കം ചെയ്തു",
           "mem_remove": "കണ്ഠസ്ഥ പട്ടികയിൽ നിന്ന് നീക്കം ചെയ്യുക",
           "memorize": "കണ്ഠസ്ഥമാക്കുക", "memorize_sub": "നിങ്ങൾ പഠിക്കുന്ന വാക്യങ്ങൾ അവലോകനം ചെയ്യുക",
           "mem_due_today": "ഇന്ന് ബാക്കി", "mem_due_in": "{n} ദിവസത്തിനുള്ളിൽ", "mem_tomorrow": "നാളെ",
           "mem_level": "ലെവൽ {n}", "mem_learning": "പഠിക്കുന്നു", "mem_mastered": "പ്രാവീണ്യം",
           "mem_review_now": "അവലോകനത്തിന് തയ്യാറാണ്",
           "mem_empty_t": "വാക്യങ്ങളൊന്നുമില്ല",
           "mem_empty_s": "ഏതെങ്കിലും വാക്യം തുറന്ന് കണ്ഠസ്ഥമാക്കുക ടാപ്പ് ചെയ്യുക; ദൈനംദിന അവലോകനത്തിനായി ഇവിടെ കാണാം.",
           "mem_reveal": "കാണാൻ ടാപ്പ് ചെയ്യുക",
           "mem_again": "വീണ്ടും", "mem_good": "നല്ലത്", "mem_easy": "എളുപ്പം",
           "mem_reviewed": "അവലോകനം ചെയ്തു — അടുത്തത് {when}",
           "mem_next_look": "അടുത്തത്: {when}",
           "mem_not_queued": "ഈ വാക്യം ഇതുവരെ നിങ്ങളുടെ കണ്ഠസ്ഥ ക്യൂവിൽ ഇല്ല.",
           "recovery_code": "റിക്കവറി കോഡ്",
           "recovery_code_sub": "ഈ കോഡ് സുരക്ഷിതമായി സൂക്ഷിക്കുക. ഇത് ഒരിക്കൽ മാത്രമേ കാണിക്കൂ; മറന്നുപോയ പാസ്‌വേഡ് റീസെറ്റ് ചെയ്യാൻ ഇത് ആവശ്യമാണ്.",
           "recovery_row_sub": "പാസ്‌വേഡ് റീസെറ്റ് അൺലോക്ക് ചെയ്യുന്ന കോഡ് കാണിക്കുക അല്ലെങ്കിൽ മാറ്റുക",
           "forgot_hint_code": "സൂചന: അക്കൗണ്ട് സൃഷ്ടിച്ചപ്പോൾ റിക്കവറി കോഡ് കാണിച്ചിരുന്നു, പ്രൊഫൈലിൽ വീണ്ടും കാണാം.",
           "err_reset_failed": "അസാധുവായ ഇമെയിൽ, റിക്കവറി കോഡ് അല്ലെങ്കിൽ പാസ്‌വേഡ് — ഒന്നും മാറ്റിയിട്ടില്ല",
           "pw_change": "പാസ്‌വേഡ് മാറ്റുക",
           "pw_change_sub": "നിലവിലുള്ള പാസ്‌വേഡ് സ്ഥിരീകരിച്ച് പുതിയത് സജ്ജമാക്കുക",
           "current_password": "നിലവിലുള്ള പാസ്‌വേഡ്",
           "pw_changed": "പാസ്‌വേഡ് അപ്ഡേറ്റ് ചെയ്തു",
           "export_data": "എന്റെ ഡാറ്റ എക്സ്പോർട്ട് ചെയ്യുക",
           "export_data_sub": "ബുക്ക്മാർക്കുകൾ, കുറിപ്പുകൾ, ഹൈലൈറ്റുകൾ, പുരോഗതി എന്നിവ JSON ആയി സേവ് ചെയ്യുക",
           "toast_exported": "എക്സ്പോർട്ട് {path} എന്നതിൽ സേവ് ചെയ്തു",
           "sign_out_all": "എല്ലാ ഉപകരണങ്ങളിൽ നിന്നും സൈൻ ഔട്ട് ചെയ്യുക",
           "sign_out_all_sub": "സജീവമായ എല്ലാ സെഷനുകളും റദ്ദാക്കുക",
           "sign_out_all_confirm": "ഈ ഉപകരണത്തിൽ നിന്നും മറ്റെല്ലായിടത്തു നിന്നും നിങ്ങൾ സൈൻ ഔട്ട് ചെയ്യപ്പെടും.",
           "delete_account": "എന്റെ അക്കൗണ്ട് ഇല്ലാതാക്കുക",
           "delete_account_sub": "ഈ അക്കൗണ്ടും അതിന്റെ എല്ലാ ഡാറ്റയും സ്ഥിരമായി മായ്ക്കുക",
           "delete_account_confirm": "ഇത് നിങ്ങളുടെ ബുക്ക്മാർക്കുകൾ, കുറിപ്പുകൾ, ഹൈലൈറ്റുകൾ, പുരോഗതി, സംഭാവനകൾ എന്നിവ സ്ഥിരമായി ഇല്ലാതാക്കും. ഇത് പഴയപടിയാക്കാൻ കഴിയില്ല.",
           "void_word": "അസാധുവായി അടയാളപ്പെടുത്തുക",
           "tt_void_rec": "ഈ എൻട്രി അസാധുവായി അടയാളപ്പെടുത്തുക (ഓഡിറ്റിനായി സൂക്ഷിക്കും)",
           "confirm_void_rec": "സംഭാവന അസാധുവായി അടയാളപ്പെടുത്തണോ?",
           "confirm_void_rec_sub": "{name} നൽകിയ {sym}{amt} അസാധുവായി അടയാളപ്പെടുത്തുകയും ആകെത്തുകയിൽ നിന്ന് ഒഴിവാക്കുകയും ചെയ്യും. ഓഡിറ്റിനായി രേഖ ലെഡ്ജറിൽ നിലനിൽക്കും.",
           "toast_rec_void": "എൻട്രി അസാധുവായി അടയാളപ്പെടുത്തി",
           "err_generic": "എന്തോ കുഴപ്പം സംഭവിച്ചു — ദയവായി വീണ്ടും ശ്രമിക്കുക",
           "copy": "കോപ്പി", "ok": "ശരി", "save_w": "സേവ്",
           "ob_lang_t": "നിങ്ങളുടെ ഭാഷ തിരഞ്ഞെടുക്കുക",
           "ob_lang_d": "നിങ്ങൾക്ക് ഏറ്റവും സൗകര്യപ്രദമായ ഭാഷയിൽ BibleVerse വായിക്കുക.",
           "ob_lang_hint": "ക്രമീകരണങ്ങളിൽ എപ്പോൾ വേണമെങ്കിലും ഇത് മാറ്റാം. നിങ്ങളുടെ ഭാഷയിലുള്ള വേദപുസ്തക വിവർത്തനങ്ങൾ Discover-ൽ നിന്ന് ചേർക്കാം.",},
    "grt": {"home": "Nok", "bible": "Sastro", "discover": "Am·sandia", "library": "Kitap",
           "profile": "Ang·a", "continue": "Poraiangkubo", "todays_verse": "DA·ALNI POD",
           "streak": "Poraiani chin", "settings": "Settings",
           "good_morning": "Pring nam", "good_afternoon": "Sal nam",
           "good_evening": "Wal nam", "devotional": "Salantini olakkiani",
           "plans": "Poraiani plan", "topics": "Katta Bichongrang", "see_all": "Pilakkon nibo",
           "read_today": "Da·o poraibo", "bookmarks": "Chin Donrang", "notes": "Seanirang",
           "highlights": "Rong Gatanirang", "history": "Itihas", "statistics": "Hisaprang",
           "support": "BibleVerse-ko dakchakbo", "help": "Dakchakani", "about": "BibleVerse-ni gimin",
           "sign_out": "Ong·katbo", "language": "Ku·sik", "chapters": "odhairang",
           "parallel_sw": "Samba pe·skaani",
           "parallel_sub": "Pod-rangni ning·o gipin pe·skaanirangko mesokbo (gitamona kingking)",
           "parallel_pick": "Samba version",
           "act_card": "Pod card", "act_card_sub": "Image gita sualbo",
           "toast_card_saved": "Pod card-ko rakkiaha  — {file}",
           "act_mem": "Gisiko donbo", "act_mem_sub": "Gisiko donaniona on·dapbo",
           "mem_added": "Gisiko donaniona on·dapaha",
           "mem_already": "Ia podoko gisiko donman·enga",
           "mem_removed": "Gisiko donanioni ra·galaha",
           "mem_remove": "Gisiko donanioni ra·galbo",
           "memorize": "Gisik donbo", "memorize_sub": "Na·a skie ra·engimin podorangko nipiltaibo",
           "mem_due_today": "da·alo dakna nanga", "mem_due_in": "{n} salo", "mem_tomorrow": "knal",
           "mem_level": "Lv {n}", "mem_learning": "Skie ra·enga", "mem_mastered": "Chu·gimik u·iaha",
           "mem_review_now": "Nipiltaikuna",
           "mem_empty_t": "Podrang dongkuja",
           "mem_empty_s": "Jekon podoko o·bo, Gisiko donbo-ko dangtapbo, aro salanti nipiltaikuna uko iano mesokgen.",
           "mem_reveal": "Mesokna dangtapbo",
           "mem_again": "A·bachengtaibo", "mem_good": "Nam·a", "mem_easy": "Nang·ja",
           "mem_reviewed": "Nipiltaiaha — mikkangchi niani {when}",
           "mem_next_look": "Mikkangchi niani: {when}",
           "mem_not_queued": "Ia podo nang·ni gisiko donani line-o dongkujade.",
            "recovery_code": "Recovery code",
            "recovery_code_sub": "Ia code-ko naljokgipa biapo rakkibo. Iako changsasan mesoka aro gualgipa password-ko gital daktaina iako nanggen.",
            "recovery_row_sub": "Password-ko gital daktaina kuligipa code-ko mesokbo ba srekbo",
            "forgot_hint_code": "U·iatani: Nang·ni account-ko rikmitingo recovery code-ko mesokahachim, aro na·a iako Profile-ni ning·o pilakniko nikna man·gen.",
            "err_reset_failed": "Email, recovery code ba password ong·ja — mamungkon dingtangatjaha",
            "pw_change": "Password-ko dingtangatbo",
            "pw_change_sub": "Da·ororoni password-ko namen chong·motatbo, unon gital password-ko donbo",
            "current_password": "Da·ororoni password",
            "pw_changed": "Password-ko gital dakaha",
            "export_data": "Angni data-ko bikotbo",
            "export_data_sub": "Bookmark, note, highlight aro progress-rangko JSON gita rakkibo",
            "toast_exported": "{path}-o export-ko rakkiaha",
            "sign_out_all": "Pilak device-rangoni ong·katbo",
            "sign_out_all_sub": "Kam ka·enggipa pilak session-rangko bon·atbo",
            "sign_out_all_confirm": "Na·a ia device-oni aro pilak gipin biaprangoniko ong·katatako man·gen.",
            "delete_account": "Angni account-ko kimitbo",
            "delete_account_sub": "Ia account aro uni pilak data-rangko jringjrotna kimitbo",
            "delete_account_confirm": "Ia kam nang·ni bookmark, note, highlight, progress aro on·gimin tangkarangko jringjrotna kimitgen. Iako pil·taie ra·pilna man·jawa.",
            "void_word": "Kam nangjaha ine chin donbo",
            "tt_void_rec": "Ia seako kam nangjaha ine chin donbo (audit-na rakkigen)",
            "confirm_void_rec": "On·gimin tangkako kam nangjaha ine chin dongaigenma?",
            "confirm_void_rec_sub": "{name}-oni {sym}{amt}-ko kam nangjaha ine chin donatgen aro gimik hisaponi ra·galgen. Audit-na ia hisap ledger-o dongangkugen.",
            "toast_rec_void": "Seako kam nangjaha ine chin donaha",
            "err_generic": "Mamung gualani ong·aha — ka·sapae pil·taie daknebo",
            "copy": "Copy",
            "ok": "OK",
            "save_w": "Rakkibo",
            # v1.3 first-run setup wizard
            "ob_lang_t": "Nang·ni ku·sikko basebo",
            "ob_lang_d": "Na·a ma·sisrangbatgipa ku·siko BibleVerse-ko poraibo.",
            "ob_lang_hint": "Na·a iako jekon somoio Settings-o dingtangatna man·gen. Nang·ni ku·sikni Sastro pe·giminrangko Discover-oni chapna man·gen.",},
    "kha": {"home": "Home", "bible": "Bible", "discover": "Wad", "library": "Library",
           "profile": "Profile", "continue": "Bteng ban pule", "todays_verse": "KA DKHOT JONG KANE KA SNGI",
           "streak": "Jingbteng pule", "settings": "Settings",
           "good_morning": "Khublei ka step", "good_afternoon": "Khublei ka sngi",
           "good_evening": "Khublei ka janmiet", "devotional": "Jingduwai manla ka sngi",
           "plans": "Ki plan pule", "topics": "Ki phang", "see_all": "Peit baroh",
           "read_today": "Pule mynta", "bookmarks": "Bookmarks", "notes": "Notes",
           "highlights": "Highlights", "history": "History", "statistics": "Statistics",
           "support": "Iarap ia ka BibleVerse", "help": "Jingiarap & Support", "about": "Shaphang ka BibleVerse",
           "sign_out": "Sign Out", "language": "Ktien", "chapters": "ki lynnong",
           "parallel_sw": "Jingpynkylla ktien markhap",
           "parallel_sub": "Pyni ia kiwei ki jingpynkylla ktien hapoh manla ka dkhot (haduh lai)",
           "parallel_pick": "Parallel version",
           "act_card": "Verse card", "act_card_sub": "Sam kum ka dur",
           "toast_card_saved": "La pynneh ia ka verse card — {file}",
           "act_mem": "Sian lyndet", "act_mem_sub": "Buh ha ka memorization",
           "mem_added": "La buh ha ka memorization",
           "mem_already": "Dang sian lyndet ia kane ka dkhot",
           "mem_removed": "La weng na ka memorization",
           "mem_remove": "Weng na ka memorization",
           "memorize": "Sian lyndet", "memorize_sub": "Peit biang ia ki dkhot ba phi dang pule",
           "mem_due_today": "dei mynta", "mem_due_in": "hapoh {n} sngi", "mem_tomorrow": "lashai",
           "mem_level": "Lv {n}", "mem_learning": "Dang pule", "mem_mastered": "La nang bha",
           "mem_review_now": "Biang ban peit biang",
           "mem_empty_t": "Ym pat don dkhot",
           "mem_empty_s": "Plie kano kano ka dkhot, tap Sian lyndet, bad kan paw hangne na ka bynta ban peit manla ka sngi.",
           "mem_reveal": "Tap ban pyni",
           "mem_again": "Biang", "mem_good": "Bha", "mem_easy": "Jem",
           "mem_reviewed": "La peit biang — bud {when}",
           "mem_next_look": "Bud: {when}",
           "mem_not_queued": "Kane ka dkhot kam pat don ha ka queue memorization jong phi.",
           "recovery_code": "Recovery code",
            "recovery_code_sub": "Buh ia une u code ha ka jaka ba shngain. La pyni ia u tang shisien bad donkam ia u ban pynbeit thymmai ia u password ba la klet.",
            "recovery_row_sub": "Pyni lane bujli ia u code uba plie ia ka jingpynbeit thymmai ia u password",
            "forgot_hint_code": "Jingbatai: La pyni ia u recovery code ha ka por ba thaw ia ka account jong phi, bad phi lah ban iohi biang ia u hapoh Profile.",
            "err_reset_failed": "Ym dei u email, recovery code lane password — ym shym la pynkylla ei ei",
            "pw_change": "Pynkylla password",
            "pw_change_sub": "Pynskhem ia u password ba mynta, nangta buh da uba thymmai",
            "current_password": "U password ba mynta",
            "pw_changed": "La pynkylla ia u password",
            "export_data": "Pynmih (Export) ia ki data jong nga",
            "export_data_sub": "Buh ia ki bookmark, note, highlight bad ka jingiaid shaphrang kum ka JSON",
            "toast_exported": "La buh ia ka export ha {path}",
            "sign_out_all": "Mih noh (Sign out) na baroh ki tiar (devices)",
            "sign_out_all_sub": "Pynduh ia baroh ki session kiba dang treikam",
            "sign_out_all_confirm": "Yn pynmih noh ia phi na kane ka tiar bad na baroh kiwei pat ki jaka.",
            "delete_account": "Pynduh noh ia ka account jong nga",
            "delete_account_sub": "Pynduh shi syndon ia kane ka account bad ia baroh ki data jong ka",
            "delete_account_confirm": "Kane kan pynduh shi syndon ia ki bookmark, note, highlight, ka jingiaid shaphrang bad ki jingai sngewbha jong phi. Ym lah shuh ban pynwan biang ia kane.",
            "void_word": "Buh dak ba kam treikam shuh (Void)",
            "tt_void_rec": "Buh dak ba kane ka jingthoh kam treikam shuh (la buh na ka bynta ka audit)",
            "confirm_void_rec": "Buh dak ba ka jingai sngewbha kam treikam shuh?",
            "confirm_void_rec_sub": "{sym}{amt} na {name} yn buh dak ba kam treikam shuh bad yn weng noh na ka jingkhein baroh. Ka jingthoh kan sah ha ka ledger na ka bynta ka audit.",
            "toast_rec_void": "La buh dak ba ka jingthoh kam treikam shuh",
            "err_generic": "Don kaba bakla — sngewbha pyrshang biang",
            "copy": "Copy",
            "ok": "OK",
            "save_w": "Buh (Save)",
            # v1.3 first-run setup wizard
            "ob_lang_t": "Jied ia ka ktien jong phi",
            "ob_lang_d": "Pule ia ka BibleVerse ha ka ktien kaba phi sngewthuh bha tam.",
            "ob_lang_hint": "Phi lah ban pynkylla ia kane ha kano kano ka por ha Settings. Ia ki jingpynkylla ktien jong ka Ktien U Blei na ka bynta ka ktien jong phi lah ban pynrung na Discover.",},
}

# v1.1.0 — the redesign's feature strings (quick actions, discover categories,
# library tools, prayer-journal filters, storage card …) live in i18n_v110.py
# and are merged into these packs so t() and the parity gate treat them like
# every other chrome string.
_merge_i18n_v110(I18N)
_merge_i18n_v160(I18N)  # v1.6.0 analytics strings

# Second-tier chrome strings (discover + profile/settings screens). Kept in a
# separate dict so the original packs stay untouched; t() merges both layers.
I18N_MORE: dict[str, dict[str, str]] = {
    "en": {"recently_added": "Recently Added",
           "discover_sub": "New devotionals, journeys and topics for your walk.",
           "days": "days",
           "sec_appearance": "Appearance", "sec_reading": "Reading",
           "sec_notifications": "Notifications", "sec_account": "Account",
           "sec_about": "About",
           "theme_light": "Light", "theme_dark": "Dark", "theme_system": "System",
           "theme_sepia": "Sepia",
           "accent_word": "accent", "accent_gold": "Gold", "accent_green": "Green",
           "accent_rose": "Rose", "accent_violet": "Violet",
           "reading_prefs": "Reading preferences",
           "font_word": "font", "reader_word": "reader",
           "notif_sub": "Gentle reminders — coming soon in future version",
           "profile_item": "Profile", "profile_item_sub": "Name, email and password",
           "create_account": "Create Account",
           "create_account_sub": "Save your library across devices",
           "sync": "Sync", "sync_sub": "Sync your library across devices",
           "sign_out_sub": "End this session",
           "settings_sub": "Appearance, reading and notifications",
           "privacy": "Privacy Policy", "privacy_sub": "How your data stays yours",
           "terms": "Terms of Use", "terms_sub": "The fine print, kept short",
           "faqs_sub": "FAQs and contact",
           "version_word": "Version",
           "sign_in_create": "Sign In / Create Account"},

    "hi": {"recently_added": "हाल में जोड़े गए",
           "discover_sub": "आपकी यात्रा के लिए नए डेवोशनल, योजनाएँ और विषय।",
           "days": "दिन",
           "sec_appearance": "दिखावट", "sec_reading": "पढ़ना",
           "sec_notifications": "सूचनाएँ", "sec_account": "खाता",
           "sec_about": "बारे में",
           "theme_light": "लाइट", "theme_dark": "डार्क", "theme_system": "सिस्टम",
           "theme_sepia": "सेपिया",
           "accent_word": "रंग", "accent_gold": "सुनहरा", "accent_green": "हरा",
           "accent_rose": "गुलाबी", "accent_violet": "बैंगनी",
           "reading_prefs": "पढ़ने की प्राथमिकताएँ",
           "font_word": "फ़ॉन्ट", "reader_word": "रीडर",
           "notif_sub": "सौम्य रिमाइंडर — आने वाले अपडेट में",
           "profile_item": "प्रोफ़ाइल", "profile_item_sub": "नाम, ईमेल और पासवर्ड",
           "create_account": "खाता बनाएँ",
           "create_account_sub": "अपनी लाइब्रेरी सभी डिवाइस पर सहेजें",
           "sync": "सिंक", "sync_sub": "अपनी लाइब्रेरी को डिवाइस पर सिंक करें",
           "sign_out_sub": "यह सत्र समाप्त करें",
           "settings_sub": "दिखावट, पढ़ना और सूचनाएँ",
           "privacy": "गोपनीयता नीति", "privacy_sub": "आपका डेटा आपके पास रहता है",
           "terms": "उपयोग की शर्तें", "terms_sub": "कानूनी बातें, संक्षेप में",
           "faqs_sub": "सामान्य प्रश्न और संपर्क",
           "version_word": "वर्ज़न",
           "sign_in_create": "साइन इन / खाता बनाएँ"},

    "mr": {"recently_added": "नुकतेच जोडलेले",
           "discover_sub": "तुमच्या वाटचालीसाठी नवीन डेव्होशनल, योजना आणि विषय.",
           "days": "दिवस",
           "sec_appearance": "दिसणे", "sec_reading": "वाचन",
           "sec_notifications": "सूचना", "sec_account": "खाते",
           "sec_about": "विषयी",
           "theme_light": "लाइट", "theme_dark": "डार्क", "theme_system": "सिस्टम",
           "theme_sepia": "सेपिया",
           "accent_word": "रंग", "accent_gold": "सोनेरी", "accent_green": "हिरवा",
           "accent_rose": "गुलाबी", "accent_violet": "बैंगनी",
           "reading_prefs": "वाचन प्राधान्ये",
           "font_word": "फॉन्ट", "reader_word": "रीडर",
           "notif_sub": "शांत स्मरणपत्रे — येणाऱ्या अपडेटमध्ये",
           "profile_item": "प्रोफाइल", "profile_item_sub": "नाव, ईमेल आणि पासवर्ड",
           "create_account": "खाते तयार करा",
           "create_account_sub": "तुमचे ग्रंथालय सर्व डिव्हाइसवर जतन करा",
           "sync": "सिंक", "sync_sub": "तुमचे ग्रंथालय डिव्हाइसवर सिंक करा",
           "sign_out_sub": "हे सत्र समाप्त करा",
           "settings_sub": "दिसणे, वाचन आणि सूचना",
           "privacy": "गोपनीयता धोरण", "privacy_sub": "तुमचा डेटा तुमच्याकडेच राहतो",
           "terms": "वापरण्याच्या अटी", "terms_sub": "कायदेशीर मजकूर, संक्षिप्त",
           "faqs_sub": "वारंवार विचारले जाणारे प्रश्न आणि संपर्क",
           "version_word": "आवृत्ती",
           "sign_in_create": "साइन इन / खाते तयार करा"},

    "bn": {"recently_added": "সম্প্রতি যোগ করা",
           "discover_sub": "আপনার যাত্রার জন্য নতুন ডেভোশনাল, পরিকল্পনা ও বিষয়।",
           "days": "দিন",
           "sec_appearance": "চেহারা", "sec_reading": "পড়া",
           "sec_notifications": "বিজ্ঞপ্তি", "sec_account": "অ্যাকাউন্ট",
           "sec_about": "সম্পর্কে",
           "theme_light": "লাইট", "theme_dark": "ডার্ক", "theme_system": "সিস্টেম",
           "theme_sepia": "সেপিয়া",
           "accent_word": "রং", "accent_gold": "সোনালি", "accent_green": "সবুজ",
           "accent_rose": "গোলাপি", "accent_violet": "বেগুনি",
           "reading_prefs": "পড়ার পছন্দ",
           "font_word": "ফন্ট", "reader_word": "রিডার",
           "notif_sub": "মৃদু রিমাইন্ডার — আসন্ন আপডেটে",
           "profile_item": "প্রোফাইল", "profile_item_sub": "নাম, ইমেল ও পাসওয়ার্ড",
           "create_account": "অ্যাকাউন্ট তৈরি করুন",
           "create_account_sub": "আপনার লাইব্রেরি সব ডিভাইসে সংরক্ষণ করুন",
           "sync": "সিঙ্ক", "sync_sub": "ডিভাইসে লাইব্রেরি সিঙ্ক — শীঘ্রই আসছে",
           "sign_out_sub": "এই সেশন শেষ করুন",
           "settings_sub": "চেহারা, পড়া ও বিজ্ঞপ্তি",
           "privacy": "গোপনীয়তা নীতি", "privacy_sub": "আপনার ডেটা আপনার কাছেই থাকে",
           "terms": "ব্যবহারের শর্তাবলী", "terms_sub": "আইনি কথা, সংক্ষেপে",
           "faqs_sub": "সাধারণ প্রশ্ন ও যোগাযোগ",
           "version_word": "সংস্করণ",
           "sign_in_create": "সাইন ইন / অ্যাকাউন্ট তৈরি করুন"},

    "gu": {"recently_added": "તાજેતરમાં ઉમેરેલું",
           "discover_sub": "તમારી યાત્રા માટે નવા ડેવોશનલ, યોજનાઓ અને વિષયો.",
           "days": "દિવસ",
           "sec_appearance": "દેખાવ", "sec_reading": "વાંચન",
           "sec_notifications": "સૂચનાઓ", "sec_account": "ખાતું",
           "sec_about": "વિશે",
           "theme_light": "લાઇટ", "theme_dark": "ડાર્ક", "theme_system": "સિસ્ટમ",
           "theme_sepia": "સેપિયા",
           "accent_word": "રંગ", "accent_gold": "સોનેરી", "accent_green": "લીલો",
           "accent_rose": "ગુલાબી", "accent_violet": "જાંબલી",
           "reading_prefs": "વાંચન પસંદગીઓ",
           "font_word": "ફોન્ટ", "reader_word": "રીડર",
           "notif_sub": "શાંત રિમાઇન્ડર — આગામી અપડેટમાં",
           "profile_item": "પ્રોફાઇલ", "profile_item_sub": "નામ, ઈમેલ અને પાસવર્ડ",
           "create_account": "ખાતું બનાવો",
           "create_account_sub": "તમારું લાઇબ્રેરી બધા ડિવાઇસ પર સાચવો",
           "sync": "સિંક", "sync_sub": "ડિવાઇસ પર લાઇબ્રેરી સિંક — ટૂંક સમયમાં",
           "sign_out_sub": "આ સત્ર સમાપ્ત કરો",
           "settings_sub": "દેખાવ, વાંચન અને સૂચનાઓ",
           "privacy": "ગોપનીયતા નીતિ", "privacy_sub": "તમારો ડેટા તમારી પાસે જ રહે છે",
           "terms": "ઉપયોગની શરતો", "terms_sub": "કાનૂની વિગતો, ટૂંકમાં",
           "faqs_sub": "સામાન્ય પ્રશ્નો અને સંપર્ક",
           "version_word": "સંસ્કરણ",
           "sign_in_create": "સાઇન ઇન / ખાતું બનાવો"},

    "pa": {"recently_added": "ਹਾਲ ਹੀ ਵਿੱਚ ਸ਼ਾਮਲ",
           "discover_sub": "ਤੁਹਾਡੀ ਸਫ਼ਰ ਲਈ ਨਵੇਂ ਦੇਵੋਸ਼ਨਲ, ਯੋਜਨਾਵਾਂ ਅਤੇ ਵਿਸ਼ੇ।",
           "days": "ਦਿਨ",
           "sec_appearance": "ਦਿੱਖ", "sec_reading": "ਪੜ੍ਹਨਾ",
           "sec_notifications": "ਸੂਚਨਾਵਾਂ", "sec_account": "ਖਾਤਾ",
           "sec_about": "ਬਾਰੇ",
           "theme_light": "ਲਾਈਟ", "theme_dark": "ਡਾਰਕ", "theme_system": "ਸਿਸਟਮ",
           "theme_sepia": "ਸੇਪੀਆ",
           "accent_word": "ਰੰਗ", "accent_gold": "ਸੁਨਹਿਰੀ", "accent_green": "ਹਰਾ",
           "accent_rose": "ਗੁਲਾਬੀ", "accent_violet": "ਬੈਂਗਣੀ",
           "reading_prefs": "ਪੜ੍ਹਨ ਦੀਆਂ ਤਰਜੀਹਾਂ",
           "font_word": "ਫੋਂਟ", "reader_word": "ਰੀਡਰ",
           "notif_sub": "ਨਰਮ ਰਿਮਾਈਂਡਰ — ਆਉਣ ਵਾਲੇ ਅੱਪਡੇਟ ਵਿੱਚ",
           "profile_item": "ਪ੍ਰੋਫਾਈਲ", "profile_item_sub": "ਨਾਮ, ਈਮੇਲ ਅਤੇ ਪਾਸਵਰਡ",
           "create_account": "ਖਾਤਾ ਬਣਾਓ",
           "create_account_sub": "ਆਪਣੀ ਲਾਇਬਰੇਰੀ ਸਾਰੇ ਡਿਵਾਈਸਾਂ ਤੇ ਸੰਭਾਲੋ",
           "sync": "ਸਿੰਕ", "sync_sub": "ਡਿਵਾਈਸਾਂ ਤੇ ਲਾਇਬਰੇਰੀ ਸਿੰਕ — ਜਲਦੀ ਆ ਰਿਹਾ ਹੈ",
           "sign_out_sub": "ਇਹ ਸੈਸ਼ਨ ਖਤਮ ਕਰੋ",
           "settings_sub": "ਦਿੱਖ, ਪੜ੍ਹਨਾ ਅਤੇ ਸੂਚਨਾਵਾਂ",
           "privacy": "ਪਰਾਈਵੇਸੀ ਨੀਤੀ", "privacy_sub": "ਤੁਹਾਡਾ ਡਾਟਾ ਤੁਹਾਡੇ ਕੋਲ ਹੀ ਰਹਿੰਦਾ ਹੈ",
           "terms": "ਵਰਤੋਂ ਦੀਆਂ ਸ਼ਰਤਾਂ", "terms_sub": "ਕਾਨੂੰਨੀ ਗੱਲ, ਸੰਖੇਪ ਵਿੱਚ",
           "faqs_sub": "ਆਮ ਸਵਾਲ ਅਤੇ ਸੰਪਰਕ",
           "version_word": "ਸੰਸਕਰਣ",
           "sign_in_create": "ਸਾਈਨ ਇਨ / ਖਾਤਾ ਬਣਾਓ"},

    "ta": {"recently_added": "சமீபத்தில் சேர்க்கப்பட்டவை",
           "discover_sub": "உங்கள் பயணத்திற்கான புதிய தேவோஷனல்கள், திட்டங்கள், தலைப்புகள்.",
           "days": "நாட்கள்",
           "sec_appearance": "தோற்றம்", "sec_reading": "வாசிப்பு",
           "sec_notifications": "அறிவிப்புகள்", "sec_account": "கணக்கு",
           "sec_about": "பற்றி",
           "theme_light": "லைட்", "theme_dark": "டார்க்", "theme_system": "சிஸ்டம்",
           "theme_sepia": "செபியா",
           "accent_word": "நிறம்", "accent_gold": "தங்கம்", "accent_green": "பச்சை",
           "accent_rose": "இளஞ்சிவப்பு", "accent_violet": "ஊதா",
           "reading_prefs": "வாசிப்பு விருப்பங்கள்",
           "font_word": "எழுத்துரு", "reader_word": "ரீடர்",
           "notif_sub": "மென்மையான நினைவூட்டல்கள் — வரவிருக்கும் பதிப்பில்",
           "profile_item": "சுயவிவரம்", "profile_item_sub": "பெயர், மின்னஞ்சல் மற்றும் கடவுச்சொல்",
           "create_account": "கணக்கு உருவாக்கு",
           "create_account_sub": "உங்கள் நூலகத்தை எல்லா சாதனங்களிலும் சேமி",
           "sync": "சிங்க்", "sync_sub": "சாதனங்களில் நூலக சிங்க் — விரைவில்",
           "sign_out_sub": "இந்த அமர்வை முடிக்கவும்",
           "settings_sub": "தோற்றம், வாசிப்பு, அறிவிப்புகள்",
           "privacy": "தனியுரிமைக் கொள்கை", "privacy_sub": "உங்கள் தரவு உங்களிடமே இருக்கும்",
           "terms": "பயன்பாட்டு விதிமுறைகள்", "terms_sub": "சட்ட விவரங்கள், சுருக்கமாக",
           "faqs_sub": "அடிக்கடி கேட்கும் கேள்விகள், தொடர்பு",
           "version_word": "பதிப்பு",
           "sign_in_create": "உள்நுழை / கணக்கு உருவாக்கு"},

    "te": {"recently_added": "ఇటీవల జోడించినవి",
           "discover_sub": "మీ ప్రయాణం కోసం కొత్త డెవోషనల్స్, ప్రణాళికలు, అంశాలు.",
           "days": "రోజులు",
           "sec_appearance": "రూపం", "sec_reading": "చదివే",
           "sec_notifications": "నోటిఫికేషన్లు", "sec_account": "ఖాతా",
           "sec_about": "గురించి",
           "theme_light": "లైట్", "theme_dark": "డార్క్", "theme_system": "సిస్టమ్",
           "theme_sepia": "సెపియా",
           "accent_word": "రంగు", "accent_gold": "బంగారం", "accent_green": "ఆకుపచ్చ",
           "accent_rose": "గులాబీ", "accent_violet": "ఊదా",
           "reading_prefs": "చదివే ప్రాధాన్యాలు",
           "font_word": "ఫాంట్", "reader_word": "రీడర్",
           "notif_sub": "సున్నితమైన రిమైండర్లు — రాబోయే అప్‌డేట్‌లో",
           "profile_item": "ప్రొఫైల్", "profile_item_sub": "పేరు, ఇమెయిల్ మరియు పాస్‌వర్డ్",
           "create_account": "ఖాతా సృష్టించండి",
           "create_account_sub": "మీ లైబ్రరీని అన్ని పరికరాల్లో సేవ్ చేయండి",
           "sync": "సింక్", "sync_sub": "పరికరాల్లో లైబ్రరీ సింక్ — త్వరలో",
           "sign_out_sub": "ఈ సెషన్‌ను ముగించండి",
           "settings_sub": "రూపం, చదివే, నోటిఫికేషన్లు",
           "privacy": "గోప్యతా విధానం", "privacy_sub": "మీ డేటా మీ వద్దనే ఉంటుంది",
           "terms": "వినియోగ నిబంధనలు", "terms_sub": "చట్టపరమైన విషయాలు, సంక్షిప్తంగా",
           "faqs_sub": "సాధారణ ప్రశ్నలు, సంప్రదింపు",
           "version_word": "సంస్కరణ",
           "sign_in_create": "సైన్ ఇన్ / ఖాతా సృష్టించండి"},

    "kn": {"recently_added": "ಇತ್ತೀಚೆಗೆ ಸೇರಿಸಿದವು",
           "discover_sub": "ನಿಮ್ಮ ಪಯಣಕ್ಕಾಗಿ ಹೊಸ ಡೆವೋಷನಲ್‌ಗಳು, ಯೋಜನೆಗಳು, ವಿಷಯಗಳು.",
           "days": "ದಿನಗಳು",
           "sec_appearance": "ನೋಟ", "sec_reading": "ಓದುವಿಕೆ",
           "sec_notifications": "ಅಧಿಸೂಚನೆಗಳು", "sec_account": "ಖಾತೆ",
           "sec_about": "ಬಗ್ಗೆ",
           "theme_light": "ಲೈಟ್", "theme_dark": "ಡಾರ್ಕ್", "theme_system": "ಸಿಸ್ಟಮ್",
           "theme_sepia": "ಸೆಪಿಯಾ",
           "accent_word": "ಬಣ್ಣ", "accent_gold": "ಚಿನ್ನ", "accent_green": "ಹಸಿರು",
           "accent_rose": "ಗುಲಾಬಿ", "accent_violet": "ನೇರಳೆ",
           "reading_prefs": "ಓದುವ ಆದ್ಯತೆಗಳು",
           "font_word": "ಫಾಂಟ್", "reader_word": "ರೀಡರ್",
           "notif_sub": "ಮೃದು ಜ್ಞಾಪನೆಗಳು — ಮುಂಬರುವ ಅಪ್‌ಡೇಟ್‌ನಲ್ಲಿ",
           "profile_item": "ಪ್ರೊಫೈಲ್", "profile_item_sub": "ಹೆಸರು, ಇಮೇಲ್ ಮತ್ತು ಪಾಸ್‌ವರ್ಡ್",
           "create_account": "ಖಾತೆ ತೆರೆಯಿರಿ",
           "create_account_sub": "ನಿಮ್ಮ ಗ್ರಂಥಾಲಯವನ್ನು ಎಲ್ಲಾ ಸಾಧನಗಳಲ್ಲಿ ಉಳಿಸಿ",
           "sync": "ಸಿಂಕ್", "sync_sub": "ಸಾಧನಗಳಲ್ಲಿ ಗ್ರಂಥಾಲಯ ಸಿಂಕ್ — ಶೀಘ್ರದಲ್ಲೇ",
           "sign_out_sub": "ಈ ಸೆಷನ್ ಕೊನೆಗೊಳಿಸಿ",
           "settings_sub": "ನೋಟ, ಓದುವಿಕೆ, ಅಧಿಸೂಚನೆಗಳು",
           "privacy": "ಗೋಪ್ಯತೆ ನೀತಿ", "privacy_sub": "ನಿಮ್ಮ ಡೇಟಾ ನಿಮ್ಮ ಬಳಿಯೇ ಇರುತ್ತದೆ",
           "terms": "ಬಳಕೆಯ ನಿಯಮಗಳು", "terms_sub": "ಕಾನೂನು ವಿವರ, ಸಂಕ್ಷಿಪ್ತವಾಗಿ",
           "faqs_sub": "ಸಾಮಾನ್ಯ ಪ್ರಶ್ನೆಗಳು, ಸಂಪರ್ಕ",
           "version_word": "ಆವೃತ್ತಿ",
           "sign_in_create": "ಸೈನ್ ಇನ್ / ಖಾತೆ ತೆರೆಯಿರಿ"},

    "ml": {"recently_added": "പുതുതായി ചേർത്തവ",
           "discover_sub": "നിങ്ങളുടെ യാത്രയ്ക്കായി പുതിയ ഡെവോഷണലുകൾ, പദ്ധതികൾ, വിഷയങ്ങൾ.",
           "days": "ദിവസം",
           "sec_appearance": "രൂപഭാവം", "sec_reading": "വായന",
           "sec_notifications": "അറിയിപ്പുകൾ", "sec_account": "അക്കൗണ്ട്",
           "sec_about": "കുറിച്ച്",
           "theme_light": "ലൈറ്റ്", "theme_dark": "ഡാർക്ക്", "theme_system": "സിസ്റ്റം",
           "theme_sepia": "സെപിയ",
           "accent_word": "നിറം", "accent_gold": "സ്വർണം", "accent_green": "പച്ച",
           "accent_rose": "പിങ്ക്", "accent_violet": "വയലറ്റ്",
           "reading_prefs": "വായന മുൻഗണനകൾ",
           "font_word": "ഫോണ്ട്", "reader_word": "റീഡർ",
           "notif_sub": "സൗമ്യമായ ഓർമ്മപ്പെടുത്തലുകൾ — വരാനിരിക്കുന്ന അപ്ഡേറ്റിൽ",
           "profile_item": "പ്രൊഫൈൽ", "profile_item_sub": "പേര്, ഇമെയിൽ, പാസ്വേഡ്",
           "create_account": "അക്കൗണ്ട് സൃഷ്ടിക്കുക",
           "create_account_sub": "നിങ്ങളുടെ ലൈബ്രറി എല്ലാ ഉപകരണങ്ങളിലും സംരക്ഷിക്കുക",
           "sync": "സിങ്ക്", "sync_sub": "ഉപകരണങ്ങളിൽ ലൈബ്രറി സിങ്ക് — ഉടൻ വരുന്നു",
           "sign_out_sub": "ഈ സെഷൻ അവസാനിപ്പിക്കുക",
           "settings_sub": "രൂപഭാവം, വായന, അറിയിപ്പുകൾ",
           "privacy": "സ്വകാര്യതാ നയം", "privacy_sub": "നിങ്ങളുടെ ഡാറ്റ നിങ്ങളുടെ കൈവശമേ തുടരുന്നു",
           "terms": "ഉപയോഗ നിബന്ധനകൾ", "terms_sub": "നിയമപരമായ കാര്യങ്ങൾ, ചുരുക്കത്തിൽ",
           "faqs_sub": "സാധാരണ ചോദ്യങ്ങളും ബന്ധപ്പെടാനും",
           "version_word": "പതിപ്പ്",
           "sign_in_create": "സൈൻ ഇൻ / അക്കൗണ്ട് സൃഷ്ടിക്കുക"},

    # Meghalaya languages: only the strings with solid native/loanword renderings
    # are listed; everything else falls back to English via t().
    "kha": {"recently_added": "La Pynlang Shen",
            "discover_sub": "Ki jingduwai shimet ba thymmai, ki jingïaid bad ki phang na ka bynta ka jingïaid jong phi.",
            "days": "ki sngi",
            "sec_appearance": "Ka Jingpaw", "sec_reading": "Ka Jingpule",
            "sec_notifications": "Ki Jingpyntip", "sec_account": "Account",
            "sec_about": "Shaphang",
            "theme_light": "Ba shai", "theme_dark": "Ba dum", "theme_system": "System",
            "theme_sepia": "Sepia",
            "accent_word": "rong", "accent_gold": "Ksiar", "accent_green": "Jyrngam",
            "accent_rose": "Rose", "accent_violet": "Basa/Purple",
            "reading_prefs": "Ki jingkwah pule",
            "font_word": "dak thoh", "reader_word": "uba pule",
            "notif_sub": "Ki jingpynkynmaw kaba aiñbha — wan shen",
            "profile_item": "Profile", "profile_item_sub": "Kyrteng, email bad password",
            "create_account": "Seng Account",
            "create_account_sub": "Pynkynrei ia ka library jong phi ha ki device",
            "sync": "Pynïalong", "sync_sub": "Pynïalong library ha ki device — wan shen",
            "sign_out_sub": "Pynkut ia kane ka session",
            "settings_sub": "Ka jingpaw, ka jingpule bad ki jingpyntip",
            "privacy": "Privacy Policy", "privacy_sub": "Kumno ki data jong phi ki sah jong phi",
            "terms": "Ki Kyndon Jingpyndonkam", "terms_sub": "Ki jingthoh kiba rit, la buh lyngkot",
            "faqs_sub": "Ki FAQ bad ka jingïakren",
            "version_word": "Version",
            "sign_in_create": "Psiah / Seng Account"},
    "grt": {"recently_added": "Da·osan On·dapgimin",
            "discover_sub": "Nang·ni re·anganina gital olakkianirang aro katta bichongrang.",
            "days": "salrang",
            "sec_appearance": "Nikani bewal", "sec_reading": "Poraiani",
            "sec_notifications": "U·iatanirang", "sec_account": "Account",
            "sec_about": "Gimin",
            "theme_light": "Teng·a", "theme_dark": "Andala", "theme_system": "System",
            "theme_sepia": "Sepia",
            "accent_word": "rong", "accent_gold": "Sona", "accent_green": "Tangsek",
            "accent_rose": "Golap", "accent_violet": "Beguni",
            "reading_prefs": "Poraia-o basianirang",
            "font_word": "okkor", "reader_word": "poraigipa",
            "notif_sub": "Ka·sine gisik ra·atanirang — mikkangchi ong·katgen",
            "profile_item": "Angni Gimin", "profile_item_sub": "Bimung, email aro password",
            "create_account": "Gital Account Taribo",
            "create_account_sub": "Nang·ni kitaprangko pilak divicerango rakkibo",
            "sync": "Sync", "sync_sub": "Nang·ni kitaprangko pilak device-rango apsan dakbo",
            "sign_out_sub": "Ia session-ko bon·atbo",
            "settings_sub": "Nikani bewal, poraiani aro u·iatanirang",
            "privacy": "Niam Rakiani", "privacy_sub": "Nang·ni data-ko maikai nang·ninsa ong·e rakkia",
            "terms": "Jakkalani Niamrang", "terms_sub": "Niamrangko chon·chone talatani",
            "faqs_sub": "Sing·ronggipa sing·anirang biap",
            "version_word": "Version",
            "sign_in_create": "Napbo / Account Taribo"},
}

# keys that must exist in every language pack (guard against typos)
_I18N_REQUIRED = ("home", "bible", "discover", "library", "profile", "continue",
                  "todays_verse", "streak", "settings", "good_evening", "see_all")

# Reading-plan card titles/subtitles per language (English comes from
# core/plans.py itself; PLAN_I18N overrides it per UI language).
PLAN_I18N: dict[str, dict[str, dict[str, str]]] = {
    "peace-7": {
        "title": {"hi": "शांति के 7 दिन", "mr": "7 दिवसांची शांती", "bn": "শান্তির ৭ দিন",
                  "gu": "7 દિવસની શાંતિ", "pa": "7 ਦਿਨਾਂ ਦੀ ਸ਼ਾਂਤੀ", "ta": "7 நாட்கள் அமைதி",
                  "te": "7 రోజుల శాంతి", "kn": "7 ದಿನಗಳ ಶಾಂತಿ", "ml": "7 ദിവസത്തെ സമാധാനം",
                  "grt": "Tom·toman-ni Sal 7", "kha": "7 Ki Sngi Jong Ka Suk"},
        "sub": {"hi": "परमेश्वर के वचनों में शांति पाएँ", "mr": "देवाच्या वचनांत शांती मिलवा",
                "bn": "ঈশ্বরের প্রতিশ্রুতিতে শান্তি খুঁজুন", "gu": "પરમેશ્વરના વચનોમાં શાંતિ શોધો",
                "pa": "ਪਰਮੇਸ਼ੁਰ ਦੇ ਵਾਅਦਿਆਂ ਵਿੱਚ ਸ਼ਾਂਤੀ ਪਾਓ", "ta": "கடவுளின் வாக்குகளில் அமைதி காணுங்கள்",
                "te": "దేవుని వాగ్దానాల్లో ప్రశాంతత కనుగొనండి", "kn": "ದೇವರ ವಾಗ್ದಾನಗಳಲ್ಲಿ ಶಾಂತಿ ಕಂಡುಕೊಳ್ಳಿ",
                "ml": "ദൈവത്തിന്റെ വാഗ്ദാനങ്ങളിൽ സമാധാനം കണ്ടെത്തുക",
                "grt": "Isolni ku·rachakanirango tom·tomanko am·bo",
                "kha": "Suk ha ki Ktien jong U Blei"},
    },
    "faith-5": {
        "title": {"hi": "विश्वास में चलना", "mr": "विश्वासात चालणे", "bn": "বিশ্বাসে হাঁটা",
                  "gu": "વિશ્વાસમાં ચાલવું", "pa": "ਵਿਸ਼ਵਾਸ ਵਿੱਚ ਚੱਲਣਾ", "ta": "விசுவாசத்தில் நடை",
                  "te": "విశ్వాసంలో నడక", "kn": "ವಿಶ್ವಾಸದಲ್ಲಿ ನಡಿಗೆ", "ml": "വിശ്വാസത്തിലെ നടത്തം",
                  "grt": "Bebe ra·anio re·ani", "kha": "Ka jingïaid ha ka jingngeit"},
        "sub": {"hi": "परमेश्वर पर भरोसा करने के 5 चरण", "mr": "देवावर विश्वास ठेवण्याची 5 पायरी",
                "bn": "ঈশ্বরের উপর ভরসা করার ৫ ধাপ", "gu": "પરમેશ્વર પર ભરોસાના 5 પગલાં",
                "pa": "ਪਰਮੇਸ਼ੁਰ ਤੇ ਭਰੋਸੇ ਦੇ 5 ਕਦਮ", "ta": "கடவுளை நம்பும் 5 படிகள்",
                "te": "దేవునిపై నమ్మకం ఉంచే 5 అడుగులు", "kn": "ದೇವರ ಮೇಲೆ ನಂಬಿಕೆ ಇಡುವ 5 ಹೆಜ್ಜೆಗಳು",
                "ml": "ദൈവത്തിൽ ഭരമേപ്പതിന്റെ 5 ചുവടുകൾ",
                "grt": "Isolo bebe ra·ani ja·ku 5", "kha": "5 ki kyrdan ban shaniah ha U Blei"},
    },
    "hope-7": {
        "title": {"hi": "कठिन समय में आशा", "mr": "कठीण काळात आशा", "bn": "কঠিন সময়ে আশা",
                  "gu": "મુશ્કેલ સમયમાં આશા", "pa": "ਮੁਸ਼ਕਲ ਸਮੇਂ ਵਿੱਚ ਉਮੀਦ", "ta": "கடின நாட்களில் நம்பிக்கை",
                  "te": "కఠిన సమయాల్లో నిరీక్షణ", "kn": "ಕಠಿಣ ದಿನಗಳಲ್ಲಿ ಭರವಸೆ", "ml": "കഠിനമായ ദിവസങ്ങളിൽ പ്രത്യാശ",
                  "grt": "Neng·nikanini somoio ka·dongani", "kha": "Ka jingkyrmen ha ki por ba eh"},
        "sub": {"hi": "सबसे अंधेरे सप्ताह के लिए प्रकाश", "mr": "सर्वांत काळोख्या आठवड्यासाठी प्रकाश",
                "bn": "সবচেয়ে অন্ধকার সপ্তাহের জন্য আলো", "gu": "સૌથી અંધારિયા સપ્તાહ માટે પ્રકાશ",
                "pa": "ਸਭ ਤੋਂ ਹਨੇਰੇ ਹਫ਼ਤੇ ਲਈ ਰੌਸ਼ਨੀ", "ta": "மிக இருண்ட வாரத்திற்கான ஒளி",
                "te": "అత్యంత చీకటి వారానికి వెలుగు", "kn": "ಅತ್ಯಂತ ಕತ್ತಲ ವಾರದ ಬೆಳಕು",
                "ml": "ഏറ്റവും ഇരുളടുത്ത വാരത്തിനുള്ള വെളിച്ചം",
                "grt": "Andalbatgipa antina seng·ani", "kha": "Ka jingshai na ka bynta ka taiew ba dum tam"},
    },
    "love-5": {
        "title": {"hi": "परमेश्वर का आपसे प्रेम", "mr": "देवाचे तुम्हावरील प्रेम", "bn": "ঈশ্বরের আপনার প্রতি ভালোবাসা",
                  "gu": "પરમેશ્વરનો તમારા પર પ્રેમ", "pa": "ਪਰਮੇਸ਼ੁਰ ਦਾ ਤੁਹਾਡੇ ਤੇ ਪਿਆਰ", "ta": "உங்களுக்கு கடவுளின் அன்பு",
                  "te": "దేవుని మీ పట్ల ప్రేమ", "kn": "ದೇವರ ನಿಮ್ಮ ಮೇಲಿನ ಪ್ರೀತಿ", "ml": "ദൈവത്തിന്റെ നിങ്ങളോടുള്ള സ്നേഹം",
                  "grt": "Nang·na Isolni ka·saani", "kha": "Ka jingieid U Blei ia phi"},
        "sub": {"hi": "अनर्जित अनुग्रह के 5 दिन", "mr": "न मिळविलेल्या कृपेचे 5 दिवस",
                "bn": "অর্জনহীন অনুগ্রহের ৫ দিন", "gu": "ન મેળવેલી કૃપાના 5 દિવસ",
                "pa": "ਬਿਨਾਂ ਕਮਾਏ ਅਨੁਗ੍ਰਹਿ ਦੇ 5 ਦਿਨ", "ta": "எதிர்பாராத கிருபையின் 5 நாட்கள்",
                "te": "రాబట్టని కృప యొక్క 5 రోజులు", "kn": "ಗಳಿಸದ ಅನುಗ್ರಹದ 5 ದಿನಗಳು",
                "ml": "അർഹിക്കാത്ത കൃപയുടെ 5 ദിവസം",
                "grt": "Man·na kragija patichianini sal 5", "kha": "5 ki sngi jong ka jingaiei ba ym shym la kamai"},
    },
    "wisdom-7": {
        "title": {"hi": "जीवन के लिए बुद्धि", "mr": "जीवनासाठी शहाणपण", "bn": "জীবনের জন্য জ্ঞান",
                  "gu": "જીવન માટે જ્ઞાન", "pa": "ਜੀਵਨ ਲਈ ਸਿਆਣਪ", "ta": "வாழ்வுக்கான ஞானம்",
                  "te": "జీవితానికి జ్ఞానం", "kn": "ಜೀವನಕ್ಕಾಗಿ ಜ್ಞಾನ", "ml": "ജീവിതത്തിനുള്ള ജ്ഞാനം",
                  "grt": "Janggina gisik", "kha": "Ka jingstad na ka bynta ka jingim"},
        "sub": {"hi": "नीतिवचन में एक सप्ताह", "mr": "नीतिस्तोत्रांत एक आठवडा",
                "bn": "হিতোপদেশে এক সপ্তাহ", "gu": "નીતિસૂત્રોમાં એક સપ્તાહ",
                "pa": "ਨੀਤੀ-ਬਚਨਾਂ ਵਿੱਚ ਇੱਕ ਹਫ਼ਤਾ", "ta": "நீதிமொழிகளில் ஒரு வாரம்",
                "te": "సామెతలలో ఒక వారం", "kn": "ಜ್ಞಾನೋಕ್ತಿಯಲ್ಲಿ ಒಂದು ವಾರ",
                "ml": "സദൃശ്യവാക്യങ്ങളിൽ ഒരു വാരം",
                "grt": "Toe Skianirango anti ge·sa", "kha": "Shi taiew ha ki Proberb"},
    },
    "strength-5": {
        "title": {"hi": "कमज़ोरी में बल", "mr": "कमकुवतीत बल", "bn": "দুর্বলতায় বল",
                  "gu": "નબળાઈમાં બળ", "pa": "ਕਮਜ਼ੋਰੀ ਵਿੱਚ ਤਾਕਤ", "ta": "பலவீனத்தில் பலம்",
                  "te": "బలహీనతలో బలం", "kn": "ದೌರ್ಬಲ್ಯದಲ್ಲಿ ಬಲ", "ml": "ദൗർബല്യത്തിലെ ബലം",
                  "grt": "Chol gri onganio bil", "kha": "Ka bor ha ka jingtlop"},
        "sub": {"hi": "दिव्य बल के 5 दिन", "mr": "दैवी बलाचे 5 दिवस",
                "bn": "ঐশ্বরিক বলের ৫ দিন", "gu": "દૈવી બળના 5 દિવસ",
                "pa": "ਰੱਬੀ ਤਾਕਤ ਦੇ 5 ਦਿਨ", "ta": "தெய்வீக பலத்தின் 5 நாட்கள்",
                "te": "దైవిక బలం యొక్క 5 రోజులు", "kn": "ದೈವಿಕ ಬಲದ 5 ದಿನಗಳು",
                "ml": "ദൈവിക ബലത്തിന്റെ 5 ദിവസം",
                "grt": "Isolni bilni sal 5", "kha": "5 ki sngi jong ka bor ba kynja blei"},
    },
}

# Topic-chip labels per language (keys are the English topics in TOPIC_MAP).
TOPIC_I18N: dict[str, dict[str, str]] = {
    "Love":        {"hi": "प्रेम", "mr": "प्रेम", "bn": "ভালোবাসা", "gu": "પ્રેમ", "pa": "ਪਿਆਰ",
                    "ta": "அன்பு", "te": "ప్రేమ", "kn": "ಪ್ರೀತಿ", "ml": "സ്നേഹം",
                    "grt": "Ka·saani", "kha": "Jingieid"},
    "Faith":       {"hi": "विश्वास", "mr": "विश्वास", "bn": "বিশ্বাস", "gu": "વિશ્વાસ", "pa": "ਵਿਸ਼ਵਾਸ",
                    "ta": "விசுவாசம்", "te": "విశ్వాసం", "kn": "ವಿಶ್ವಾಸ", "ml": "വിശ്വാസം",
                    "grt": "Bebe ra·ani", "kha": "Jingngeit"},
    "Hope":        {"hi": "आशा", "mr": "आशा", "bn": "আশা", "gu": "આશા", "pa": "ਉਮੀਦ",
                    "ta": "நம்பிக்கை", "te": "నిరీక్షణ", "kn": "ಭರವಸೆ", "ml": "പ്രത്യാശ",
                    "grt": "Ka·dongani", "kha": "Jingkyrmen"},
    "Prayer":      {"hi": "प्रार्थना", "mr": "प्रार्थना", "bn": "প্রার্থনা", "gu": "પ્રાર્થના", "pa": "ਪ੍ਰਾਰਥਨਾ",
                    "ta": "ஜெபம்", "te": "ప్రార్థన", "kn": "ಪ್ರಾರ್ಥನೆ", "ml": "പ്രാർത്ഥന",
                    "grt": "Bi·ani", "kha": "Jingduwai"},
    "Strength":    {"hi": "बल", "mr": "बल", "bn": "বল", "gu": "બળ", "pa": "ਤਾਕਤ",
                    "ta": "பலம்", "te": "బలం", "kn": "ಬಲ", "ml": "ബലം",
                    "grt": "Bil", "kha": "Bor"},
    "Peace":       {"hi": "शांति", "mr": "शांती", "bn": "শান্তি", "gu": "શાંતિ", "pa": "ਸ਼ਾਂਤੀ",
                    "ta": "அமைதி", "te": "శాంతి", "kn": "ಶಾಂತಿ", "ml": "സമാധാനം",
                    "grt": "Tom·toman", "kha": "Suk"},
    "Grace":       {"hi": "अनुग्रह", "mr": "कृपा", "bn": "অনুগ্রহ", "gu": "કૃપા", "pa": "ਅਨੁਗ੍ਰਹਿ",
                    "ta": "கிருபை", "te": "కృప", "kn": "ಅನುಗ್ರಹ", "ml": "കൃപ",
                    "grt": "Patichiani", "kha": "Jingaiei"},
    "Forgiveness": {"hi": "क्षमा", "mr": "क्षमा", "bn": "ক্ষমা", "gu": "ક્ષમા", "pa": "ਮਾਫ਼ੀ",
                    "ta": "மன்னிப்பு", "te": "క్షమాపణ", "kn": "ಕ್ಷಮೆ", "ml": "ക്ഷമാപണം",
                    "grt": "Kema ka·ani", "kha": "Jingmap"},
    "Wisdom":      {"hi": "बुद्धि", "mr": "शहाणपण", "bn": "জ্ঞান", "gu": "જ્ઞાન", "pa": "ਸਿਆਣਪ",
                    "ta": "ஞானம்", "te": "జ్ఞానం", "kn": "ಜ್ಞಾನ", "ml": "ജ്ഞാനം",
                    "grt": "Gisik", "kha": "Jingstad"},
    "Joy":         {"hi": "आनन्द", "mr": "आनंद", "bn": "আনন্দ", "gu": "આનંદ", "pa": "ਖੁਸ਼ੀ",
                    "ta": "மகிழ்ச்சி", "te": "సంతోషం", "kn": "ಸಂತೋಷ", "ml": "സന്തോഷം",
                    "grt": "Kusi", "kha": "Jingkmen"},
}

def t(lang: str, key: str) -> str:
    """Translate a chrome string; falls back to English, then the key."""
    return (I18N.get(lang, {}).get(key) or I18N_MORE.get(lang, {}).get(key)
            or I18N_COMPONENTS.get(lang, {}).get(key)
            or I18N_UI.get(lang, {}).get(key)
            or I18N_V150.get(lang, {}).get(key)
            or I18N["en"].get(key) or I18N_MORE["en"].get(key)
            or I18N_COMPONENTS["en"].get(key)
            or I18N_UI["en"].get(key, key)
            or I18N_V150["en"].get(key, key))


def plan_day_title(lang: str, plan_id: str, day_no: int, day: dict) -> str:
    """Localized plan-day title; falls back to the English content."""
    return (PLAN_DAY_I18N.get(plan_id, {}).get(day_no, {}).get("t", {}).get(lang)
            or day["title"])


def plan_day_thought(lang: str, plan_id: str, day_no: int, day: dict) -> str:
    """Localized plan-day reflection; falls back to the English content."""
    return (PLAN_DAY_I18N.get(plan_id, {}).get(day_no, {}).get("th", {}).get(lang)
            or day["thought"])


def plan_title(lang: str, plan: dict) -> str:
    """Localized reading-plan title; falls back to the English content."""
    return PLAN_I18N.get(plan["id"], {}).get("title", {}).get(lang) or plan["title"]


def plan_subtitle(lang: str, plan: dict) -> str:
    """Localized reading-plan subtitle; falls back to the English content."""
    return PLAN_I18N.get(plan["id"], {}).get("sub", {}).get(lang) or plan["subtitle"]


def topic_label(lang: str, topic: str) -> str:
    """Localized topic-chip label; falls back to the English topic name."""
    return TOPIC_I18N.get(topic, {}).get(lang) or topic


def ui_font_for_language(lang: str) -> str | None:
    meta = next((m for m in all_translations().values() if m["lang"] == lang), None)
    return SCRIPT_FONTS.get(meta["script"]) if meta else None


# ---------------------------------------------------------------------------
# Storage configuration
# ---------------------------------------------------------------------------
# All data lives in local SQLite files inside the data directory
# (BIBLEVERSE_DATA_DIR, default ~/.bibleverse): bibleverse_users.db for user
# data (core.database) and bibleverse_content.db for Scripture content
# (core.bible_store).  No database server is required.
import os as _os  # noqa: E402

def _env(name: str, fallback: str = "") -> str:
    """Read a BIBLEVERSE_* environment variable with a default."""
    return _os.environ.get(f"BIBLEVERSE_{name}") or fallback

ADMIN_BOOTSTRAP = {
    "name": "BibleVerse Admin",
    "email": _os.environ.get("BIBLEVERSE_ADMIN_EMAIL", "admin@bibleverse.app"),
    # The bootstrap admin password is read from BIBLEVERSE_ADMIN_PASSWORD.
    # If unset/empty, ensure_admin_user() generates a strong random password
    # and prints it ONCE to stdout (so the operator can capture it from the
    # journald/container log on first boot).  Since v1.4.8 the empty string
    # is never accepted (it used to be hashed as-is: a critical auth hole;
    # see the v1.4.8 changelog and SECURITY.md).  The previous v1.4 default
    # ("BibleVerse@2026") shipped a known password in source.
    "password": _os.environ.get("BIBLEVERSE_ADMIN_PASSWORD", ""),
}

# Privacy-policy URL — required by app stores and DPDP/GDPR. Override per
# deployment with BIBLEVERSE_PRIVACY_URL. Empty string hides the link.
PRIVACY_URL = _os.environ.get("BIBLEVERSE_PRIVACY_URL", "")

# v1.4.0 (readiness review R-01): the VERSION of the privacy policy the
# register screen's consent gate records with each acceptance (users.
# consent_version).  Bump this string whenever the policy materially changes
# — the app then knows which accounts need a re-consent ask.
PRIVACY_POLICY_VERSION = _os.environ.get("BIBLEVERSE_PRIVACY_POLICY_VERSION", "2026-12-14")

# v1.4.0 (readiness review R-06): the giving/grievance contact surfaced on
# the Donate screen's Giving & refunds policy page.  The in-app privacy text
# promises "the address published on the support page" — this is that
# address; keep it reachable, or the promise in the policy is empty.
GIVING_CONTACT = _os.environ.get("BIBLEVERSE_GIVING_CONTACT", "")

# Optional Sentry DSN. When set, main.py initializes sentry_sdk on boot.
SENTRY_DSN = _os.environ.get("BIBLEVERSE_SENTRY_DSN", "")

# ---------------------------------------------------------------------------
# v1.6.0 — Advanced User Analytics & Admin Intelligence configuration.
# Analytics is opt-out (not opt-in): the deployment operator is the data
# controller, the collected payload is deliberately minimal (event types +
# UTC timestamps + platform/app version; NEVER note contents, search text,
# passwords or tokens — see analytics/schemas/event_schema.py), every reader
# can switch tracking off (Profile → Settings → "Share anonymous usage
# analytics", stored as extra.analytics_optout), and the whole subsystem
# dies with one environment variable.  All tuning knobs are env-driven so
# operators never need to touch source.
# ---------------------------------------------------------------------------
ANALYTICS = {
    # Deployment-level kill-switch: BIBLEVERSE_ANALYTICS_DISABLED=1 stops the
    # recorder AND the dashboard write path entirely (no rows, no HTTP).
    "enabled": _os.environ.get("BIBLEVERSE_ANALYTICS_DISABLED", "") != "1",
    # A session counts as "online" when its last activity is within this
    # many seconds (spec default: five minutes).
    "online_threshold_seconds": max(60, int(_os.environ.get(
        "BIBLEVERSE_ANALYTICS_ONLINE_SECONDS", "300") or "300")),
    # A session whose last activity is older than this is swept to
    # session_status='expired' by the aggregation worker (handles crashes
    # and killed browsers — sessions with no clean app_close).
    "session_expiry_seconds": max(300, int(_os.environ.get(
        "BIBLEVERSE_ANALYTICS_SESSION_EXPIRY_SECONDS", "1800") or "1800")),
    # Raw event retention. Older raw events are deleted by the cleanup
    # worker AFTER the corresponding daily/monthly aggregates exist.
    "event_retention_days": max(30, int(_os.environ.get(
        "BIBLEVERSE_ANALYTICS_EVENT_RETENTION_DAYS", "180") or "180")),
    "session_retention_days": max(60, int(_os.environ.get(
        "BIBLEVERSE_ANALYTICS_SESSION_RETENTION_DAYS", "365") or "365")),
    "daily_stats_retention_days": max(180, int(_os.environ.get(
        "BIBLEVERSE_ANALYTICS_STATS_RETENTION_DAYS", "730") or "730")),
    # Client → server flush tuning (desktop installs that sync to a server).
    "flush_interval_seconds": max(10, int(_os.environ.get(
        "BIBLEVERSE_ANALYTICS_FLUSH_SECONDS", "30") or "30")),
    "flush_batch_size": max(10, min(500, int(_os.environ.get(
        "BIBLEVERSE_ANALYTICS_FLUSH_BATCH", "200") or "200"))),
    # Server ingestion caps (mirror the event schema limits).
    "max_events_per_batch": 500,
    "max_metadata_bytes": 4096,
    # Engagement-metrics policy. Admin and declared test accounts never count
    # as "active users" (configurable per the analytics spec §6).
    "exclude_admin_accounts": _os.environ.get(
        "BIBLEVERSE_ANALYTICS_EXCLUDE_ADMIN", "1") == "1",
    "excluded_emails": [
        e.strip().lower() for e in
        _os.environ.get("BIBLEVERSE_ANALYTICS_EXCLUDE_EMAILS", "").split(",")
        if e.strip()
    ],
    # Dashboard read-cache TTL (seconds) — keeps chart re-renders cheap.
    "cache_ttl_seconds": max(10, int(_os.environ.get(
        "BIBLEVERSE_ANALYTICS_CACHE_SECONDS", "45") or "45")),
    # Where the client flush worker posts ("" disables sync; the value
    # mirrors core.sync_client.sync_url() so analytics follows the same
    # deployment the personal-data sync uses).
    "sync_url": _os.environ.get("BIBLEVERSE_SYNC_URL", ""),
}
