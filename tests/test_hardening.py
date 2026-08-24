from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from accounts.models import Profile
from needs.models import BroadCategory, Need


class CSPHeaderTests(TestCase):
    def test_csp_header_present_and_locks_connect_src(self):
        resp = self.client.get(reverse("home"))
        csp = resp.headers.get("Content-Security-Policy", "")
        self.assertIn("connect-src 'self'", csp)
        self.assertIn("script-src 'self'", csp)
        self.assertIn("object-src 'none'", csp)
        self.assertIn("frame-ancestors 'none'", csp)


class SuggestEndpointTests(TestCase):
    def setUp(self):
        self.u = User.objects.create_user("u", password="daven-strong-42")
        Profile.objects.create(user=self.u, hebrew_name="פלוני")
        self.client.login(username="u", password="daven-strong-42")

    def test_suggest_rejects_get(self):
        # GET must be refused so sensitive terms never land in a URL/logs.
        resp = self.client.get(reverse("suggest_tags"), {"q": "cancer"})
        self.assertEqual(resp.status_code, 405)

    def test_suggest_accepts_post(self):
        cat = BroadCategory.objects.create(slug="c", name="C")
        resp = self.client.post(
            reverse("suggest_tags"), {"broad_category": cat.id, "q": "x"}
        )
        self.assertEqual(resp.status_code, 200)


class DeleteAccountTests(TestCase):
    def setUp(self):
        self.u = User.objects.create_user("u", email="u@x.com", password="daven-strong-42")
        Profile.objects.create(user=self.u, hebrew_name="פלוני")
        cat = BroadCategory.objects.create(slug="c", name="C")
        Need.objects.create(user=self.u, broad_category=cat)

    def test_delete_removes_user_and_needs(self):
        self.client.login(username="u", password="daven-strong-42")
        resp = self.client.post(reverse("delete_account"))
        self.assertRedirects(resp, reverse("home"))
        self.assertFalse(User.objects.filter(username="u").exists())
        self.assertEqual(Need.objects.count(), 0)

    def test_delete_requires_post(self):
        self.client.login(username="u", password="daven-strong-42")
        resp = self.client.get(reverse("delete_account"))
        self.assertEqual(resp.status_code, 405)

    def test_delete_requires_login(self):
        resp = self.client.post(reverse("delete_account"))
        self.assertEqual(resp.status_code, 302)


class PrivacyPageTests(TestCase):
    def test_privacy_page_renders(self):
        resp = self.client.get(reverse("privacy"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Privacy at OtoDavar")
