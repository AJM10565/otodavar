from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from accounts.models import Profile
from needs.models import BroadCategory, CanonicalTag, Need, ResourceLink


def make_user(username, hebrew_name, password="daven-strong-42"):
    user = User.objects.create_user(username, password=password)
    Profile.objects.create(user=user, hebrew_name=hebrew_name)
    return user


class PoolViewTests(TestCase):
    def setUp(self):
        self.refuah = BroadCategory.objects.create(
            slug="tstrefuah", name="Refuah", empty_pool_message="Baruch Hashem, this is rare."
        )

    def _need(self, user):
        return Need.objects.create(user=user, broad_category=self.refuah)

    def test_two_same_category_users_see_each_other(self):
        a = make_user("a", "משה בן שרה")
        b = make_user("b", "דוד בן לאה")
        na = self._need(a)
        self._need(b)
        self.client.login(username="a", password="daven-strong-42")
        resp = self.client.get(reverse("pool", args=[na.public_id]))
        self.assertContains(resp, "דוד בן לאה")
        self.assertNotContains(resp, "משה בן שרה")  # self excluded

    def test_empty_pool_shows_message_and_links(self):
        a = make_user("a", "משה בן שרה")
        na = self._need(a)
        ResourceLink.objects.create(
            broad_category=self.refuah, label="Chai Lifeline", url="https://example.org"
        )
        self.client.login(username="a", password="daven-strong-42")
        resp = self.client.get(reverse("pool", args=[na.public_id]))
        self.assertContains(resp, "Baruch Hashem, this is rare.")
        self.assertContains(resp, "Chai Lifeline")

    def test_empty_pool_without_links_renders(self):
        a = make_user("a", "משה בן שרה")
        na = self._need(a)
        self.client.login(username="a", password="daven-strong-42")
        resp = self.client.get(reverse("pool", args=[na.public_id]))
        self.assertEqual(resp.status_code, 200)

    def test_empty_flips_to_pool_when_match_appears(self):
        a = make_user("a", "משה בן שרה")
        na = self._need(a)
        self.client.login(username="a", password="daven-strong-42")
        first = self.client.get(reverse("pool", args=[na.public_id]))
        self.assertContains(first, "Baruch Hashem")
        b = make_user("b", "דוד בן לאה")
        self._need(b)
        second = self.client.get(reverse("pool", args=[na.public_id]))
        self.assertContains(second, "דוד בן לאה")
