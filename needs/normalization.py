"""Normalization engine: raw sub-tags -> canonical tags.

Pure-ish resolver used by the need-registration flow. Rules are evaluated by
priority; unmatched raw tags become pending canonical tags scoped to the category.
"""

import re

from .models import CanonicalTag, NormalizationRule


def _split_raw(raw_tags):
    """Accept a list of strings or a single comma/newline-separated string."""
    if isinstance(raw_tags, str):
        parts = re.split(r"[,\n;]+", raw_tags)
    else:
        parts = []
        for item in raw_tags or []:
            parts.extend(re.split(r"[,\n;]+", item))
    return [p.strip() for p in parts if p and p.strip()]


def _match_rule(rule, text):
    text_l = text.lower().strip()
    pattern = rule.pattern.lower().strip()
    if rule.match_type == NormalizationRule.MATCH_EXACT:
        return text_l == pattern
    if rule.match_type == NormalizationRule.MATCH_KEYWORD:
        return pattern in text_l
    if rule.match_type == NormalizationRule.MATCH_REGEX:
        try:
            return re.search(rule.pattern, text, re.IGNORECASE) is not None
        except re.error:
            return False
    return False


def normalize(raw_tags, broad_category):
    """Return a deduped list of CanonicalTags for the given raw input + category.

    Rules scoped to canonical tags within this broad category are applied first
    (by priority). Unmatched raw text creates/reuses a pending canonical tag.
    """
    raw_items = _split_raw(raw_tags)
    if not raw_items:
        return []

    rules = list(
        NormalizationRule.objects.filter(
            canonical_tag__broad_category=broad_category
        ).select_related("canonical_tag")
    )

    resolved = {}
    for text in raw_items:
        matched = None
        for rule in rules:  # already ordered by priority, id
            if _match_rule(rule, text):
                matched = rule.canonical_tag
                break
        if matched is None:
            matched = CanonicalTag.get_or_create_pending(broad_category, text)
        if matched is not None:
            resolved[matched.pk] = matched

    return list(resolved.values())
