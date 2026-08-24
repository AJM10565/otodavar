"""Browser end-to-end tests (Playwright + Django live server).

Exercises the real UI/UX for the core flow and captures screenshots for visual
review. Skipped by default; run explicitly with:

    RUN_E2E=1 python manage.py test tests.test_e2e

Requires: playwright + chromium (`python -m playwright install chromium`).
"""

import os
import unittest
from pathlib import Path

# Playwright's sync API runs an event loop in this thread; allow Django ORM calls
# in that context (test-only, safe here).
os.environ.setdefault("DJANGO_ALLOW_ASYNC_UNSAFE", "1")

from django.contrib.staticfiles.testing import StaticLiveServerTestCase

from accounts.models import Profile
from needs.models import BroadCategory, Need
from django.contrib.auth.models import User

try:
    from playwright.sync_api import sync_playwright

    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False

SHOTS = Path(__file__).resolve().parent.parent / "e2e-screenshots"


@unittest.skipUnless(
    os.environ.get("RUN_E2E") and PLAYWRIGHT_AVAILABLE,
    "e2e tests run only when RUN_E2E=1 and playwright is installed",
)
class CoreFlowE2E(StaticLiveServerTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        SHOTS.mkdir(exist_ok=True)
        cls._pw = sync_playwright().start()
        # Watch it happen: E2E_HEADED=1 shows a real browser window;
        # E2E_SLOWMO=500 slows each action to 500ms so it's followable.
        headed = os.environ.get("E2E_HEADED") == "1"
        slow_mo = int(os.environ.get("E2E_SLOWMO", "0"))
        cls._browser = cls._pw.chromium.launch(headless=not headed, slow_mo=slow_mo)
        cls._trace = os.environ.get("E2E_TRACE") == "1"

    @classmethod
    def tearDownClass(cls):
        cls._browser.close()
        cls._pw.stop()
        super().tearDownClass()

    def setUp(self):
        # Seed a couple of same-category people so the pool isn't empty.
        # get_or_create because TransactionTestCase flushes migration-seeded rows.
        cat, _ = BroadCategory.objects.get_or_create(
            slug="refuah", defaults={"name": "Refuah / Health"}
        )
        for uname, hebrew in [("seed_a", "משה בן שרה"), ("seed_b", "דוד בן לאה")]:
            u = User.objects.create_user(uname, password="x")
            Profile.objects.create(user=u, hebrew_name=hebrew)
            Need.objects.create(user=u, broad_category=cat)

        self.context = self._browser.new_context()
        if self._trace:
            self.context.tracing.start(screenshots=True, snapshots=True, sources=True)
        self.page = self.context.new_page()
        self.console_errors = []
        self.failed_requests = []
        self.page.on(
            "console",
            lambda m: self.console_errors.append(m.text) if m.type == "error" else None,
        )
        self.page.on("requestfailed", lambda r: self.failed_requests.append(r.url))

    def tearDown(self):
        if self._trace:
            trace_path = SHOTS / f"trace-{self._testMethodName}.zip"
            self.context.tracing.stop(path=str(trace_path))
        self.page.close()
        self.context.close()

    def _url(self, path):
        return f"{self.live_server_url}{path}"

    def test_home_design_and_assets_load(self):
        page = self.page
        page.goto(self._url("/"))
        # Freeze entrance animations so the still is clean (not mid-fade).
        page.evaluate("document.documentElement.classList.add('no-anim')")
        page.screenshot(path=str(SHOTS / "01-home.png"), full_page=True)

        # Core hero content is present.
        self.assertTrue(page.get_by_text("Pray for someone who needs the same thing").first.is_visible())

        # Our self-hosted CSS actually applied (themed color on the quote hero),
        # proving the stylesheet loaded under the strict CSP.
        color = page.eval_on_selector(
            ".quote .he", "el => getComputedStyle(el).color"
        )
        self.assertNotEqual(color, "rgb(0, 0, 0)")  # themed, not default black

        # Gemara quote + a sample card are present.
        self.assertTrue(page.get_by_text("Bava Kamma 92a").first.is_visible())

        # No third-party origins and no blocked assets.
        self.assertEqual(self.failed_requests, [], f"failed requests: {self.failed_requests}")

    def test_hebrew_keyboard(self):
        page = self.page
        page.goto(self._url("/signup/"))
        # Collapsed by default.
        self.assertFalse(page.locator("#hebrew-keyboard").is_visible())
        page.get_by_role("button", name="Hebrew keyboard").click()
        self.assertTrue(page.locator("#hebrew-keyboard").is_visible())
        page.screenshot(path=str(SHOTS / "06-hebrew-keyboard.png"), full_page=True)
        # Tap aleph, bet, then the בן helper.
        page.locator("#hebrew-keyboard button", has_text="\u05d0").first.click()
        page.locator("#hebrew-keyboard button", has_text="\u05d1").first.click()
        val = page.eval_on_selector("#id_hebrew_name", "el => el.value")
        self.assertIn("\u05d0", val)
        self.assertIn("\u05d1", val)

    def test_signup_to_pool_flow(self):
        page = self.page

        # Home -> Join
        page.goto(self._url("/"))
        page.get_by_role("link", name="Join").first.click()
        page.wait_for_url("**/signup/")

        # Fill signup incl. consent.
        page.fill("#id_username", "e2euser")
        page.fill("#id_email", "e2e@example.com")
        page.fill("#id_hebrew_name", "יעקב בן רחל")
        page.fill("#id_password1", "daven-strong-42x")
        page.fill("#id_password2", "daven-strong-42x")
        page.check("#id_consent")
        page.screenshot(path=str(SHOTS / "02-signup-filled.png"), full_page=True)
        page.get_by_role("button", name="Create account").click()

        # Landed on dashboard.
        page.wait_for_url("**/dashboard/")
        self.assertTrue(page.get_by_text("Your needs").first.is_visible())
        page.screenshot(path=str(SHOTS / "03-dashboard.png"), full_page=True)

        # Add a need.
        page.get_by_role("link", name="Add a need").first.click()
        page.wait_for_url("**/needs/new/")
        page.select_option("#broad_category", label="Refuah / Health")
        page.fill("#sub_tags", "cancer")
        page.screenshot(path=str(SHOTS / "04-register.png"), full_page=True)
        page.get_by_role("button", name="Add need").click()

        # Pool page shows same-category names to daven for.
        page.wait_for_url("**/pool/")
        self.assertTrue(page.get_by_text("Please daven for").first.is_visible())
        self.assertTrue(page.get_by_text("משה בן שרה").first.is_visible())
        page.screenshot(path=str(SHOTS / "05-pool.png"), full_page=True)

        # UX health: no console errors, no failed/blocked requests.
        self.assertEqual(self.console_errors, [], f"console errors: {self.console_errors}")
        self.assertEqual(self.failed_requests, [], f"failed requests: {self.failed_requests}")
