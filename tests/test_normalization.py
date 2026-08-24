from django.test import TestCase

from needs.models import BroadCategory, CanonicalTag, NormalizationRule
from needs.normalization import normalize


class NormalizationTests(TestCase):
    def setUp(self):
        self.refuah = BroadCategory.objects.create(slug="tstrefuah", name="Refuah")
        self.health_tag = CanonicalTag.objects.create(
            broad_category=self.refuah,
            slug="serious-illness",
            name="Serious illness",
            status=CanonicalTag.STATUS_ACTIVE,
        )
        NormalizationRule.objects.create(
            pattern=r"cancer|tumou?r|oncolog",
            match_type=NormalizationRule.MATCH_REGEX,
            canonical_tag=self.health_tag,
            priority=10,
        )

    def test_regex_rule_maps_cancer_to_canonical(self):
        tags = normalize("cancer", self.refuah)
        self.assertEqual([t.pk for t in tags], [self.health_tag.pk])

    def test_multiple_raw_tags_dedupe(self):
        tags = normalize("cancer, tumor", self.refuah)
        self.assertEqual(len(tags), 1)
        self.assertEqual(tags[0].pk, self.health_tag.pk)

    def test_casing_and_whitespace_insensitive(self):
        a = normalize("Cancer ", self.refuah)
        b = normalize("cancer", self.refuah)
        self.assertEqual([t.pk for t in a], [t.pk for t in b])

    def test_unmatched_creates_pending_once(self):
        first = normalize("migraines", self.refuah)
        second = normalize("migraines", self.refuah)
        self.assertEqual(first[0].status, CanonicalTag.STATUS_PENDING)
        self.assertEqual(first[0].pk, second[0].pk)
        self.assertEqual(
            CanonicalTag.objects.filter(slug="migraines").count(), 1
        )

    def test_priority_order_is_deterministic(self):
        other = CanonicalTag.objects.create(
            broad_category=self.refuah, slug="other", name="Other",
            status=CanonicalTag.STATUS_ACTIVE,
        )
        NormalizationRule.objects.create(
            pattern="cancer", match_type=NormalizationRule.MATCH_KEYWORD,
            canonical_tag=other, priority=1,
        )
        tags = normalize("cancer", self.refuah)
        self.assertEqual(tags[0].pk, other.pk)  # priority 1 wins over 10

    def test_blank_input_no_tags_no_error(self):
        self.assertEqual(normalize("   ", self.refuah), [])
        self.assertEqual(normalize([], self.refuah), [])
