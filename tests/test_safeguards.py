from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse


def _signup_data(**overrides):
    data = {
        "username": "friend1",
        "email": "f1@example.com",
        "hebrew_name": "יעקב בן רחל",
        "password1": "daven-strong-42",
        "password2": "daven-strong-42",
        "consent": "on",
    }
    data.update(overrides)
    return data


class OpenSignupTests(TestCase):
    def test_signup_is_open_no_invite_code(self):
        resp = self.client.post(reverse("signup"), _signup_data())
        self.assertRedirects(resp, reverse("dashboard"))
        self.assertTrue(User.objects.filter(username="friend1").exists())

    def test_consent_required(self):
        resp = self.client.post(reverse("signup"), _signup_data(consent=""))
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(User.objects.filter(username="friend1").exists())


class BannerTests(TestCase):
    @override_settings(OTODAVAR_TEST_BANNER="1")
    def test_default_banner_shows(self):
        resp = self.client.get(reverse("home"))
        self.assertContains(resp, "Early test build")

    @override_settings(OTODAVAR_TEST_BANNER="Custom notice")
    def test_custom_banner_text(self):
        resp = self.client.get(reverse("home"))
        self.assertContains(resp, "Custom notice")

    @override_settings(OTODAVAR_TEST_BANNER="")
    def test_no_banner_when_unset(self):
        resp = self.client.get(reverse("home"))
        self.assertNotContains(resp, "Early test build")
