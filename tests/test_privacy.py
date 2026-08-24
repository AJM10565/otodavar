from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from accounts.models import Profile
from needs.models import BroadCategory, Need


def make_user(username, hebrew_name, email, password="daven-strong-42"):
    user = User.objects.create_user(username, email=email, password=password)
    Profile.objects.create(user=user, hebrew_name=hebrew_name)
    return user


class PrivacyTests(TestCase):
    def setUp(self):
        self.cat = BroadCategory.objects.create(slug="tstrefuah", name="Refuah")

    def test_pool_never_exposes_email_or_username(self):
        a = make_user("alice", "משה בן שרה", "alice@example.com")
        b = make_user("bob", "דוד בן לאה", "bob@secret.com")
        na = Need.objects.create(user=a, broad_category=self.cat)
        Need.objects.create(user=b, broad_category=self.cat)
        self.client.login(username="alice", password="daven-strong-42")
        resp = self.client.get(reverse("pool", args=[na.public_id]))
        body = resp.content.decode()
        self.assertNotIn("bob@secret.com", body)
        self.assertNotIn("bob", body)  # username not leaked

    def test_cannot_view_another_users_pool(self):
        a = make_user("alice", "משה בן שרה", "a@example.com")
        b = make_user("bob", "דוד בן לאה", "b@example.com")
        nb = Need.objects.create(user=b, broad_category=self.cat)
        self.client.login(username="alice", password="daven-strong-42")
        resp = self.client.get(reverse("pool", args=[nb.public_id]))
        self.assertEqual(resp.status_code, 404)  # ownership guard

    def test_unauthenticated_redirected_to_login(self):
        for name, args in [("dashboard", []), ("register_need", [])]:
            resp = self.client.get(reverse(name, args=args))
            self.assertEqual(resp.status_code, 302)
            self.assertIn("/login", resp.url)

    def test_no_person_search_route_exists(self):
        # There must be no name/person search endpoint.
        resp = self.client.get("/search/")
        self.assertEqual(resp.status_code, 404)
