import uuid

from django.conf import settings
from django.db import models
from django.utils.text import slugify


class BroadCategory(models.Model):
    """A fixed, admin-managed top-level need category (e.g. refuah, shidduchim)."""

    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=120)
    display_order = models.PositiveIntegerField(default=0)
    empty_pool_message = models.TextField(
        blank=True,
        help_text="Warm message shown when no one else shares this need.",
    )

    class Meta:
        ordering = ["display_order", "name"]
        verbose_name_plural = "broad categories"

    def __str__(self):
        return self.name


class CanonicalTag(models.Model):
    """A normalized sub-tag within a broad category. Grows over time; admins promote
    pending tags to active so they surface as suggestions."""

    STATUS_ACTIVE = "active"
    STATUS_PENDING = "pending"
    STATUS_CHOICES = [
        (STATUS_ACTIVE, "Active"),
        (STATUS_PENDING, "Pending"),
    ]

    broad_category = models.ForeignKey(
        BroadCategory, on_delete=models.CASCADE, related_name="canonical_tags"
    )
    slug = models.SlugField()
    name = models.CharField(max_length=120)
    status = models.CharField(
        max_length=10, choices=STATUS_CHOICES, default=STATUS_PENDING
    )

    class Meta:
        unique_together = [("broad_category", "slug")]
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.broad_category.slug})"

    @classmethod
    def get_or_create_pending(cls, broad_category, raw_text):
        slug = slugify(raw_text)[:50]
        if not slug:
            return None
        tag, _ = cls.objects.get_or_create(
            broad_category=broad_category,
            slug=slug,
            defaults={"name": raw_text.strip()[:120], "status": cls.STATUS_PENDING},
        )
        return tag


class NormalizationRule(models.Model):
    """Maps raw sub-tag input to a canonical tag via regex/keyword/exact match.
    Admin-managed; evaluated by priority (lower runs first)."""

    MATCH_REGEX = "regex"
    MATCH_KEYWORD = "keyword"
    MATCH_EXACT = "exact"
    MATCH_CHOICES = [
        (MATCH_REGEX, "Regex"),
        (MATCH_KEYWORD, "Keyword (substring)"),
        (MATCH_EXACT, "Exact"),
    ]

    pattern = models.CharField(max_length=200)
    match_type = models.CharField(
        max_length=10, choices=MATCH_CHOICES, default=MATCH_KEYWORD
    )
    canonical_tag = models.ForeignKey(
        CanonicalTag, on_delete=models.CASCADE, related_name="rules"
    )
    priority = models.IntegerField(default=100)

    class Meta:
        ordering = ["priority", "id"]

    def __str__(self):
        return f"[{self.match_type}] {self.pattern} -> {self.canonical_tag.name}"


class ResourceLink(models.Model):
    """Curated help resource, attached to a broad category (and optionally a specific
    canonical tag). Shown warmly on the empty-pool state. Admin-editable."""

    broad_category = models.ForeignKey(
        BroadCategory, on_delete=models.CASCADE, related_name="resource_links"
    )
    canonical_tag = models.ForeignKey(
        CanonicalTag,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="resource_links",
    )
    label = models.CharField(max_length=160)
    url = models.URLField()
    blurb = models.CharField(max_length=280, blank=True)
    is_partner = models.BooleanField(default=False)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "label"]

    def __str__(self):
        return self.label


class Need(models.Model):
    """A user's registered need: one broad category + free-form raw text, normalized
    into canonical tags. Pool membership derives from these rows."""

    public_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="needs"
    )
    broad_category = models.ForeignKey(
        BroadCategory, on_delete=models.PROTECT, related_name="needs"
    )
    raw_text = models.CharField(max_length=500, blank=True)
    canonical_tags = models.ManyToManyField(
        CanonicalTag, through="NeedTag", related_name="needs"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Need<{self.user_id}:{self.broad_category.slug}>"


class NeedTag(models.Model):
    need = models.ForeignKey(Need, on_delete=models.CASCADE)
    canonical_tag = models.ForeignKey(CanonicalTag, on_delete=models.CASCADE)

    class Meta:
        unique_together = [("need", "canonical_tag")]
