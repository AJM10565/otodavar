from django.contrib.auth.models import User
from django.test import TestCase, override_settings

from accounts.models import Profile
from needs.models import BroadCategory, CanonicalTag, Need


def make_user(username, hebrew_name):
    user = User.objects.create_user(username, password="x")
    Profile.objects.create(user=user, hebrew_name=hebrew_name)
    return user


class MatchingTests(TestCase):
    def setUp(self):
        self.refuah = BroadCategory.objects.create(slug="tstrefuah", name="Refuah")
        self.tag = CanonicalTag.objects.create(
            broad_category=self.refuah, slug="illness", name="Illness",
            status=CanonicalTag.STATUS_ACTIVE,
        )

    def _need(self, user, tags=()):
        need = Need.objects.create(user=user, broad_category=self.refuah)
        for t in tags:
            need.canonical_tags.add(t)
        return need

    def test_co_tagged_ranked_ahead_of_broad_only(self):
        me = self._need(make_user("me", "אני"), tags=[self.tag])
        self._need(make_user("cotag", "משה בן שרה"), tags=[self.tag])
        self._need(make_user("broad", "דוד בן לאה"))
        members = __import__("needs.matching", fromlist=["pool_for_need"]).pool_for_need(me)
        self.assertEqual(members[0].hebrew_name, "משה בן שרה")
        self.assertTrue(members[0].shares_tag)

    def test_requesting_user_excluded(self):
        me = self._need(make_user("me", "אני"), tags=[self.tag])
        from needs.matching import pool_for_need
        self.assertNotIn("אני", [m.hebrew_name for m in pool_for_need(me)])

    @override_settings(OTODAVAR_THIN_POOL_THRESHOLD=3)
    def test_thin_cotag_falls_back_to_broad(self):
        me = self._need(make_user("me", "אני"), tags=[self.tag])
        self._need(make_user("cotag", "קותג"), tags=[self.tag])  # 1 co-tag < 3
        self._need(make_user("broad", "ברוד"))
        from needs.matching import pool_for_need
        names = [m.hebrew_name for m in pool_for_need(me)]
        self.assertIn("ברוד", names)  # broad included on fallback

    @override_settings(OTODAVAR_THIN_POOL_THRESHOLD=1)
    def test_rich_cotag_excludes_broad(self):
        me = self._need(make_user("me", "אני"), tags=[self.tag])
        self._need(make_user("cotag", "קותג"), tags=[self.tag])  # 1 co-tag >= 1
        self._need(make_user("broad", "ברוד"))
        from needs.matching import pool_for_need
        names = [m.hebrew_name for m in pool_for_need(me)]
        self.assertIn("קותג", names)
        self.assertNotIn("ברוד", names)

    def test_multiple_needs_separate_pools(self):
        shid = BroadCategory.objects.create(slug="shid", name="Shidduchim")
        user = make_user("me", "אני")
        n1 = self._need(user, tags=[self.tag])
        n2 = Need.objects.create(user=user, broad_category=shid)
        self._need(make_user("r", "רפואה"))
        Need.objects.create(user=make_user("s", "שידוך"), broad_category=shid)
        from needs.matching import pool_for_need
        self.assertEqual([m.hebrew_name for m in pool_for_need(n1)], ["רפואה"])
        self.assertEqual([m.hebrew_name for m in pool_for_need(n2)], ["שידוך"])
