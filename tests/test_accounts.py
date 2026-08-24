from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from accounts.models import Profile


class SignupTests(TestCase):
    def _post(self, **overrides):
        data = {
            "username": "yaakov",
            "email": "y@example.com",
            "hebrew_name": "יעקב בן רחל",
            "password1": "daven-strong-42",
            "password2": "daven-strong-42",
        "consent": "on",
        }
        data.update(overrides)
        return self.client.post(reverse("signup"), data)

    def test_signup_creates_user_and_profile(self):
        resp = self._post()
        self.assertRedirects(resp, reverse("dashboard"))
        user = User.objects.get(username="yaakov")
        self.assertEqual(user.profile.hebrew_name, "יעקב בן רחל")

    def test_hebrew_name_accepts_unicode_rejects_blank(self):
        resp = self._post(hebrew_name="   ")
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(User.objects.filter(username="yaakov").exists())

    def test_duplicate_email_rejected(self):
        User.objects.create_user("existing", email="y@example.com", password="x")
        resp = self._post()
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(User.objects.filter(email__iexact="y@example.com").count(), 1)

    def test_login_logout(self):
        self._post()
        self.client.logout()
        ok = self.client.login(username="yaakov", password="daven-strong-42")
        self.assertTrue(ok)
        bad = self.client.login(username="yaakov", password="wrong")
        self.assertFalse(bad)

    def test_signup_never_exposes_other_email(self):
        User.objects.create_user("someone", email="secret@example.com", password="x")
        Profile.objects.create(user=User.objects.get(username="someone"), hebrew_name="פלוני")
        resp = self.client.get(reverse("signup"))
        self.assertNotContains(resp, "secret@example.com")
