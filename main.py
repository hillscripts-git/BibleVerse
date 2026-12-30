# BibleVerse — Walk with the Word.  Read. Reflect. Grow.
#
# Flet entry point and application service: storage bootstrap, session,
# settings, routing stack, the five-tab shell and the premium bottom nav.
#
# Run on desktop:   python main.py
# Web:              python main.py --web [port]
# Visual walkthrough (screenshots to a folder): python main.py --shots /tmp/bibleverse-shots
# Build for Android: flet build apk   (see README.md)
from __future__ import annotations

import argparse
import asyncio
import os
import secrets
import shutil
import sys
import time
from typing import Optional

import flet as ft

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

# v1.4.7 hotfix: harden flet's event-type resolution against "[resolve error]"
# session crashes from a damaged/mismatched flet install.  Must run before any
# event can fire — see core/flet_compat.py for the full explanation.
import core.flet_compat  # noqa: E402,F401

import appconfig as cfg  # noqa: E402
from analytics import get_service  # noqa: E402  (v1.6.0 analytics subsystem)
from core import bible as biblemod  # noqa: E402
from core import litcal  # noqa: E402  (v1.0.8 calendar-day notifications)
from core import notify  # noqa: E402  (v1.0.8 welcome / welcome-back / event)
from core import ops  # noqa: E402
from core.store import open_user_store  # noqa: E402
from ui import admin as adminscr  # noqa: E402
from ui import auth_flow, bible as biblescr, compare as comparescr, discover, donate, feedback as feedbackscr, fundraise, home, library, memorize as memorizescr, profile, growth  # noqa: E402
from ui import study as studyscr  # noqa: E402  (v1.0.2 study tools, spec §4)
from ui import sermons as sermonsscr  # noqa: E402  (v1.0.2 pastor toolkit, spec §10)
from ui import sync as syncscr  # noqa: E402  (v1.0.2 cloud sync, spec §6)
from ui import components as C  # noqa: E402
from ui import design as D  # noqa: E402  (2026 premium design system)
from ui import theme  # noqa: E402
from ui.theme import Ink  # noqa: E402

# ---------------------------------------------------------------------------
# route registry
# ---------------------------------------------------------------------------
TAB_ROUTES = ["home", "bible", "discover", "library", "profile"]
NO_NAV_ROUTES = ["splash", "onboarding", "welcome", "register", "forgot"]


def _analytics_platform() -> str:
    """Coarse platform label for analytics events (windows/macos/linux/web/
    android/ios/unknown — no inference beyond what the runtime reports)."""
    try:
        from analytics.services.guest_tracker import current_platform
        return current_platform()
    except Exception:
        return "unknown"


def build_route(app, name: str, params: dict) -> ft.Control:
    if name == "splash":
        return auth_flow.splash(app)
    if name == "onboarding":
        # v1.2.3 (audit §4.7): deep-link params are user-influenced — never
        # let a non-numeric step crash the route build.
        try:
            _step = int(params.get("step", 0))
        except (TypeError, ValueError):
            _step = 0
        return auth_flow.onboarding(app, step=_step)
    if name == "welcome":
        return auth_flow.welcome(app)
    if name == "register":
        return auth_flow.register(app)
    if name == "forgot":
        return auth_flow.forgot(app)
    if name == "home":
        return home.home(app)
    if name == "bible":
        return biblescr.bible(app)
    if name == "search":
        return biblescr.search(app)
    if name == "discover":
        return discover.discover(app)
    if name == "plan_detail":
        return discover.plan_detail(app)
    if name == "devotional":
        return discover.devotional(app)
    if name == "memorize":
        return memorizescr.memorize(app)
    if name == "memorize_trainer":
        return memorizescr.trainer(app)
    if name == "library":
        return library.library(app)
    if name == "profile":
        return profile.profile(app)
    if name == "statistics":
        return profile.statistics(app)
    if name == "settings":
        return profile.settings(app)
    if name == "appearance":
        return profile.appearance(app)
    if name == "reading_prefs":
        return profile.reading_prefs(app)
    if name == "notifications":
        return profile.notifications(app)
    if name == "help":
        return profile.help_screen(app)
    # v1.3.2 — user suggestions & feedback (Profile → Suggest & Feedback)
    if name == "feedback":
        return feedbackscr.feedback(app)
    if name == "about":
        return profile.about(app)
    if name == "donate":
        return donate.donate(app)
    # v1.2.8 — fundraising appeals (admin → disaster-relief campaigns)
    if name == "fundraiser":
        return fundraise.fundraiser(app)
    if name == "admin":
        return adminscr.admin(app)
    if name == "prayer_journal":
        return growth.prayer_journal(app)
    if name == "bible_quiz":
        return growth.bible_quiz(app)
    if name == "wallpaper_studio":
        return growth.wallpaper_studio(app)
    if name == "collections":
        return growth.collections(app)
    # v1.0.7 — compare translations (replaces the duplicated daily-verse-cards tile)
    if name == "compare":
        return comparescr.compare(app)
    # v1.0.2 — study tools & ministry toolkit (spec §4, §10, §8, §12)
    if name == "study":
        return studyscr.study(app)
    if name == "dictionary":
        return studyscr.dictionary(app)
    if name == "chapter_insights":
        return studyscr.chapter_insights(app)
    if name == "timeline":
        return studyscr.timeline(app)
    if name == "ai_assist":
        return studyscr.ai_assist(app)
    if name == "sermons":
        return sermonsscr.sermons(app)
    if name == "sync":
        return syncscr.sync(app)
    if name == "community":
        return studyscr.community(app)
    lang = app.settings.get("language", "en")
    return C.empty_state(Ink(app.page), ft.Icons.ERROR_OUTLINE,
                         cfg.t(lang, "lost_t"), cfg.t(lang, "lost_s"))


_NAV_ITEMS = [
    ("home", "home", ft.Icons.HOME_OUTLINED, ft.Icons.HOME),
    ("bible", "bible", ft.Icons.MENU_BOOK_OUTLINED, ft.Icons.MENU_BOOK),
    ("discover", "discover", ft.Icons.EXPLORE_OUTLINED, ft.Icons.EXPLORE),
    ("library", "library", ft.Icons.COLLECTIONS_BOOKMARK_OUTLINED, ft.Icons.COLLECTIONS_BOOKMARK),
    ("profile", "profile", ft.Icons.PERSON_OUTLINE, ft.Icons.PERSON),
]


def merge_guest_settings(stored: dict | None, defaults: dict, extra_defaults: dict,
                         *, default_language: str = "",
                         default_goal: str = "") -> dict:
    """Build a guest's settings from the persisted row (v1.4.8).

    Previously enter_guest() fetched the stored settings and threw them away,
    so every guest session reset to hard defaults.  The merge order is:

      1. factory defaults,
      2. the guest's stored settings (persisted choices win),
      3. deployment fallbacks (the default_language / default_goal state keys)
         ONLY where the stored row carries no customization — a fresh guest
         row reads as language 'en', so a deployment default would otherwise
         be shadowed by the factory value.

    Kept as a pure function so tests can drive it without a Flet page.
    """
    settings = dict(defaults)
    stored_extra: dict = {}
    if isinstance(stored, dict):
        for key, value in stored.items():
            if key == "extra":
                continue
            if key in settings and value is not None:
                settings[key] = value
        raw_extra = stored.get("extra")
        if isinstance(raw_extra, dict):
            stored_extra = raw_extra
    settings["extra"] = {**dict(extra_defaults), **stored_extra}
    # deployment-level language fallback: only when the guest row carries no
    # explicit (non-factory) choice and the state key names a known language
    if default_language in cfg.UI_LANGUAGES and settings.get("language") in (None, "", "en"):
        settings["language"] = default_language
    # deployment-level goal fallback: only when the STORED row never saved a
    # daily_goal (factory injection into a fresh row must not shadow it)
    if default_goal and str(default_goal).isdigit() and int(default_goal) > 0 \
            and "daily_goal" not in stored_extra:
        settings["extra"]["daily_goal"] = int(default_goal)
    return settings


class BibleVerseApp:
    """Application service shared by every screen."""

    def __init__(self, page: ft.Page, data_dir: str | None = None,
                 assets_dir: str | None = None):
        self.page = page
        self.assets_dir = assets_dir or os.path.join(BASE_DIR, "assets")
        self.data_dir = data_dir or self._resolve_data_dir()
        os.makedirs(self.data_dir, exist_ok=True)

        # translations installed from the translation server live in
        # <data_dir>/translations and are re-registered on every launch
        biblemod.set_user_json_dir(os.path.join(self.data_dir, "translations"))
        biblemod.load_installed_registry()

        # Scripture content database lives next to the user-data store
        from core import bible_store as _bstore
        _bstore.set_db_path(os.path.join(self.data_dir, "bibleverse_content.db"))

        # user data: the local SQLite store (the only backend — every device
        # is local-first).  Scripture content is read from the SQLite content
        # store (core.bible) with bundled-JSON fallback.
        self._server_db, self.backend_desc = open_user_store(self.data_dir)
        self.db = self._server_db
        try:
            self.db.ensure_admin_user()
        except Exception:
            pass
        # v1.6.16 (review M4): the personal SQLite store has a safety net —
        # one VACUUM-INTO snapshot per day into <data dir>/backups/, newest
        # 5 kept.  Server deployments keep scripts/backup.sh.
        try:
            self.db.backup_personal_store()
        except Exception:
            pass  # a failed backup must never break the boot

        # per-device identity + session token (lives in the app data dir)
        self.device_id = self._load_or_create_device_id()
        token = self._load_session_token()
        uid = self.db.validate_session(token) if token else None
        if not uid:
            self._clear_session_token()

        # session
        self.session_token = token if uid else None
        self.user_id = uid
        self.is_guest = False
        self.current_user = self.db.get_user(self.user_id) if self.user_id else None
        self.settings = (self.db.get_settings(self.user_id) if self.user_id
                         else dict(cfg.SETTINGS_DEFAULTS))
        if not self.user_id:
            # first-run language chosen in the setup wizard persists locally
            saved = self.db.get_state("default_language")
            if saved in cfg.UI_LANGUAGES:
                self.settings["language"] = saved
        self.settings.setdefault("extra", dict(cfg.EXTRA_DEFAULTS))
        # v1.0.9: accounts still sitting on the pre-1.0.9 typography defaults
        # (16sp / 1.6) move to the new compact defaults once; customised
        # values are never touched.  See cfg.remap_old_typography_defaults.
        if self.user_id and cfg.remap_old_typography_defaults(self.settings):
            self.db.update_settings(self.user_id, self.settings)
        self.stack: list[dict] = []
        self._library_tab = "bookmarks"
        self._walkthrough: list[str] | None = None
        # v1.3.0 responsive shell: signature of the last rendered breakpoint
        # (size_class, orientation) — page resize events re-render only when
        # this flips, exactly like a CSS media query re-applying its rules.
        self._last_size_sig: tuple[str, str] | None = None

        # v1.6.0 — analytics subsystem (spec §3): one service wired to the
        # local SQLite store.  Recording is opt-out and never raises.
        self.analytics = get_service(self._server_db, data_dir=self.data_dir,
                                     device_id=self.device_id)
        self.analytics._session_token_provider = lambda: self.session_token
        self._analytics_session_id: str | None = None

    # ------------------------------------------------------------ analytics
    def track(self, event_type: str, **metadata) -> None:
        """Central analytics hook for the UI layer (spec §5).  Never raises,
        never blocks reading — a broken tracker must not break the app."""
        try:
            self.analytics.track(
                event_type,
                anonymous_id=self.device_id,
                user_id=None if self.is_guest else self.user_id,
                session_id=self._analytics_session_id,
                platform=_analytics_platform(),
                app_version=cfg.APP_VERSION,
                metadata=metadata,
                settings=self.settings)
        except Exception:
            pass

    # ------------------------------------------------------- device + sessions
    def _device_file(self, name: str) -> str:
        return os.path.join(self.data_dir, name)

    def _load_or_create_device_id(self) -> str:
        """Stable per-install identifier used as the auth_sessions.device key."""
        path = self._device_file("device.id")
        try:
            with open(path, encoding="utf-8") as fh:
                device_id = fh.read().strip()
            if device_id:
                return device_id
        except OSError:
            pass
        device_id = "dev_" + secrets.token_hex(8)
        try:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(device_id)
        except OSError:
            pass
        return device_id

    def _load_session_token(self) -> str | None:
        try:
            with open(self._device_file("session.token"), encoding="utf-8") as fh:
                token = fh.read().strip()
            return token or None
        except OSError:
            return None

    def _save_session_token(self, token: str | None) -> None:
        try:
            if token:
                with open(self._device_file("session.token"), "w", encoding="utf-8") as fh:
                    fh.write(token)
            else:
                os.remove(self._device_file("session.token"))
        except OSError:
            pass

    def _clear_session_token(self) -> None:
        self._save_session_token(None)

    def _load_or_create_guest_id(self) -> str:
        """Per-device guest identity — guests on different devices (and
        different guests on one device over time) never share data rows."""
        path = self._device_file("guest.id")
        try:
            with open(path, encoding="utf-8") as fh:
                guest_id = fh.read().strip()
            if guest_id:
                return guest_id
        except OSError:
            pass
        guest_id = "guest_" + secrets.token_hex(8)
        try:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(guest_id)
        except OSError:
            pass
        return guest_id

    @property
    def server_db(self):
        """The user-data store — the local SQLite database.

        The auth screens (sign in, create account, forgot password) route
        through this property instead of self.db so auth operations always
        target the persistent store, never a transient session state.
        """
        return self._server_db

    # ------------------------------------------------------------------ paths
    @staticmethod
    def _resolve_data_dir() -> str:
        env = (os.environ.get("BIBLEVERSE_DATA_DIR")
               or os.environ.get("BIBLE_DATA_DIR"))
        if env:
            return env
        home = os.path.expanduser("~")
        # B108: /tmp here is a last-resort fallback probed for writability
        # before use, and contains no secrets — accepted, marked for bandit.
        for candidate in (os.path.join(home, ".bibleverse"),
                          os.path.join(BASE_DIR, "bibleverse_data"),
                          "/tmp/bibleverse_data"):  # nosec B108
            try:
                os.makedirs(candidate, exist_ok=True)
                probe = os.path.join(candidate, ".w")
                with open(probe, "w", encoding="utf-8") as fh:
                    fh.write("ok")
                os.remove(probe)
                return candidate
            except OSError:
                continue
        return "/tmp/bibleverse_data"  # nosec B108 — see comment above

    # ------------------------------------------------------------------ theming
    @property
    def ink(self) -> Ink:
        return Ink(self.page, self.settings)

    def apply_settings(self, patch: dict) -> None:
        # work on a copy — update_settings must not mutate the caller's dict
        patch = dict(patch)
        extra = patch.pop("extra", None)
        if self.user_id and not self.is_guest:
            db_patch = patch if extra is None else {**patch, "extra": extra}
            self.db.update_settings(self.user_id, db_patch)
        self.settings.update(patch)
        if extra is not None:
            # merge (not replace) so unrelated extra keys survive
            self.settings.setdefault("extra", {}).update(extra)
        theme.apply_theme(self.page, self.settings)
        if "language" in patch:
            self._sync_language()
            # v1.4.0: the stored welcome notification re-renders in the new
            # language immediately — the reader must not see the old words
            # until the next app start.
            self.refresh_welcome_notification()
            # v1.6.0 analytics: language distribution (spec §5/§9.7)
            try:
                self.track("language_changed",
                           metadata={"language": str(patch["language"])[:16]})
            except Exception:
                pass
        if "translation" in patch:
            tid = patch["translation"]
            if not biblemod.set_translation(tid):
                C.toast(self.page,
                        cfg.t(self.settings.get("language", "en"), "toast_unbundled").format(
                            label=cfg.translation_meta(tid).get("file", tid)),
                        error=True, ink=self.ink)
                biblemod.set_translation("kjv")
                self.settings["translation"] = "kjv"
        # language / translation changes must re-render immediately so the
        # chrome and the verses on screen follow without a manual refresh
        if "language" in patch or "translation" in patch:
            self.render()

    def open_translation_picker(self) -> None:
        biblescr._translation_sheet(self, self.ink)

    def _sync_language(self) -> None:
        """Keep the engine's book-name language in step with the chrome."""
        biblemod.set_ui_language(self.settings.get("language", "en"))

    def set_extra(self, patch: dict) -> None:
        """Merge `patch` into the user's `extra` settings (DB + in-memory).

        The in-memory update matters for signed-in users too: without it the
        reading-settings toggles (parallel view, notifications, custom reader
        colours) would visually revert on the next refresh.  Guests persist
        as well (UX review R7.1: the coach mark must not reappear every
        session) — the per-device guest id keeps their rows isolated.
        """
        if self.user_id:
            self.db.update_settings(self.user_id, {"extra": patch})
        self.settings.setdefault("extra", {}).update(patch)
        self.refresh()

    def pair_scripture_language(self, lang: str) -> None:
        """Activate the bundled scripture translation matching the interface
        language (UX review R4.1): हिन्दी -> Hindi IRV, English -> KJV.

        Only called from first-run contexts (onboarding, pre-signin welcome,
        and once when the language choice carries into a new account) so a
        deliberate translation choice is never overridden later.  Languages
        without a usable bundled corpus keep the current translation — the
        picker shows them as COMING SOON (R4.2) instead of pretending.
        """
        tid = next((t for t, meta in cfg.all_translations().items()
                    if meta.get("lang") == lang and biblemod.translation_available(t)),
                   None)
        if tid and tid != biblemod.current_translation():
            self.apply_settings({"translation": tid})

    # ------------------------------------------------------------------ flow
    def start(self) -> None:
        page = self.page
        page.title = f"{cfg.APP_NAME} — {cfg.APP_TAGLINE}"
        page.padding = 0
        page.spacing = 0
        page.bgcolor = None

        page.fonts = {
            theme.FONT_SANS: "fonts/DejaVuSans.ttf",
            theme.FONT_SANS_BOLD: "fonts/DejaVuSans-Bold.ttf",
            theme.FONT_SERIF: "fonts/DejaVuSerif.ttf",
            theme.FONT_SERIF_BOLD: "fonts/DejaVuSerif-Bold.ttf",
            **{family: f"fonts/indic/{family.replace(' ', '')}-Regular.ttf"
               for family in cfg.SCRIPT_FONTS.values() if family},
            **{family + " Bold": f"fonts/indic/{family.replace(' ', '')}-Bold.ttf"
               for family in cfg.SCRIPT_FONTS.values() if family},
        }
        theme.apply_theme(page, self.settings)
        # activate the stored scripture translation (loads its JSON corpus)
        # v1.6.8 fix (ER-13): if the stored corpus is unavailable (deleted /
        # corrupt user-installed pack), fall back to the bundled KJV instead
        # of keeping a dead id that makes every get_verse() read empty.
        if not biblemod.set_translation(self.settings.get("translation", "kjv")):
            biblemod.set_translation("kjv")
            self.settings["translation"] = "kjv"
        self._sync_language()
        # build the full-text search index off the UI thread so the first
        # search never freezes the interface (fixes the lazy-build stall)
        _tid = self.settings.get("translation", "kjv")
        page.run_thread(lambda: biblemod.preload_search_index(_tid))

        # v1.4.0 (R-16): minimum-version nudge — when the translation-server
        # catalog advertises a newer minimum version than this build, drop a
        # dismissible notification into the user's inbox (once per version;
        # the deterministic nid makes re-runs idempotent).  Web deployments
        # always serve the current build, so in practice this fires for
        # lagging Android/desktop installs only.  Best-effort: any failure
        # (offline, no catalog configured) is silent.
        if self.user_id and cfg.CATALOG_URL:
            def _version_nudge():
                try:
                    from core import catalog as catalogmod
                    doc, _entries, _url = catalogmod.fetch_catalog_document(timeout=8.0)
                    minimum = catalogmod.advertised_minimum_version(doc)
                    if minimum and catalogmod.version_is_older(minimum, cfg.APP_VERSION):
                        self.db.add_system_notification(
                            self.user_id,
                            f"BibleVerse {minimum} is available",
                            f"This device is running {cfg.APP_VERSION}. The server "
                            f"recommends at least {minimum} — update the app when "
                            "convenient to keep receiving translation updates.",
                            kind="event",
                            nid=f"update-nudge-{minimum}",
                        )
                except Exception:
                    pass  # offline / no catalog — never surface this as an error
            page.run_thread(_version_nudge)

        # audio (Listen) works only where pyttsx3 + OS speech drivers exist,
        # and only when the feature flag is on (v1.1.0: flag ships False, so
        # the headphones/speed UI stays hidden until audio ships)
        try:
            import pyttsx3  # noqa: F401 — optional dependency
            _pyttsx3_ok = True
        except Exception:
            _pyttsx3_ok = False
        from core.store import _is_mobile_platform
        self.tts_available = (cfg.AUDIO_ENABLED and _pyttsx3_ok
                              and not _is_mobile_platform())

        try:  # phone-like window on desktop builds
            page.window.width = 412
            page.window.height = 900
            page.window.min_width = 360
            page.window.min_height = 640
            page.window.title_bar_hidden = False
            # Desktop window / taskbar icon. Flet's `window.icon` takes a
            # path to an .ico file and is applied by the native window
            # manager — it has effect on Windows desktop builds (see Flet
            # Window docs); macOS/Linux use the bundled .icns/.png at
            # packaging time, so this is a no-op there. The path must be
            # absolute (asset-relative paths are not resolved for window
            # icons), so resolve it from BASE_DIR and only set it when the
            # file actually ships with the app.
            _icon_path = os.path.join(BASE_DIR, "assets", "icon.ico")
            if os.path.isfile(_icon_path):
                page.window.icon = _icon_path
        except Exception:
            pass

        page.on_keyboard_event = self._on_key
        # v1.3.0 responsive: reflow the shell when the window/browser viewport
        # crosses a breakpoint (phone portrait -> tablet -> desktop, or a
        # portrait/landscape flip).  Within one class, resizes are ignored —
        # the layout stretches naturally like a fluid web page.
        try:
            page.on_resize = self._on_resize
        except Exception:
            pass

        # v1.6.0 analytics: session start + app_open + background/foreground
        # lifecycle events (Flet 1.x app-lifecycle state changes; guarded —
        # the attribute only exists where the runtime supports it).
        try:
            self._analytics_session_id = self.analytics.app_started(
                user_id=None if self.is_guest else self.user_id,
                guest_id=(self._load_or_create_guest_id()
                          if self.is_guest else None),
                app_version=cfg.APP_VERSION, settings=self.settings,
                platform=_analytics_platform())
        except Exception:
            self._analytics_session_id = None
        try:
            page.on_app_lifecycle_state_change = self._on_lifecycle_state
        except Exception:
            pass

        self.go("splash")

    def _on_lifecycle_state(self, e) -> None:
        """Flet app-lifecycle bridge for app_background / app_foreground."""
        try:
            state = getattr(getattr(e, "data", None), "name", "").upper()
        except Exception:
            state = ""
        if state in ("HIDDEN", "PAUSED", "INACTIVE"):
            self.analytics.app_background(settings=self.settings)
        elif state in ("SHOWED", "RESUMED"):
            self.analytics.app_foreground(settings=self.settings)

    def after_splash(self) -> None:
        if self.user_id:
            self.go_tab("home")
            self.ensure_event_notification()  # v1.0.8 calendar-day verse
            self.refresh_welcome_notification()  # v1.4.0: welcome follows the language
            return
        onboarding_done = self.db.get_state("onboarding_done")
        if not onboarding_done:
            self.go("onboarding")
        else:
            self.show_welcome()

    def show_welcome(self) -> None:
        self.db.set_state("onboarding_done", "1")
        self.stack = [{"name": "welcome", "params": {}}]
        self.render()

    def complete_auth(self, user: dict, mode: str = "login") -> None:
        """Finish sign-in / registration.

        v1.6.0: `mode` ("login"|"register") drives the analytics auth events
        and the guest→account conversion (spec §4/§5).  The default keeps
        every existing caller (and tests) working unchanged."""
        was_guest = self.is_guest
        prev_guest_id = self.user_id if self.is_guest else None
        self.user_id = user["id"]
        self.is_guest = False
        self.current_user = user
        # per-device session: token lives in auth_sessions + the local file
        try:
            self.session_token = self.db.set_session(self.user_id, device=self.device_id)
            self._save_session_token(self.session_token)
        except Exception:
            self.session_token = None
        self.settings = self.db.get_settings(self.user_id)
        # v1.0.9 one-time typography default reset for restored accounts.
        try:
            if cfg.remap_old_typography_defaults(self.settings):
                self.db.update_settings(self.user_id, self.settings)
        except Exception:
            pass
        try:
            saved = self.db.get_state("default_language")
            if saved in cfg.UI_LANGUAGES and self.settings.get("language", "en") == "en":
                # a language picked during first-run setup carries into the account
                self.db.update_settings(self.user_id, {"language": saved})
                self.settings["language"] = saved
            # ...and so does its scripture pairing (R4.1) — only when the
            # account has never read anything but the bundled default
            if (saved in cfg.UI_LANGUAGES
                    and self.settings.get("translation", "kjv") == "kjv"):
                self.pair_scripture_language(self.settings.get("language", "en"))
                if biblemod.current_translation() != "kjv":
                    self.db.update_settings(self.user_id,
                                            {"translation": biblemod.current_translation()})
            # v1.1.0: a daily reading goal picked during onboarding carries in
            # too — but never overwrites a goal the account already has.
            saved_goal = self.db.get_state("default_goal")
            if saved_goal and saved_goal.isdigit() and int(saved_goal) > 0:
                extra = self.settings.setdefault("extra", {})
                if not int(extra.get("daily_goal") or 0):
                    self.db.update_settings(self.user_id, {"extra": {"daily_goal": int(saved_goal)}})
                    extra["daily_goal"] = int(saved_goal)
        except Exception:
            pass
        theme.apply_theme(self.page, self.settings)
        self._sync_language()
        # v1.6.0 analytics: attach the account to the live session, record
        # the auth event, and — when this device ran as a guest first —
        # convert the anonymous identity to the account (conversion is
        # idempotent per (installation, user) pair; history is preserved via
        # the conversion map, never rewritten).
        try:
            self.analytics.sessions_mgr.attach_user(self.user_id)
        except Exception:
            pass
        try:
            if mode == "register":
                self.track_now("user_registered", user_id=self.user_id,
                               metadata={"guest_id": prev_guest_id or ""})
            else:
                self.track_now("user_login", user_id=self.user_id)
            if was_guest:
                conv = self.analytics.conversions.convert(
                    installation_id=self.device_id, user_id=self.user_id,
                    guest_id=prev_guest_id,
                    session_id=self._analytics_session_id,
                    platform=_analytics_platform(), app_version=cfg.APP_VERSION)
                if conv.get("recorded"):
                    self.track_now("guest_converted", user_id=self.user_id,
                                   metadata={"guest_id": prev_guest_id or ""})
        except Exception:
            pass
        self.go_tab("home")
        self.ensure_event_notification()
        self.refresh_welcome_notification()  # v1.4.0: welcome follows the language
        first = (user.get("name") or "friend").split()[0]
        C.toast(self.page, cfg.t(self.settings.get("language", "en"), "toast_welcome").format(name=first),
                ink=self.ink)

    # ------------------------------------------------- system notifications (v1.0.8)
    def notify_welcome(self, name: str, lang: str) -> None:
        """A brand-new account receives a welcome notification (requirement 1).
        Never raises — a notification must not break registration."""
        try:
            if not self.user_id:
                return
            title, body = notify.welcome_message(name, lang)
            self.db.add_system_notification(
                self.user_id, title, body, kind="welcome",
                nid=notify.welcome_notification_id(self.user_id))
        except Exception:
            pass

    def notify_welcome_back(self, user: dict, lang: str) -> None:
        """Sign-in after a week or more away ⇒ "Welcome back" notification
        (requirement 2).  ``user`` is the store's login() result carrying the
        transient ``away_days`` gap.  Never raises."""
        try:
            away = user.get("away_days")
            if not away or away < notify.WELCOME_BACK_AFTER_DAYS:
                return
            # honest, data-driven "pick up where you left off" line
            place = None
            try:
                book = biblemod.get_book(self.settings.get("last_book", 43))
                if book:
                    place = (f"{biblemod.display_name(book)} "
                             f"{self.settings.get('last_chapter', 3)}")
            except Exception:
                place = None
            title, body = notify.welcome_back_message(user.get("name"), lang,
                                                      away, place)
            self.db.add_system_notification(
                user["id"], title, body, kind="comeback",
                nid=notify.welcome_back_id(user["id"]))
        except Exception:
            pass

    def refresh_welcome_notification(self) -> None:
        """v1.4.0 (user request: "welcoming message should be in 12 different
        language selected by user"): the welcome notification is composed ONCE
        at registration, in the language active then — a reader who switches
        chrome language afterwards saw the old words forever (the screenshot's
        English welcome card inside a Hindi app).  The deterministic welcome
        id makes this an in-place re-render: same row, same read/dismiss
        state, words re-composed in the CURRENT language with the CURRENT
        display name.  Runs on app start, on sign-in and whenever the
        language setting changes; never raises, never creates a row for a
        reader who has none (guests), and never overwrites a name it cannot
        look up."""
        try:
            if not self.user_id or not self.current_user:
                return
            # never overwrite the words with a name we cannot look up —
            # welcome_message would fall back to "friend" and rewrite history
            if not (self.current_user.get("name") or "").strip():
                return
            lang = self.settings.get("language", "en")
            title, body = notify.welcome_message(
                self.current_user.get("name") or "", lang)
            nid = notify.welcome_notification_id(self.user_id)
            mine = next((r for r in self.db.list_broadcasts_for_user(
                             self.user_id, limit=100)
                         if r.get("id") == nid), None)
            if not mine:
                return                       # no welcome row (e.g. guests): none to refresh
            if mine.get("title") == title and mine.get("body") == body:
                return                       # already in the current language: idempotent no-op
            self.db.add_system_notification(
                self.user_id, title, body, kind="welcome", nid=nid, upsert=True)
        except Exception:
            pass

    def ensure_event_notification(self) -> None:
        """On an important calendar day — Good Friday, Easter, Christmas,
        Mother's Day … — deliver a notification with the day's Bible verse
        (requirement 3, via core.litcal + core.bible).  Fires once per
        event, year and account (deterministic id), on app start and after
        every sign-in / guest entry.  Never raises."""
        try:
            if not self.user_id:
                return
            ev = litcal.today_event()
            if not ev:
                return
            lang = self.settings.get("language", "en")
            ref = ev.get("ref") or ""
            verse = None
            resolved = biblemod.resolve_ref(ref)
            if resolved:
                verse = biblemod.get_verse(resolved["book_id"], resolved["chapter"],
                                           resolved["verse"],
                                           self.settings.get("translation", "kjv"))
            title, body = notify.event_message(
                litcal.event_label(ev["key"], lang), ref, verse, lang)
            self.db.add_system_notification(
                self.user_id, title, body, kind="event",
                nid=notify.event_notification_id(ev["key"], ev["date"].year,
                                                 self.user_id))
        except Exception:
            pass

    def enter_guest(self) -> None:
        self.user_id = self._load_or_create_guest_id()
        self.is_guest = True
        self.current_user = None
        self.session_token = None
        # v1.4.8 FIX (UX review R7.1 regression): the persisted guest settings
        # were FETCHED and then DISCARDED — every guest session started from
        # hard defaults, so bookmark folders, the dismissed coach mark, the
        # ambient-motion preference and audio_speed reset on every run, even
        # though set_extra() documents that guests persist.  The stored
        # settings now win over defaults; the deployment-level fallbacks
        # (default_language / default_goal state keys) still apply for a
        # guest row that carries no customization.
        try:
            stored = self.db.get_settings(self.user_id)
        except Exception:
            stored = None
        try:
            default_language = self.db.get_state("default_language")
        except Exception:
            default_language = ""
        try:
            default_goal = self.db.get_state("default_goal") or ""
        except Exception:
            default_goal = ""
        self.settings = merge_guest_settings(
            stored, cfg.SETTINGS_DEFAULTS, cfg.EXTRA_DEFAULTS,
            default_language=default_language, default_goal=default_goal)
        theme.apply_theme(self.page, self.settings)
        self._sync_language()
        # v1.6.0 analytics: guest session started (spec §5) — the anonymous
        # installation identity is touched and the event recorded (opt-out
        # honoured inside track()).
        try:
            self.analytics.guests.guest_session_started(
                self.user_id, self._analytics_session_id or "",
                app_version=cfg.APP_VERSION)
            self.track_now("guest_session_started",
                           metadata={"guest_id": self.user_id})
        except Exception:
            pass
        self.go_tab("home")
        self.ensure_event_notification()
        C.toast(self.page, cfg.t(self.settings.get("language", "en"), "toast_guest"),
                ink=self.ink)

    def track_now(self, event_type: str, *, metadata: dict | None = None,
                  user_id: str | None = None) -> None:
        """Durable variant of track() (flushes the buffer immediately) for
        auth-lifecycle events that must survive a sudden exit."""
        try:
            self.analytics.track_now(
                event_type,
                anonymous_id=self.device_id,
                user_id=None if self.is_guest else (user_id or self.user_id),
                session_id=self._analytics_session_id,
                platform=_analytics_platform(),
                app_version=cfg.APP_VERSION,
                metadata=metadata or {},
                settings=self.settings)
        except Exception:
            pass

    def logout(self) -> None:
        was_user = self.user_id if not self.is_guest else None
        if self.session_token:
            # guests have no server-side session; only revoke a real token so
            # a guest sign-out can never clear another user's sessions
            try:
                self.db.logout(self.session_token)
            except Exception:
                pass
            self._clear_session_token()
        self.session_token = None
        self.user_id = None
        self.is_guest = False
        self.current_user = None
        self.settings = dict(cfg.SETTINGS_DEFAULTS)
        self.settings["extra"] = dict(cfg.EXTRA_DEFAULTS)
        theme.apply_theme(self.page, self.settings)
        self._sync_language()
        # v1.6.0 analytics: sign-out detaches the account from the live
        # session (the session itself continues for the app run).
        try:
            self.track_now("user_logout", user_id=was_user)
        except Exception:
            pass
        try:
            self.analytics.sessions_mgr.attach_user(None)
        except Exception:
            pass
        self.show_welcome()
        C.toast(self.page, cfg.t(self.settings.get("language", "en"), "toast_out"), ink=self.ink)

    # ------------------------------------------------------------------ routing
    def go(self, name: str, replace: bool = False, **params) -> None:
        # v1.4.0 fix (reading-plan pager): `replace=True` swaps the CURRENT
        # screen in place instead of pushing.  The devotional Day -> / <- Day
        # buttons used plain go(), so paging through a plan buried the plan
        # list under one stack entry PER day visited and the back arrow
        # replayed the whole day history; now back returns straight to the
        # plan.  No existing caller changes behaviour (default stays push).
        entry = {"name": name, "params": params}
        top = self.stack[-1] if self.stack else None
        if replace and self.stack:
            self.stack[-1] = entry
        # v1.6.8 fix (BG-17): a same-name/same-params push is always
        # redundant — a double-tap on any card used to push two identical
        # entries, so Back re-showed the same screen.
        elif not (top and top["name"] == name and top["params"] == params):
            self.stack.append(entry)
        self.render()

    def go_tab(self, name: str) -> None:
        self.stack = [{"name": name, "params": {}}]
        self.render()

    def back(self) -> None:
        if len(self.stack) > 1:
            self.stack.pop()
            self.render()

    def refresh(self) -> None:
        self.render()

    # ------------------------------------------------------------------ helpers
    def open_bible_at(self, book_id: int, chapter: int, verse: int | None = None,
                      replace: bool = False) -> None:
        # v1.5.0 (UX pass R-1): the old implementation REPLACED the whole
        # stack with a single bible entry, so after opening a verse from
        # Home / search / bookmarks / cross-refs the system back button had
        # nowhere to go — the cross-reference sheet even promises "Back
        # returns to the original verse" while the code destroyed that path.
        # Deep links now PUSH the reader onto the current stack (back returns
        # to the source screen), while in-reader navigation (chapter
        # prev/next, swipe, the chapter grid) passes replace=True so paging
        # never stacks one entry per chapter — the same fix the devotional
        # pager got in v1.4.0.  A duplicate top is swapped in place and the
        # stack is capped so long cross-ref chains stay bounded.
        entry = {"name": "bible", "params": {"book_id": book_id, "chapter": chapter,
                                             "verse": verse}}
        top = self.stack[-1] if self.stack else None
        same_chapter = (top is not None and top["name"] == "bible"
                        and top["params"].get("book_id") == book_id
                        and top["params"].get("chapter") == chapter)
        if replace or same_chapter:
            if self.stack:
                self.stack[-1] = entry
            else:
                self.stack.append(entry)
        else:
            self.stack.append(entry)
            if len(self.stack) > 16:          # bound deep cross-ref chains
                del self.stack[:len(self.stack) - 8]
        self.render()

    def open_verse(self, book_id: int, chapter: int, verse: int) -> None:
        self.open_bible_at(book_id, chapter, verse)

    def open_ref(self, ref: str) -> None:
        r = biblemod.resolve_ref(ref)
        if r:
            self.open_verse(r["book_id"], r["chapter"], r["verse"])
        else:
            C.toast(self.page, cfg.t(self.settings.get("language", "en"), "toast_bad_ref").format(ref=ref),
                    error=True, ink=self.ink)

    def open_topic(self, topic: str) -> None:
        discover.open_topic_sheet(self, topic)

    def toast(self, message: str, error: bool = False) -> None:
        C.toast(self.page, message, error=error, ink=self.ink)

    # ------------------------------------------------------------------ rendering
    def render(self) -> None:
        page = self.page
        ink = self.ink
        page.bgcolor = ink.bg

        if not self.stack:
            self.stack = [{"name": "splash", "params": {}}]
        top = self.stack[-1]
        name = top["name"]
        body = build_route(self, name, top.get("params", {}))
        root = self.shell(body, name, ink)

        page.controls.clear()
        page.add(root)
        # v1.6.8 fix (ER-10): this is the chokepoint every navigation path
        # goes through; a bare update that fires during teardown raised an
        # uncaught AssertionError and killed the whole navigation handler.
        try:
            page.update()
        except AssertionError:
            pass
        self._last_size_sig = theme.size_sig(page)

    def _on_resize(self, e=None) -> None:
        """v1.3.0 responsive: viewport crossed a breakpoint (or flipped
        orientation) — rebuild so the shell reflows.  Same-class resize
        events are ignored; the fluid layout stretches without a rebuild."""
        try:
            sig = theme.size_sig(self.page)
        except Exception:
            return
        if sig != self._last_size_sig:
            self._last_size_sig = sig
            if self.stack:
                self.render()

    # ------------------------------------------------------------------ responsive shell
    def _frame(self, body, max_w: float | None):
        """Centre `body` in a capped column on wide viewports — this app's
        `.container { max-width; margin: 0 auto }`.  Phones stay fluid."""
        if not max_w:
            return body
        if theme.page_width(self.page) <= max_w:
            return body
        return ft.Row(
            [ft.Container(content=body, width=max_w)],
            alignment=ft.MainAxisAlignment.CENTER,
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
            spacing=0,
            expand=True,
        )

    def _nav_rail(self, ink: Ink, current: str) -> ft.Container:
        """Expanded-window navigation (>= 840dp): a left navigation rail with
        labels — the tablet/desktop counterpart of the phone's floating bar.
        Same five destinations, same localized tooltips.  The premium polish
        keeps the structural contract (Container width 104 wrapping a
        NavigationRail with the five destinations) and adds the brand logo
        above the destinations plus a themed surface."""
        lang = self.settings.get("language", "en")
        destinations = []
        selected = 0
        for i, (key, i18n_key, icon_off, icon_on) in enumerate(_NAV_ITEMS):
            if key == current:
                selected = i
            destinations.append(ft.NavigationRailDestination(
                icon=icon_off,
                selected_icon=icon_on,
                label=cfg.t(lang, i18n_key),
                tooltip=cfg.t(lang, i18n_key),
            ))
        rail = ft.NavigationRail(
            selected_index=selected,
            destinations=destinations,
            on_change=self._rail_change,
            bgcolor=ink.surface,
            label_type=ft.NavigationRailLabelType.ALL,
            use_indicator=True,
            # v1.4.1 skin match (user request 2026-12-15): the indicator pill
            # fills with the SAME soft-accent wash D.floating_nav paints
            # behind the active tab on the phone, and the selected label
            # joins the accent (unselected stays muted).  The selected ICON
            # colour comes from the Material scheme's onSecondaryContainer —
            # accent-following since the v1.4.1 scheme fix in
            # theme.scheme_light / theme.scheme_dark — so the whole rail
            # now tracks the accent skin picked in Settings.
            indicator_color=ink.accent_soft,
            selected_label_text_style=ft.TextStyle(
                size=12, weight=ft.FontWeight.W_600, color=ink.accent,
                letter_spacing=0.2,
            ),
            unselected_label_text_style=ft.TextStyle(
                size=12, weight=ft.FontWeight.W_500, color=ink.muted,
                letter_spacing=0.2,
            ),
            min_width=88,
            group_alignment=-1.0,
            # v1.4.6 (user request): the brand cross glyph gave way to the
            # SAME brand logo (icon.png) the splash screen carries — one
            # mark everywhere instead of two different symbols.
            leading=ft.Container(
                content=ft.Image(src="icon.png", width=34, height=34,
                                 fit=ft.BoxFit.CONTAIN),
                alignment=ft.Alignment.CENTER,
                padding=ft.Padding(top=14, bottom=10, left=0, right=0),
                tooltip=cfg.APP_NAME,
            ),
        )
        return ft.Container(
            content=rail,
            width=104,
            bgcolor=ink.surface,
            border=ft.Border(right=ft.BorderSide(1, ink.border)),
        )

    def _rail_change(self, e) -> None:
        try:
            idx = int(e.control.selected_index)
        except Exception:
            return
        if 0 <= idx < len(_NAV_ITEMS):
            self.go_tab(_NAV_ITEMS[idx][0])

    def shell(self, body, name: str, ink: Ink | None = None):
        """Responsive app chrome around a built route body (v1.3.0).

        * compact (<600dp, phone portrait): body + bottom icon bar — the
          exact pre-1.3.0 layout;
        * medium (600–839dp): bottom bar stays, body centres in a capped
          640dp column;
        * expanded (>= 840dp, tablet landscape / desktop): bottom bar is
          replaced by a left navigation rail, body capped at 760dp;
        * auth/first-run screens (NO_NAV_ROUTES): centred card column capped
          at 480dp from medium up (splash stays full-bleed).

        The --shots walkthrough calls this too, so QA captures the same
        chrome users see.
        """
        ink = ink or self.ink
        page = self.page
        cls = theme.size_class(page)

        if name in NO_NAV_ROUTES:
            if name == "splash":
                return body  # full-bleed splash art
            return self._frame(body, 480.0)

        if name in TAB_ROUTES:
            if cls == "expanded":
                rail = self._nav_rail(ink, name)
                return ft.Row(
                    [rail, self._frame(body, theme.content_max_width(page))],
                    spacing=0,
                    expand=True,
                )
            # verse-selection mode replaces the bottom nav with the action bar
            if name == "bible" and biblescr.selection_active(self):
                nav = biblescr.selection_bar(self, ink)
            else:
                nav = self._bottom_nav(ink, name)
            return ft.Column(
                [self._frame(body, theme.content_max_width(page)), nav],
                spacing=0,
                expand=True,
            )

        # stack routes (details, tools, settings…): full-height screen, no
        # nav chrome — just the centred content column on wide viewports.
        # v1.6.6: the admin console is the exception — it renders its OWN
        # chrome (navy rail on expanded, top bar + section rail on phones),
        # so it is full-bleed and never capped by the content column.
        if name == "admin":
            return body
        return self._frame(body, theme.content_max_width(page))

    def _bottom_nav(self, ink: Ink, current: str) -> ft.Container:
        """Premium floating bottom navigation (2026 redesign): a rounded
        pill inset from the screen edges, floating on an elevation shadow.
        Still icon-only (the v1.2.4 product decision, pinned by tests):
        each tab shows its icon alone — the active tab sits in a soft-accent
        pill with the filled accent icon — and the localized name is kept as
        a tooltip for discoverability/accessibility.  The 56dp outer slot
        height is part of the responsive-shell contract."""
        return D.floating_nav(
            ink, _NAV_ITEMS, current,
            on_select=self.go_tab,
            label_fn=lambda i18n_key: cfg.t(self.settings.get("language", "en"), i18n_key),
        )

    # ------------------------------------------------------------------ back key
    def _on_key(self, e: ft.KeyboardEvent) -> None:
        if e.key not in ("Escape", "Go Back", "Back"):
            return
        # v1.2.3 (audit §7.3): toasts ride the same dialog channel — popping
        # one on Escape killed a snackbar that auto-dismisses anyway.  When
        # the last push was a snackbar, skip the pop and navigate instead.
        if not C.last_push_was_snackbar():
            try:
                # v1.6.8 fix (ER-04): flet 1.2.0's pop_dialog() returns None
                # when no dialog is open — the unconditional `return` made
                # hardware back / Escape dead whenever the last push wasn't
                # a snackbar.  Only stop here when a dialog was popped.
                if self.page.pop_dialog() is not None:
                    return
            except Exception:
                pass
        if len(self.stack) > 1:
            self.back()

    # ------------------------------------------------------------------ close
    def shutdown(self) -> None:
        # v1.2.2 (audit §4.11): flush the real dwell time of the chapter the
        # user was last reading, so Statistics shows measured time, not a
        # fabricated constant.
        try:
            from ui.bible import flush_reader_dwell
            flush_reader_dwell(self)
        except Exception:
            pass
        # v1.6.0 analytics: app_close event + session end + final flush
        # (best-effort — shutdown always proceeds).
        try:
            self.analytics.app_closed(settings=self.settings)
        except Exception:
            pass
        try:
            self.db.close()
        except Exception:
            pass


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def _require_flet_v1() -> None:
    """Fail fast on a pre-1.0 Flet install instead of crashing inside ft.run.

    BibleVerse targets the Flet 1.x API (ft.run, page.show_dialog, ft.Share);
    on a machine that still has Flet 0.x the app dies with a bare
    ``AttributeError: module 'flet' has no attribute 'run'``.  A downgrade
    shim is not an option — too much of the UI uses 1.x-only APIs — so tell
    the user exactly how to upgrade instead (field report 2026-12-10).
    """
    if hasattr(ft, "run"):
        return
    try:
        import flet.version as _flet_version
        found = getattr(_flet_version, "flet_version", "unknown")
    except Exception:
        found = "unknown"
    sys.stderr.write(
        "BibleVerse is built against Flet 1.2.2, but this Python environment "
        f"has Flet {found}.\n"
        "Fix it with:\n"
        '\n  python -m pip install --upgrade "flet>=1.2.2"\n'
        "\n(or: python -m pip install -r requirements.txt)\n"
        "then start the app again:  python main.py\n")
    raise SystemExit(1)


def main() -> None:
    _require_flet_v1()
    parser = argparse.ArgumentParser(description="BibleVerse — Walk with the Word (Flet)")
    parser.add_argument("--web", nargs="?", const=8550, default=None, type=int,
                        help="serve as a web app on the given port")
    parser.add_argument("--shots", metavar="DIR", help="run a visual walkthrough and "
                        "save screenshots of key screens to DIR")
    parser.add_argument("--shots-size", metavar="WxH[,WxH…]", default="412x915",
                        help="viewport sizes for the --shots walkthrough, comma "
                             "separated (e.g. 412x915,768x1024,1180x820) — QA the "
                             "responsive shell at phone and tablet sizes (v1.3.0)")
    parser.add_argument("--data-dir", metavar="DIR", help="override the data directory")
    parser.add_argument("--migrate", action="store_true",
                        help="run pending schema migrations on the user-data store, "
                             "then exit. Safe to run repeatedly.")
    parser.add_argument("--prune-expired", action="store_true",
                        help="permanently delete accounts whose soft-delete grace "
                             "period has expired, then exit. Schedule this as a "
                             "daily cron job in production.")
    parser.add_argument("--version", action="version",
                        version=f"BibleVerse {cfg.APP_VERSION}")
    args, _unknown = parser.parse_known_args()

    # v1.5.0 (audit §4.1, §4.3, §4.5): initialize logging, Sentry, signal
    # handlers BEFORE anything else — so even a failed store import produces
    # a structured log line and a Sentry event.
    ops.configure_logging()
    _sentry_active = ops.init_sentry(dsn=cfg.SENTRY_DSN,
                                     release=f"bibleverse@{cfg.APP_VERSION}")
    # v1.4.0 (R-04): one explicit startup line so an operator can VERIFY the
    # crash-reporting switch took — silence here is how deployments run for
    # days with a broken DSN and nobody notices.
    if _sentry_active:
        try:
            from urllib.parse import urlparse as _up
            _sentry_host = _up(cfg.SENTRY_DSN).hostname or "(host hidden)"
        except Exception:
            _sentry_host = "(dsn)"
        ops.log.info("Crash reporting: ENABLED -> %s (release bibleverse@%s).",
                     _sentry_host, cfg.APP_VERSION)
    else:
        ops.log.info("Crash reporting: disabled — no BIBLEVERSE_SENTRY_DSN set "
                     "(see docs/DEPLOYMENT.md 'Day-0 observability').")
    if ops.init_metrics():
        ops.log.info("Prometheus metrics enabled.")
    ops.install_signal_handlers()
    ops.log.info("BibleVerse %s starting (store=sqlite, web=%s).",
                 cfg.APP_VERSION,
                 bool(args.web))

    # --migrate: run pending schema migrations on the configured store, then exit.
    if args.migrate:
        return _cmd_migrate(args.data_dir)

    # --prune-expired: hard-delete accounts past the soft-delete grace period.
    if args.prune_expired:
        return _cmd_prune_expired(args.data_dir)

    def boot(page: ft.Page) -> None:
        app = BibleVerseApp(page, data_dir=args.data_dir)
        app.start()
        # v1.6.0 FIX: register the app with the health sidecar.  v1.5.0
        # never assigned _Handler._app, so /healthz answered
        # {"status":"starting"} forever and every load-balancer probe
        # (DEPLOYMENT.md tells operators to probe /healthz every 5-10s)
        # would have failed against a perfectly healthy server.
        ops.register_health_app(app)
        # Register the app's shutdown handler so SIGTERM drains cleanly.
        # unregister_health_app runs FIRST (handlers drain in reverse
        # registration order) so /healthz flips back to "starting" while the
        # store is still closing — never probes a dead object.
        ops.register_shutdown_handler(ops.unregister_health_app,
                                      name="ops.unregister_health_app")
        ops.register_shutdown_handler(app.shutdown, name="BibleVerseApp.shutdown")

        if args.shots:
            _run_walkthrough(app, args.shots, _parse_shot_sizes(args.shots_size))

    if args.web:
        # v1.5.0 (audit §4.2): start a tiny sidecar HTTP server for /healthz
        # and /metrics on port+1. Flet's --web doesn't expose custom routes,
        # so we listen on a separate port that the load balancer probes.
        _start_sidecar(args.web + 1)
        ft.run(boot, view=ft.AppView.WEB_BROWSER, port=args.web,
               assets_dir=os.path.join(BASE_DIR, "assets"))
    else:
        ft.run(boot, view=ft.AppView.FLET_APP,
               assets_dir=os.path.join(BASE_DIR, "assets"))


def _cmd_migrate(data_dir: Optional[str]) -> None:
    """Run pending schema migrations on the configured store, then exit."""
    from core.store import open_user_store
    from core import migrations as _dbm
    ddir = data_dir or _resolve_data_dir()
    store, desc = open_user_store(ddir)
    ops.log.info("Migration complete. Backend: %s", desc)
    # v1.4.0 (R-08): an operator-visible one-line summary — "N migrations
    # applied / already current" — so systemd journal and deploy logs show
    # the migration actually ran for this release.
    applied = getattr(store, "last_migrations_applied", None)
    if applied is not None:
        if applied:
            print(f"bibleverse: {applied} migration(s) applied — schema is current "
                  f"(latest migration {_dbm.LATEST_VERSION}).", flush=True)
        else:
            print(f"bibleverse: schema already current (latest migration "
                  f"{_dbm.LATEST_VERSION}) — nothing to apply.", flush=True)
    else:
        print("bibleverse: schema check complete.", flush=True)
    # _ensure_schema runs in __init__, so just opening the store migrates it.
    # Print a per-table column listing for operator confidence.
    try:
        if hasattr(store, "conn"):
            rows = store.conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
            ).fetchall()
            for r in rows:
                t = r[0]
                cols = [c[1] for c in store.conn.execute(f'PRAGMA table_info("{t}")')]
                print(f"  {t}({', '.join(cols)})")
    finally:
        store.close()


def _cmd_prune_expired(data_dir: Optional[str]) -> None:
    """Hard-delete accounts whose soft-delete grace period has expired."""
    from core.store import open_user_store
    ddir = data_dir or _resolve_data_dir()
    store, desc = open_user_store(ddir)
    try:
        if not hasattr(store, "hard_delete_expired_users"):
            ops.log.warning("Backend %s does not support hard_delete_expired_users.",
                            store.backend)
            return
        n = store.hard_delete_expired_users()
        ops.log.info("Pruned %d expired account(s) from %s.", n, desc)
    finally:
        store.close()


def _resolve_data_dir() -> str:
    """Resolve the data directory without instantiating BibleVerseApp."""
    return BibleVerseApp._resolve_data_dir()


def _start_sidecar(port: int) -> None:
    """Start a tiny HTTP server on `port` serving /healthz and /metrics.
    Runs in a daemon thread; never blocks the Flet event loop."""
    import threading
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    class _Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):  # silence default access log
            pass

        def do_GET(self):  # noqa: N802 — http.server API
            if self.path == "/healthz":
                # The app instance is registered by boot() via
                # ops.register_health_app(); until the first Flet client
                # connects we report "starting".
                app = ops.get_health_app()
                if app is None:
                    body = b'{"status":"starting","checks":{}}'
                else:
                    import json as _json
                    body = _json.dumps(ops.health_check(app)).encode("utf-8")
                self.send_response(200 if b'"ok"' in body or b'"starting"' in body else 503)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(body)
            elif self.path == "/metrics":
                body = ops.render_metrics().encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/plain; version=0.0.4")
                self.end_headers()
                self.wfile.write(body)
            else:
                self.send_response(404)
                self.end_headers()

    def _serve():
        try:
            # v1.2.2 (audit §4.10): the metrics/health sidecar used to bind
            # 0.0.0.0 and expose unauthenticated Prometheus metrics to the
            # network.  It now binds loopback only; override with
            # BIBLEVERSE_METRICS_HOST=0.0.0.0 behind an authenticated proxy
            # if your scraper cannot run on the host.
            bind_host = (os.environ.get("BIBLEVERSE_METRICS_HOST", "")
                         or "127.0.0.1").strip()
            httpd = ThreadingHTTPServer((bind_host, port), _Handler)
            ops.log.info("Health/metrics sidecar listening on %s:%d "
                         "(/healthz, /metrics).", bind_host, port)
            httpd.serve_forever()
        except OSError as exc:
            ops.log.warning("Sidecar on :%d failed to start: %s", port, exc)

    threading.Thread(target=_serve, daemon=True, name="bv-sidecar").start()


def _demo_banner_b64() -> Optional[str]:
    """Draw the seeded demo appeal's photo banner (v1.2.9).

    A stormy monsoon scene with the relief fund's own UPI QR embedded in the
    corner, so the walkthrough's screenshots show the banner everywhere it
    appears AND "Scan appeal photo" decodes a real payee out of the box.
    Pure Pillow + qrcode (both hard dependencies); any failure simply yields
    None and the demo appeal ships without a photo."""
    try:
        import base64
        import io
        import random
        import qrcode
        from PIL import Image, ImageDraw, ImageFont

        W, H = 1380, 600
        img = Image.new("RGB", (W, H), "#16324F")
        d = ImageDraw.Draw(img, "RGBA")
        # stormy sky gradient
        top = (0x16, 0x32, 0x4F)
        mid = (0x2C, 0x5F, 0x8A)
        bot = (0x3E, 0x7C, 0xA6)
        for y in range(H):
            t = y / H
            if t < 0.6:
                u = t / 0.6
                col = tuple(int(top[i] + (mid[i] - top[i]) * u) for i in range(3))
            else:
                u = (t - 0.6) / 0.4
                col = tuple(int(mid[i] + (bot[i] - mid[i]) * u) for i in range(3))
            d.line([(0, y), (W, y)], fill=col)
        # distant rain — soft diagonal streaks
        rnd = random.Random(20260713)
        for _ in range(150):
            x, y = rnd.randint(0, W), rnd.randint(0, H - 80)
            ln = rnd.randint(18, 46)
            alpha = rnd.randint(28, 64)
            d.line([(x, y), (x - 8, y + ln)], fill=(255, 255, 255, alpha), width=2)
        # floodwater band with gentle wave crests
        d.rectangle([0, H - 110, W, H], fill=(0x1B, 0x49, 0x65, 235))
        for i, wx in enumerate(range(-60, W + 60, 130)):
            d.arc([wx, H - 118, wx + 130, H - 62],
                  180, 360, fill=(214, 233, 245, 90), width=3)
        bold_path = os.path.join(BASE_DIR, "assets", "fonts", "DejaVuSans-Bold.ttf")
        reg_path = os.path.join(BASE_DIR, "assets", "fonts", "DejaVuSans.ttf")
        f_big = ImageFont.truetype(bold_path, 58)
        f_med = ImageFont.truetype(bold_path, 30)
        f_small = ImageFont.truetype(reg_path, 26)
        f_tiny = ImageFont.truetype(bold_path, 22)
        # brand ribbon
        d.text((90, 52), "\u2665  BibleVerse Disaster Response",
               font=f_med, fill=(255, 255, 255, 235))
        # white info panel
        d.rounded_rectangle([90, 120, 780, 470], radius=28,
                            fill=(255, 255, 255, 246))
        d.text((130, 160), "WAYANAD", font=f_big, fill="#0F172A")
        d.text((130, 228), "FLOOD RELIEF", font=f_big, fill="#2563EB")
        d.line([130, 312, 300, 312], fill="#2563EB", width=5)
        d.text((130, 336), "Food  \u00b7  Clean water  \u00b7  Shelter kits",
               font=f_small, fill="#334155")
        d.text((130, 384), "Every contribution helps a family",
               font=f_small, fill="#64748B")
        d.text((130, 420), "begin again.", font=f_small, fill="#64748B")
        # the relief fund's own UPI QR — decodable by the in-app scanner
        uri = ("upi://pay?pa=wayanadrelief@upi"
               "&pn=Wayanad%20CM%20Relief%20Fund&cu=INR"
               "&tn=Wayanad%20Flood%20Relief")
        qr_img = qrcode.make(uri).convert("RGB").resize((220, 220))
        d.rounded_rectangle([1030, 150, 1290, 470], radius=24,
                            fill=(255, 255, 255, 246))
        img.paste(qr_img, (1065, 185))
        d.text((1092, 420), "SCAN TO GIVE \u00b7 UPI", font=f_tiny, fill="#0F172A")
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=82, optimize=True)
        return base64.b64encode(buf.getvalue()).decode("ascii")
    except Exception:
        return None


def _seed_demo_data(app: BibleVerseApp) -> None:
    """Populate the fresh walkthrough store with an admin, sample users and
    donations so the admin dashboard has something real to show."""
    admin = app.db.ensure_admin_user()
    if admin is None:
        # admin exists — resolve it.  Store-level admin authorization requires
        # an admin actor: re-read the account by email (server-side lookup).
        # v1.4.9 (audit): the raw _q() lookup degrades gracefully instead of
        # killing boot() when the schema is unexpected (the same policy as
        # the guarded seeds below).
        admin_email = cfg.ADMIN_BOOTSTRAP["email"]
        try:
            rows = app.db._q("SELECT id FROM users WHERE email = ? AND role = 'admin'",
                             (admin_email,))
        except Exception:  # noqa: BLE001 — degrade gracefully, never break boot
            rows = []
        admin = app.db.get_user(rows[0]["id"]) if rows else None
    if not admin:
        return
    samples = [
        ("Aarav Sharma", "aarav@example.com", 500, "For the ministry"),
        ("Meera Iyer", "meera@example.com", 1000, "God bless BibleVerse"),
        ("Rahul Verma", "rahul@example.com", 250, None),
        ("Ananya Rao", "ananya@example.com", 100, "Small but heartfelt"),
        ("John Mathew", "john@example.com", 2500, "For the Android app"),
    ]
    for name, email, amount, msg in samples:
        try:
            u = app.db.create_user(name, email, "BibleVerse@123")
        except ValueError:
            # v1.4.9 (audit): same SQLite-dialect guard as above; and skip the
            # sample when the account can be neither created nor resolved.
            try:
                rows = app.db._q("SELECT id FROM users WHERE email = ?", (email,))
            except Exception:  # noqa: BLE001 — SQLite-dialect SQL (see above)
                rows = []
            u = app.db.get_user(rows[0]["id"]) if rows else None
        if u is None:
            continue
        for b, c, v in ((43, 3, 16), (19, 23, 1), (45, 8, 28), (19, 121, 1), (5, 3, 5), (10, 40, 31)):
            app.db.mark_chapter_complete(u["id"], b, "", c)
        app.db.add_bookmark(u["id"], 43, 3, 16, "For God so loved the world...")
        app.db.add_highlight(u["id"], 19, 23, 1, "The LORD is my shepherd", "yellow")
        app.db.save_note(u["id"], 45, 8, 28, "Trust Him in every season.")
        app.db.add_donation(u["id"], name, amount, msg)
        app.db.log_history(u["id"], 43, 3, 420)
        # memorization queue: one due today, one scheduled ahead
        app.db.add_memory(u["id"], 43, 3, 16)
        app.db.add_memory(u["id"], 19, 23, 1)
        app.db.review_memory(u["id"], 19, 23, 1, "good")
    # v1.3.1: demo the verification workflow in the shots — the first two
    # donations are admin-verified and wall-activated, the rest stay pending
    # so the admin dashboard shows the moderation queue.
    try:
        don_rows = app.db._q("SELECT id, donor_name FROM donations "
                             "WHERE status IN ('pending', 'recorded')")
        for d in don_rows:
            if d["donor_name"] in ("Aarav Sharma", "Meera Iyer"):
                app.db.verify_donation(d["id"], actor_uid=admin["id"])
                app.db.activate_donation(d["id"], actor_uid=admin["id"])
    except Exception:
        pass
    # v1.2.8: a live disaster-relief fundraising appeal the admin opened, so
    # the Home banner, Notifications cards and the fundraiser screen have
    # something real to show in QA shots.  Idempotent: repeated walkthrough
    # runs against a persistent data dir must not stack duplicate appeals.
    try:
        existing = app.db._q("SELECT id FROM fundraisers WHERE title = ?",
                             ("Flood relief — Wayanad, Kerala",))
        if existing:
            app._demo_fund_id = existing[0]["id"]
            # v1.2.9: demo rows created before the banner existed get the
            # photo attached once (idempotent — skipped once banner_b64 set).
            try:
                row = app.db.get_fundraiser(app._demo_fund_id)
                if row and not row.get("banner_b64"):
                    app.db.set_fundraiser_banner(
                        app._demo_fund_id, _demo_banner_b64(),
                        actor_uid=admin["id"])
            except Exception:
                pass
        else:
            fund = app.db.create_fundraiser(
                "Flood relief — Wayanad, Kerala",
                "Record monsoon rains have displaced hundreds of families in "
                "Wayanad. BibleVerse is raising relief for food, clean water and "
                "shelter kits. Every contribution, however small, helps a family "
                "begin again.",
                "flood", "Wayanad, Kerala", 200000,
                time.time() + 14 * 86400, actor_uid=admin["id"],
                banner_b64=_demo_banner_b64())
            app._demo_fund_id = fund["id"]
            for uid_, amt, msg in ((samples[0], 500, "Prayers for Kerala"),
                                   (samples[1], 1000, None),
                                   (samples[3], 250, "Small but heartfelt")):
                try:
                    user_row = app.db._q("SELECT id FROM users WHERE email = ?", (uid_[1],))
                    if user_row:
                        app.db.add_fundraiser_contribution(
                            fund["id"], user_row[0]["id"], uid_[0], amt, msg)
                except Exception:
                    pass
            # v1.3.1: verify + activate two pledges so the wall has entries,
            # and leave the admin's 1,000 pending for the moderation queue
            try:
                for c in app.db.list_fundraiser_contributions(fund["id"], limit=50):
                    if (c.get("message") or "") in ("Prayers for Kerala",
                                                    "Small but heartfelt"):
                        app.db.verify_fundraiser_contribution(
                            c["id"], actor_uid=admin["id"])
                        app.db.activate_fundraiser_contribution(
                            c["id"], actor_uid=admin["id"])
            except Exception:
                pass
    except Exception:
        app._demo_fund_id = None
    # v1.3.2: demo suggestions & feedback — one fresh submission in the
    # moderation queue and one resolved thread with a team reply, so the
    # Profile screen and the admin Feedback tab have real data in QA shots.
    # Idempotent: repeated walkthrough runs never stack duplicates.
    try:
        if not app.db._q("SELECT id FROM feedback WHERE subject = ?",
                         ("Audio bibles for the offline library",)):
            meera = app.db._q("SELECT id FROM users WHERE email = ?",
                              (samples[1][1],))
            meera_id = meera[0]["id"] if meera else admin["id"]
            app.db.add_feedback(
                meera_id, "Audio bibles for the offline library",
                "The Listen button is wonderful — could the KJV audio also "
                "work offline after one download? Data plans here are tight.",
                "content", user_name=samples[1][0],
                contact=samples[1][1])
            app.db.add_feedback(
                meera_id, "Sepia reader theme",
                "A warm sepia option next to light and dark would be easier "
                "on the eyes for evening reading.", "suggestion",
                user_name=samples[1][0])
            sepia = app.db._q("SELECT id FROM feedback WHERE subject = ?",
                              ("Sepia reader theme",))
            if sepia:
                app.db.reply_feedback(
                    sepia[0]["id"], "Lovely idea — the sepia reader theme "
                    "ships in the next release. Thank you for writing in!",
                    actor_uid=admin["id"])
                app.db.update_feedback_status(
                    sepia[0]["id"], "resolve", actor_uid=admin["id"],
                    reply="Lovely idea — the sepia reader theme ships in the "
                          "next release. Thank you for writing in!")
    except Exception:
        pass
    # sign the walkthrough in as the admin
    app.db.set_session(admin["id"])
    # ...and give the signed-in admin a starter memorization queue for QA shots
    app.db.add_memory(admin["id"], 43, 3, 16)
    app.db.add_memory(admin["id"], 19, 23, 1)
    app.db.review_memory(admin["id"], 19, 23, 1, "good")
    app.user_id = admin["id"]
    app.is_guest = False
    app.current_user = admin
    app.settings = app.db.get_settings(admin["id"])
    theme.apply_theme(app.page, app.settings)


def _parse_shot_sizes(spec: str) -> list[tuple[float, float]]:
    """Parse --shots-size "412x915,768x1024,1180x820" into (w, h) pairs."""
    sizes: list[tuple[float, float]] = []
    for part in (spec or "").split(","):
        part = part.strip().lower().replace("×", "x")
        try:
            _w, _h = part.split("x", 1)
            w, h = float(_w), float(_h)
            if w >= 200 and h >= 200:
                sizes.append((w, h))
        except ValueError:
            pass
    return sizes or [(412.0, 915.0)]


def _run_walkthrough(app: BibleVerseApp, shots_dir: str,
                     sizes: list[tuple[float, float]] | None = None) -> None:
    """Navigate key screens and save PNG screenshots (for visual QA).

    v1.3.0: the plan runs once per viewport — phone 412x915 by default; pass
    ``--shots-size "412x915,768x1024,1180x820"`` to QA the responsive shell
    at phone / tablet-portrait / tablet-landscape sizes (filenames gain a
    -WxH suffix for every non-default size)."""
    os.makedirs(shots_dir, exist_ok=True)
    app._shots_mode = True
    sizes = sizes or [(412, 915)]
    _seed_demo_data(app)

    plan: list[tuple[str, dict]] = [
        ("01-splash", ("splash", {})),
        ("02-onboarding", ("onboarding", {"step": 0})),
        ("02b-onboarding-features", ("onboarding", {"step": 1})),
        ("02c-onboarding-language", ("onboarding", {"step": 2})),
        ("02d-onboarding-goal", ("onboarding", {"step": 3})),
        ("03-welcome", ("welcome", {})),
        ("04-register", ("register", {})),
        ("04b-donation-invite", ("home", {})),  # v1.2.7 one-time invite
        ("05-home", ("home", {})),
        ("06-bible-john3", ("bible", {"book_id": 43, "chapter": 3})),
        ("07-bible-psalm23", ("bible", {"book_id": 19, "chapter": 23})),
        ("08-search", ("search", {})),
        ("09-discover", ("discover", {})),
        ("10-plan-detail", ("plan_detail", {"plan_id": "peace-7"})),
        ("11-devotional", ("devotional", {"plan_id": "peace-7", "day": 1})),
        ("12-library", ("library", {})),
        # v1.3.5: the sermon library — QA for the raw-key fix on its primary
        # button (user screenshot 2026-12-14 showed the literal
        # "ser_new_sermon" there)
        ("12b-sermons", ("sermons", {})),
        # v1.4.8 polish (user screenshot 2026-12-22): the New sermon bottom
        # sheet — QA for the Topic/Series and Church event/Audience pair rows
        # that overflowed the sheet's right edge
        ("12c-sermon-sheet", ("sermons", {})),
        ("13-profile", ("profile", {})),
        ("14-statistics", ("statistics", {})),
        ("15-settings", ("settings", {})),
        ("16-appearance", ("appearance", {})),
        ("17-reading-prefs", ("reading_prefs", {})),
        ("18-notifications", ("notifications", {})),
        ("19-donate", ("donate", {})),
        # v1.2.8: the fundraiser detail screen (live demo appeal from the seed)
        ("19b-fundraiser", ("fundraiser", {"fundraiser_id": "@demo_fund@"})),
        ("19c-home-fundraiser", ("home", {})),
        # v1.3.2: suggestions & feedback (user screen + admin moderation)
        ("19d-feedback", ("feedback", {})),
        ("24c-admin-feedback", ("admin", {"tab": "feedback"})),
        # v1.3.6: the scripture & system tab — QA for the wrapped summary
        # badges (user screenshot 2026-12-14 showed them overflowing the card)
        ("24d-admin-scripture", ("admin", {"tab": "scripture"})),
        # v1.6.7: the analytics hub — QA for the range-chip wrap fix (the
        # "Last 90 days" chip used to run past the frame edge on phones)
        ("24e-admin-analytics", ("admin", {"tab": "analytics"})),
        # v1.6.10 (AN-01): the sections the grey-error-box field report was
        # about — the stat rows sit BELOW the 915dp fold of 24e, which is
        # why the v1.6.8 walkthrough never saw them paint grey.
        ("24f-admin-analytics-retention",
         ("admin", {"tab": "analytics", "analytics_section": "retention"})),
        ("24g-admin-analytics-settings",
         ("admin", {"tab": "analytics", "analytics_section": "settings"})),
        ("20-about", ("about", {})),
        ("21-home-dark", ("home", {})),
        # dark-mode coverage: the reader surface and reading prefs must go dark
        ("21b-bible-dark", ("bible", {"book_id": 43, "chapter": 3})),
        ("21c-reading-prefs-dark", ("reading_prefs", {})),
        ("22-admin-overview", ("admin", {"tab": "overview"})),
        ("23-admin-users", ("admin", {"tab": "users"})),
        ("24-admin-donations", ("admin", {"tab": "donations"})),
        ("24b-admin-fundraising", ("admin", {"tab": "fundraising"})),
        ("25-home-hindi", ("home", {})),
        ("26-library-hindi", ("library", {})),
        ("27-discover-hindi", ("discover", {})),
        ("28-profile-hindi", ("profile", {})),
        ("29-settings-hindi", ("settings", {})),
        ("30-appearance-hindi", ("appearance", {})),
        ("31-welcome-hindi", ("welcome", {})),
        ("32-register-hindi", ("register", {})),
        ("33-bible-hindi", ("bible", {"book_id": 19, "chapter": 23})),
        ("34-search-hindi", ("search", {})),
        ("35-plan-detail-hindi", ("plan_detail", {"plan_id": "peace-7"})),
        ("36-devotional-hindi", ("devotional", {"plan_id": "peace-7", "day": 1})),
        ("37-statistics-hindi", ("statistics", {})),
        ("38-reading-prefs-hindi", ("reading_prefs", {})),
        ("39-notifications-hindi", ("notifications", {})),
        ("40-donate-hindi", ("donate", {})),
        # v1.3.5: sermon library in Hindi — the fixed button must localize
        ("40b-sermons-hindi", ("sermons", {})),
        ("41-about-hindi", ("about", {})),
        ("42-help-hindi", ("help", {})),
        # Meghalaya languages (BibleVerse): chrome + language picker passes
        ("43-appearance-khasi", ("appearance", {})),
        ("44-home-khasi", ("home", {})),
        ("45-bible-khasi", ("bible", {"book_id": 19, "chapter": 23})),
        ("46-home-garo", ("home", {})),
        ("47-appearance-garo", ("appearance", {})),
        # BibleVerse advanced features: parallel view, memorization trainer, verse card
        ("48-bible-parallel", ("bible", {"book_id": 43, "chapter": 3, "verse": 16})),
        ("49-memorize", ("memorize", {})),
        ("50-memorize-trainer", ("memorize_trainer", {"book_id": 43, "chapter": 3,
                                                       "verse": 16})),
        # v1.3.1: verse-selection mode (portions + multi-verse) and a partial
        # highlight rendered inline
        ("52-bible-select-mode", ("bible", {"book_id": 43, "chapter": 3, "verse": 8})),
        ("53-bible-partial-hl", ("bible", {"book_id": 43, "chapter": 3, "verse": 8})),
        # v1.0.7: Compare translations (replaces the duplicated daily-verse-cards tile)
        ("54-compare", ("compare", {"book_id": 43, "chapter": 3, "verse": 16})),
    ]

    async def _walk_size(vw: float, vh: float) -> None:
        """One full plan pass at a simulated viewport size (v1.3.0)."""
        # v1.4.0 (R-13): timed cold-load frame — how long the FIRST app-shell
        # build takes (Python render cost, the controllable share of web
        # first paint).  Written to perf-coldload.txt next to the frames so
        # the walkthrough doubles as the first-load measurement record.
        import time as _time
        _cold_ms = None
        theme.set_viewport(vw, vh)
        try:  # make the real window follow so Flutter lays out at this size
            app.page.window.width = vw
            app.page.window.height = vh
            app.page.update()
        except Exception:
            pass
        await asyncio.sleep(0.4)
        suffix = "" if (vw, vh) == (412, 915) else f"-{int(vw)}x{int(vh)}"
        for filename, (name, params) in plan:
            # v1.2.8: the fundraiser shot needs the seeded demo appeal's id —
            # resolved at walk time (the seed ran in _seed_demo_data above)
            if "@demo_fund@" in str(params.get("fundraiser_id", "")):
                params = dict(params)
                params["fundraiser_id"] = getattr(app, "_demo_fund_id", None) or "missing"
            app.stack = [{"name": name, "params": params}]
            if filename.endswith("dark"):
                app.settings["theme"] = "dark"
            else:
                app.settings["theme"] = "light"
            theme.apply_theme(app.page, app.settings)
            _lang_by_suffix = {"hindi": "hi", "khasi": "kha", "garo": "grt"}
            _suffix = next((s for s in _lang_by_suffix if filename.endswith(s)), None)
            app.settings["language"] = _lang_by_suffix.get(_suffix, "en")
            biblemod.set_ui_language(app.settings["language"])
            if name == "bible":
                # only the dedicated shot shows the parallel view (KJV + Hindi)
                app.settings["extra"]["parallel_on"] = filename.endswith("parallel")
                app.settings["extra"]["parallel_tid"] = "hi"
                biblemod.set_translation("kjv")
            if filename.endswith("select-mode"):
                # selection mode: a portion of v8 + whole verses 9-10 selected
                t8 = biblemod.get_verse(43, 3, 8) or ""
                part = "whither it goeth: so is every one that is born of the Spirit"
                s8 = t8.find(part)
                e8 = s8 + len(part) if s8 >= 0 else len(t8)
                t9 = biblemod.get_verse(43, 3, 9) or ""
                t10 = biblemod.get_verse(43, 3, 10) or ""
                app._verse_sel = {"key": (43, 3), "active": True,
                                  "sel": {8: [(s8, e8)], 9: [(0, len(t9))],
                                          10: [(0, len(t10))]}}
            elif filename.endswith("partial-hl"):
                # reader with an applied partial highlight (v8) + bookmark (v11)
                app._verse_sel = {"key": (43, 3), "active": False, "sel": {}}
                t8 = biblemod.get_verse(43, 3, 8) or ""
                part = "whither it goeth: so is every one that is born of the Spirit"
                s8 = t8.find(part)
                e8 = s8 + len(part) if s8 >= 0 else len(t8)
                app.db.add_highlight(app.user_id, 43, 3, 8, t8[s8:e8], "blue",
                                     vstart=s8, vend=e8)
                app.db.add_bookmark(app.user_id, 43, 3, 11,
                                    (biblemod.get_verse(43, 3, 11) or "")[:160])
            await asyncio.sleep(0.15)
            try:
                top = app.stack[-1]
                # v1.4.0 (R-13): the timer starts HERE — at the actual build,
                # excluding the settle sleep above.
                _frame_t0 = _time.perf_counter() if _cold_ms is None else None
                inner = build_route(app, top["name"], top.get("params", {}))
                if filename.endswith("donation-invite"):
                    # v1.2.7: home with the one-time donation invite on top.
                    # The dialog chrome (Material surface/actions row) is
                    # approximated here, but the title, body and actions
                    # come from the SAME shared builder the real dialog
                    # uses (ui/auth_flow._donation_invite_body), so the
                    # shot always matches what users actually see.
                    i_ink = Ink(app.page, app.settings)
                    i_lang = app.settings.get("language", "en")
                    card = ft.Container(
                        content=ft.Column(
                            [
                                ft.Text(cfg.t(i_lang, "donate_pop_t"), size=16,
                                        weight=ft.FontWeight.BOLD,
                                        color=i_ink.text,
                                        text_align=ft.TextAlign.CENTER),
                                C.v(12),
                                auth_flow._donation_invite_body(i_ink, i_lang),
                                C.v(8),
                                ft.Row(
                                    [
                                        ft.TextButton(ft.Text(
                                            cfg.t(i_lang, "donate_pop_later"),
                                            size=13, weight=ft.FontWeight.W_600,
                                            color=i_ink.muted)),
                                        ft.TextButton(ft.Text(
                                            cfg.t(i_lang, "donate_pop_yes"),
                                            size=13, weight=ft.FontWeight.BOLD,
                                            color=i_ink.accent)),
                                    ],
                                    alignment=ft.MainAxisAlignment.END,
                                    spacing=8,
                                ),
                            ],
                            spacing=0,
                            tight=True,
                        ),
                        bgcolor=i_ink.surface,
                        border_radius=cfg.RADIUS_XL,
                        padding=24,
                        width=330,
                    )
                    inner = ft.Stack(
                        [
                            ft.Container(content=inner),
                            ft.Container(
                                bgcolor=theme.with_alpha(i_ink.scrim, 0.45),
                                content=card,
                                alignment=ft.Alignment.CENTER,
                                expand=True,
                            ),
                        ],
                        expand=True,
                    )
                elif filename.endswith("sermon-sheet"):
                    # v1.4.8 polish: the New sermon bottom sheet. The chrome
                    # (scrim, drag handle, rounded top, side margins) is
                    # approximated here, but the sheet body comes from the
                    # SAME builder the real sheet uses
                    # (ui.sermons._sermon_sheet_content), so the shot always
                    # matches what users actually see.
                    i_ink = Ink(app.page, app.settings)
                    sheet = sermonsscr._sermon_sheet_content(app, i_ink)
                    inner = ft.Stack(
                        [
                            ft.Container(content=inner),
                            ft.Container(
                                bgcolor=theme.with_alpha(i_ink.scrim, 0.45),
                                expand=True,
                            ),
                            ft.Container(
                                content=ft.Container(
                                    content=ft.Column(
                                        [
                                            ft.Container(width=44, height=4,
                                                         bgcolor=i_ink.muted,
                                                         border_radius=2),
                                            C.v(6),
                                            sheet,
                                        ],
                                        spacing=0,
                                        tight=True,
                                    ),
                                    bgcolor=i_ink.surface,
                                    border_radius=ft.BorderRadius(
                                        top_left=cfg.RADIUS_XL,
                                        top_right=cfg.RADIUS_XL,
                                        bottom_left=0,
                                        bottom_right=0),
                                    padding=ft.Padding(left=8, right=8, top=8, bottom=16),
                                    width=float("inf"),
                                ),
                                alignment=ft.Alignment.BOTTOM_CENTER,
                                padding=ft.Padding(left=8, right=8, bottom=0),
                                expand=True,
                            ),
                        ],
                        expand=True,
                    )
                # v1.3.0: mirror render() through the responsive shell — the
                # same chrome (bottom nav / rail / centred frame) users see
                root = app.shell(inner, top["name"])
                if _frame_t0 is not None and _cold_ms is None:
                    _cold_ms = round((_time.perf_counter() - _frame_t0) * 1000.0, 1)
                    try:
                        # QA walkthrough only (CLI `--walkthrough` shots runner):
                        # sequential by design, never a concurrent server path,
                        # so the blocking QA-record write is deliberate.
                        with open(os.path.join(shots_dir, "perf-coldload.txt"),  # noqa: ASYNC230
                                  "a", encoding="utf-8") as fh:
                            fh.write(f"cold-load shell build ({int(vw)}x{int(vh)}): "
                                     f"{_cold_ms} ms — frame 01-splash{suffix}\n")
                        ops.log.info("Walkthrough cold-load frame: %s ms.", _cold_ms)
                    except Exception:
                        pass  # the perf note is a QA record, never a failure
                wrapper = ft.Screenshot(
                    content=ft.Container(
                        content=root, width=vw, height=vh,
                        bgcolor=Ink(app.page, app.settings).bg,
                        clip_behavior=ft.ClipBehavior.HARD_EDGE,
                    )
                )
                app.page.bgcolor = Ink(app.page, app.settings).bg
                app.page.controls.clear()
                app.page.controls.append(wrapper)
                app.page.update()
                await asyncio.sleep(0.45)
                data = await wrapper.capture(pixel_ratio=1.5, delay=120)
                if len(data) < 30000:  # solid-grey capture glitch — retry once
                    await asyncio.sleep(0.6)
                    data = await wrapper.capture(pixel_ratio=1.5, delay=400)
                out = os.path.join(shots_dir, f"{filename}{suffix}.png")
                with open(out, "wb") as fh:  # noqa: ASYNC230 — QA-only sequential writer
                    fh.write(data)
                print("shot:", out, flush=True)
            except Exception as ex:  # noqa: BLE001
                print("shot failed for", filename, ":", repr(ex), flush=True)

    async def walk():
        await asyncio.sleep(1.0)
        for vw, vh in sizes:
            await _walk_size(vw, vh)

        # 51 — shareable verse card (generated PNG, Feature: verse cards)
        try:
            theme.clear_viewport()
            app.settings["extra"]["parallel_on"] = False
            path = await biblescr.capture_verse_card(app, 43, 3, 16)
            if path and os.path.exists(path):
                out = os.path.join(shots_dir, "51-verse-card.png")
                shutil.copyfile(path, out)
                print("shot:", out, flush=True)
        except Exception as ex:  # noqa: BLE001
            print("verse card shot failed:", repr(ex), flush=True)

        app.shutdown()
        os._exit(0)

    app.page.run_task(walk)


if __name__ == "__main__":
    main()
