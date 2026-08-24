"""Matching: compute a user's pool for a given Need.

Pool = other users sharing the same broad category. Members sharing >=1 canonical
tag rank first; the rest of the broad category follow. When the co-tagged subset is
thin (below the configured threshold), the full broad-category pool is shown so the
experience is never hollow. No fabricated matches — real same-category members only.
"""

from dataclasses import dataclass

from django.conf import settings

from .models import Need


@dataclass
class PoolMember:
    hebrew_name: str
    shares_tag: bool


def pool_for_need(need):
    """Return an ordered list of PoolMember for the given Need, excluding the owner.

    Ordering: co-tagged members first (by shared-tag richness), then broad-category
    members. Never includes the requesting user. Never fabricates entries.
    """
    threshold = getattr(settings, "OTODAVAR_THIN_POOL_THRESHOLD", 3)

    my_tag_ids = set(need.canonical_tags.values_list("id", flat=True))

    siblings = (
        Need.objects.filter(broad_category=need.broad_category)
        .exclude(user_id=need.user_id)
        .select_related("user__profile")
        .prefetch_related("canonical_tags")
    )

    co_tagged = []
    broad_only = []
    for other in siblings:
        name = _hebrew_name(other)
        if not name:
            continue
        other_tag_ids = set(t.id for t in other.canonical_tags.all())
        overlap = len(my_tag_ids & other_tag_ids)
        if overlap > 0:
            co_tagged.append((overlap, PoolMember(hebrew_name=name, shares_tag=True)))
        else:
            broad_only.append(PoolMember(hebrew_name=name, shares_tag=False))

    co_tagged.sort(key=lambda pair: pair[0], reverse=True)
    ranked_co = [member for _, member in co_tagged]

    # Rich co-tagged subset: precise matches are enough on their own.
    # Thin subset: fall back to the full broad-category pool so it's never hollow.
    if len(ranked_co) >= threshold:
        return ranked_co
    return ranked_co + broad_only


def _hebrew_name(need):
    profile = getattr(need.user, "profile", None)
    return profile.hebrew_name if profile else ""
