"""Populate demo data so matching, suggestions, and pools are visible on a fresh
install. Idempotent. Not for production — clearly-fake demo accounts.

Usage:
    python manage.py seed_demo
    python manage.py seed_demo --clear   # remove demo users/needs first
"""

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.models import Profile
from needs.models import BroadCategory, CanonicalTag, Need, NormalizationRule

DEMO_PREFIX = "demo_"

# Active canonical tags + normalization rules per broad category slug.
TAXONOMY = {
    "refuah": [
        ("Serious illness", "illness", [("regex", r"cancer|tumou?r|oncolog|chemo", 10),
                                        ("keyword", "illness", 50)]),
        ("Surgery / recovery", "surgery", [("keyword", "surgery", 20),
                                            ("keyword", "operation", 20),
                                            ("keyword", "recovery", 30)]),
        ("Mental health", "mental-health", [("regex", r"depress|anxiety|mental", 15)]),
    ],
    "shidduchim": [
        ("Looking for a shidduch", "shidduch", [("keyword", "shidduch", 10),
                                                ("keyword", "marriage", 30),
                                                ("keyword", "spouse", 30)]),
    ],
    "fertility": [
        ("Fertility / children", "children", [("regex", r"fertilit|ivf|conceiv|children|baby", 10)]),
    ],
    "parnassah": [
        ("Employment", "employment", [("regex", r"job|employ|work|hiring|laid off", 10)]),
        ("Business", "business", [("keyword", "business", 20)]),
    ],
}

# Demo people: (hebrew_name, category_slug, raw_text)
DEMO_PEOPLE = [
    ("משה בן שרה", "refuah", "cancer, refuah sheleimah"),
    ("דוד בן לאה", "refuah", "chemo treatment"),
    ("חנה בת מרים", "refuah", "surgery next week"),
    ("יעקב בן רבקה", "refuah", "recovery from operation"),
    ("רחל בת שרה", "shidduchim", "looking for a shidduch"),
    ("לאה בת חנה", "shidduchim", "marriage, the right zivug"),
    ("שרה בת רבקה", "fertility", "fertility, hoping for children"),
    ("מרים בת דבורה", "parnassah", "job search, need employment"),
    ("אברהם בן שרה", "parnassah", "business struggling"),
]


class Command(BaseCommand):
    help = "Seed demo users, tags, and normalization rules to showcase matching."

    def add_arguments(self, parser):
        parser.add_argument("--clear", action="store_true",
                            help="Delete demo users/needs before seeding.")

    @transaction.atomic
    def handle(self, *args, **opts):
        if opts["clear"]:
            User.objects.filter(username__startswith=DEMO_PREFIX).delete()
            self.stdout.write("Cleared demo users.")

        # Ensure taxonomy: active canonical tags + normalization rules.
        tag_by_key = {}
        for cat_slug, entries in TAXONOMY.items():
            try:
                category = BroadCategory.objects.get(slug=cat_slug)
            except BroadCategory.DoesNotExist:
                continue
            for name, slug, rules in entries:
                tag, _ = CanonicalTag.objects.get_or_create(
                    broad_category=category, slug=slug,
                    defaults={"name": name, "status": CanonicalTag.STATUS_ACTIVE},
                )
                if tag.status != CanonicalTag.STATUS_ACTIVE:
                    tag.status = CanonicalTag.STATUS_ACTIVE
                    tag.save(update_fields=["status"])
                tag_by_key[(cat_slug, slug)] = tag
                for match_type, pattern, priority in rules:
                    NormalizationRule.objects.get_or_create(
                        pattern=pattern, match_type=match_type, canonical_tag=tag,
                        defaults={"priority": priority},
                    )

        # Ensure demo users + needs (normalize their raw text via rules).
        from needs.normalization import normalize
        created = 0
        for i, (hebrew_name, cat_slug, raw_text) in enumerate(DEMO_PEOPLE):
            username = f"{DEMO_PREFIX}{i}"
            try:
                category = BroadCategory.objects.get(slug=cat_slug)
            except BroadCategory.DoesNotExist:
                continue
            user, is_new = User.objects.get_or_create(
                username=username, defaults={"email": f"{username}@demo.invalid"}
            )
            if is_new:
                user.set_unusable_password()
                user.save()
                created += 1
            Profile.objects.get_or_create(user=user, defaults={"hebrew_name": hebrew_name})
            if not user.needs.filter(broad_category=category).exists():
                need = Need.objects.create(
                    user=user, broad_category=category, raw_text=raw_text
                )
                for tag in normalize(raw_text, category):
                    need.canonical_tags.add(tag)

        self.stdout.write(self.style.SUCCESS(
            f"Demo seed complete. {created} new demo users; taxonomy + rules ensured. "
            f"Sign in as a real user and add a Refuah need mentioning 'cancer' to see a rich pool."
        ))
